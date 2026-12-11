Review this project's codebase and create or rewrite `README.md` and any supporting documentation as necessary.

## Target audience

The primary reader is a busy manager with ADHD who wants to quickly understand:

- What does this project do?
- Why is it useful?
- How do I install and run it?
- Where do I find the results?
- What do I need to watch out for?

The reader should not have to understand the implementation to use the project.

## README.md requirements

- Aim for a reading time of 60 seconds or less.
- Start with a one- or two-sentence plain-English description.
- Focus on outcomes and practical value rather than implementation.
- Put the quick-start instructions near the top.
- Provide working, copy-and-paste-ready commands.
- Clearly identify prerequisites.
- Use safe, non-destructive examples first, where applicable.
- Explain what successful execution looks like.
- Explain where to find output and how to interpret it.
- Highlight essential warnings, security considerations, and limitations.
- Use short paragraphs, descriptive headings, bullet points, and compact tables.
- Use bold text sparingly to highlight actionable information.

## Supporting documentation

If the README becomes too long, move additional information into separate Markdown files.

Create only the files that are justified by the project's complexity:

- `INSTALL.md` — Detailed installation, deployment, dependencies, credentials, and configuration.
- `TECHNICAL.md` — Architecture, implementation, supported formats, advanced options, exit codes, limitations, and testing.

Prefer one file for simple projects, two for moderately complex projects, and three when installation or deployment warrants its own document.

Cross-link the documents so readers can easily navigate between them. Avoid duplicating information.

## Writing style

- Direct, concise, professional, and approachable.
- Write for someone who is scanning rather than reading every word.
- Lead with the most important information.
- Prefer actionable instructions over lengthy explanations.
- Avoid walls of text, unnecessary background, marketing language, and filler.
- Avoid explaining obvious concepts.
- Do not mention ADHD in the generated documentation.
- Do not use decorative emojis.

## Accuracy requirements

- Inspect the actual source code, configuration files, build scripts, CLI arguments, tests, and existing documentation before writing.
- Verify commands, paths, flags, defaults, dependencies, and supported platforms against the codebase.
- Do not invent features or make unsupported claims.
- Preserve useful technical information from existing documentation by relocating it rather than deleting it.
- Clearly distinguish required steps from optional ones.
- Never expose actual credentials, secrets, or sensitive data in examples.
- Do not claim that commands or tests were successfully executed unless they actually were.
- Flag any discrepancies between existing documentation and the implementation.

## Deliverables

Create or update the Markdown files directly in the project repository.

Do not modify application code or behavior.

When finished, provide a brief summary of:

- Files created or updated.
- Information moved out of the README.
- Any discrepancies, assumptions, or unverified instructions.

The goal is **minimum cognitive load, maximum practical usefulness, and no loss of important technical information.**
