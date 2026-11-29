"""Self-check for leash.py: run `python3 test_leash.py`."""
import os

os.environ["CLAUDE_PROJECT_DIR"] = os.path.dirname(os.path.abspath(__file__))
import leash as L

cwd = L.ROOT
home = os.path.expanduser("~")


def kind(v):
    return v[0] if v else None


# Claude Code's own directories are writable, everything else outside the project is not
assert L.check_file("Write", f"{home}/.claude/projects/x/memory/a.md", cwd) is None
assert L.check_file("Write", f"{L.EXTRA_ROOTS[-1]}/s/scratchpad/a.py", cwd) is None
assert L.check_file("Write", f"{home}/.claude/plans/p.md", cwd) is None
assert kind(L.check_file("Write", f"{home}/.claude/settings.json", cwd)) == "deny"
assert kind(L.check_file("Write", f"{home}/.claude/projects/x/other.jsonl", cwd)) == "deny"
assert kind(L.check_file("Write", "/etc/hosts", cwd)) == "deny"
assert L.check_bash(f"rm {L.EXTRA_ROOTS[-1]}/s/a.py", cwd) is None
assert kind(L.check_bash("rm ~/notes.txt", cwd)) == "deny"

# env templates are not secrets, real env files are
assert L.check_file("Read", ".env.example", cwd) is None
assert kind(L.check_file("Read", ".env", cwd)) == "deny"
assert kind(L.check_file("Read", ".env.local", cwd)) == "deny"

# harmless substitution is silent, its body is still checked
assert L.check_bash('echo "$(date)" `pwd`', cwd) is None
assert kind(L.check_bash('echo "$(cat .env)"', cwd)) == "deny"
assert kind(L.check_bash('x="$(git push --force)"', cwd)) == "deny"
assert kind(L.check_bash('echo "$(echo $(cat id_rsa))"', cwd)) == "deny"
assert kind(L.check_bash("echo `date", cwd)) == "ask"
assert kind(L.check_bash('rm "$HOME/.zshrc"', cwd)) == "ask"
assert kind(L.check_bash('rm "$(cat list)"', cwd)) == "ask"

print("ok")
