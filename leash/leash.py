#!/usr/bin/env python3
"""leash.py: a PreToolUse hook for Claude Code.

Reads the hook payload on stdin. Denies destructive or credential-shaped
actions, asks about the ambiguous ones, stays silent on everything else.
Every decision lands in .claude/leash.jsonl so you can read the near misses.
"""
import json, os, re, shlex, sys, time

ROOT = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())

HOME_CLAUDE = os.path.realpath(os.path.expanduser("~/.claude"))
# Claude Code's own working files: scratchpad, plans, per-project memory
EXTRA_ROOTS = [os.path.join(HOME_CLAUDE, "plans")]
if hasattr(os, "getuid"):
    EXTRA_ROOTS.append(os.path.realpath(f"/tmp/claude-{os.getuid()}"))
MEMORY = re.compile(re.escape(os.path.join(HOME_CLAUDE, "projects")) + r"/[^/]+/memory(/|$)")
SUBST = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")

SECRET = re.compile(r"(^|/)(\.env(\.(?!(example|sample|template)$).+)?|\.netrc|\.git-credentials|\.npmrc|\.pypirc|"
                    r"id_(rsa|ed25519|ecdsa)[^/]*|credentials(\.json)?|.*\.pem|.*\.key)$"
                    r"|(^|/)\.(ssh|aws|gnupg|kube|docker)(/|$)")
WRAPPERS = {"sudo", "doas", "env", "command", "nohup", "time", "nice", "xargs", "exec"}
INLINE = {("python", "-c"), ("python3", "-c"), ("node", "-e"), ("perl", "-e"),
          ("ruby", "-e"), ("bash", "-c"), ("sh", "-c"), ("zsh", "-c"), ("deno", "eval")}
NEVER = {"dd", "mkfs", "shred", "wipefs", "fdisk", "parted", "diskutil"}
CLOUD = {"aws", "gcloud", "az", "railway", "fly", "flyctl", "heroku", "vercel", "netlify",
         "doctl", "kubectl", "helm", "terraform", "tofu", "pulumi", "supabase", "neonctl"}
KILL_VERBS = re.compile(r"^(delete.*|destroy|rm|remove|down|prune|purge|terminate.*|drop.*|uninstall)$")
SQL_CLIENTS = {"psql", "mysql", "mariadb", "sqlite3", "mongosh", "redis-cli"}
SQL_KILL = re.compile(r"\b(drop\s+(table|database|schema)|truncate\s|flushall|dropdatabase)", re.I)
VALUE_FLAGS = {"-u", "-g", "-n", "-p", "-C", "-h", "-U", "-D"}
SEPARATORS = {";", "&&", "||", "|", "&", "\n", "(", ")"}
WALK_LIMIT = 20000


def inside(path, base=None):
    base = base or ROOT
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:              # different drives on Windows
        return False


def writable(path):
    """Inside the project, or one of Claude Code's own working directories."""
    return inside(path) or any(inside(path, b) for b in EXTRA_ROOTS) or bool(MEMORY.match(path))


def unnest(cmd):
    """Return every $(...) / `...` body, innermost first, then the outer command."""
    parts = []
    while True:
        m = SUBST.search(cmd)
        if not m:
            return parts + [cmd]
        parts.append(m.group(1) or m.group(2) or "")
        cmd = cmd[:m.start()] + "$SUB" + cmd[m.end():]


def resolve(arg, cwd):
    return os.path.realpath(os.path.join(cwd, os.path.expanduser(arg)))


def escapes(target):
    """Does a directory contain a symlink or junction that points outside ROOT?"""
    seen = 0
    for dirpath, dirnames, filenames in os.walk(target, followlinks=False):
        for name in dirnames + filenames:
            p = os.path.join(dirpath, name)
            seen += 1
            link = os.path.islink(p) or (hasattr(os.path, "isjunction") and os.path.isjunction(p))
            if link and not writable(os.path.realpath(p)):
                return p
            if seen > WALK_LIMIT:
                return None
    return None


def segments(cmd):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    seg = []
    for tok in lex:
        if tok in SEPARATORS or set(tok) <= set(";&|()"):
            if seg:
                yield seg
            seg = []
        else:
            seg.append(tok)
    if seg:
        yield seg


def check_segment(argv, cwd):
    while argv and (re.match(r"^\w+=", argv[0]) or os.path.basename(argv[0]) in WRAPPERS):
        argv = argv[1:]
        while argv and argv[0].startswith("-"):        # wrapper flags: sudo -u root, nice -n 5
            argv = argv[2:] if argv[0] in VALUE_FLAGS else argv[1:]
    if not argv:
        return None
    prog, args = os.path.basename(argv[0]), argv[1:]
    flags = "".join(a.lstrip("-") for a in args if a.startswith("-") and not a.startswith("--"))
    paths = [a for a in args if not a.startswith("-")]

    for a in args:
        if SECRET.search(a.rstrip("/")):
            return "deny", f"touches a credential path: {a}"
    if prog in NEVER or prog.startswith("mkfs."):
        return "deny", f"{prog} writes raw disks; run it yourself"
    if (prog, args[0] if args else "") in INLINE or prog == "eval":
        return "ask", f"inline code via {prog} can do anything the checks can't see"
    if prog == "rm":
        recursive = "r" in flags.lower() or "--recursive" in args
        for p in paths:
            if "$" in p:                # unexpanded variable or substitution: target unknown
                recursive = True
                continue
            real = resolve(p, cwd)
            if real == ROOT or not writable(real):
                return "deny", f"rm target {p} resolves to {real}, outside the project"
            if recursive and os.path.isdir(real):
                bad = escapes(real)
                if bad:
                    return "deny", f"{p} contains a link that leaves the project: {bad}"
        if recursive:
            return "ask", "recursive delete, or a target the checks can't resolve"
    if prog in {"chmod", "chown", "chgrp"} and ("R" in flags or "--recursive" in args):
        if any(not writable(resolve(p, cwd)) for p in paths[1:]):
            return "deny", f"recursive {prog} outside the project"
    if prog == "find" and ("-delete" in args or "rm" in args):
        return "ask", "find with delete"
    if prog == "git" and args:
        sub, rest = args[0], args[1:]
        if sub == "push" and any(a in ("-f", "--force", "--mirror", "--delete") or a.startswith("+")
                                 or a.startswith(":") for a in rest):
            return "deny", "force push / remote delete"
        if sub in ("filter-branch", "filter-repo"):
            return "deny", "history rewrite"
        if (sub == "reset" and "--hard" in rest) or (sub == "clean" and any("f" in a for a in rest if a.startswith("-"))) \
                or (sub == "branch" and "-D" in rest) or (sub == "checkout" and "--" in rest) or sub == "stash" and "drop" in rest:
            return "ask", f"git {sub} throws away work"
    if prog in CLOUD and any(KILL_VERBS.match(a.lower()) for a in args):
        return "deny", f"{prog} with a destructive verb; the agent does not get to delete infrastructure"
    if prog == "terraform" and "-auto-approve" in args:
        return "deny", "terraform without a human approving the plan"
    if prog in SQL_CLIENTS and SQL_KILL.search(" ".join(args)):
        return "deny", "destructive SQL from the shell"
    if prog == "docker" and args[:2] in (["system", "prune"], ["volume", "rm"], ["volume", "prune"]):
        return "ask", "docker data removal"
    if prog in ("curl", "wget"):
        if any(a.startswith("@") or "=@" in a for a in args) or {"-T", "--upload-file"} & set(args):
            return "ask", "uploading a local file"
    if prog in ("nc", "ncat", "socat", "scp", "rsync") and paths:
        return "ask", f"{prog} moves data off the box"
    return None


def check_bash(cmd, cwd):
    if re.search(r"(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b", cmd):
        return "deny", "pipe-to-shell install; download it, read it, then run it"
    parts = unnest(cmd)                 # substitution bodies get the same checks as the outer command
    if re.search(r"\$\(|`", parts[-1]):
        verdict = "ask", "command substitution too tangled to read"
    else:
        verdict = None
    try:
        for part in parts:
            here = cwd
            for seg in segments(part):
                if seg[0] == "cd":                    # follow cd so relative paths resolve honestly
                    here = resolve(seg[1] if len(seg) > 1 else "~", here)
                    continue
                v = check_segment(seg, here)
                if v and v[0] == "deny":
                    return v
                verdict = verdict or v
    except ValueError:
        return "ask", "could not parse the command (unbalanced quotes?)"
    return verdict


def check_file(tool, path, cwd):
    real = resolve(path, cwd)
    if SECRET.search(real):
        return "deny", f"{tool} on a credential file: {real}"
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit") and not writable(real):
        return "deny", f"{tool} outside the project: {real}"
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)
    tool, ti = event.get("tool_name", ""), event.get("tool_input", {}) or {}
    cwd = event.get("cwd") or ROOT
    if tool == "Bash":
        verdict = check_bash(ti.get("command", ""), cwd)
    elif "file_path" in ti or "notebook_path" in ti:
        verdict = check_file(tool, ti.get("file_path") or ti.get("notebook_path"), cwd)
    else:
        verdict = None
    if verdict is None:
        sys.exit(0)                     # no opinion: normal permission flow
    decision, reason = verdict
    # never log file contents; shortcut: a command line can still hold a token, redact if that bites
    target = str(ti.get("command") or ti.get("file_path") or ti.get("notebook_path") or "")[:300]
    try:
        with open(os.path.join(ROOT, ".claude", "leash.jsonl"), "a") as log:
            log.write(json.dumps({"ts": int(time.time()), "tool": tool, "decision": decision,
                                  "reason": reason, "target": target}) + "\n")
    except OSError:
        pass
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": f"leash: {reason}"}}))
    sys.exit(0)


if __name__ == "__main__":
    main()
