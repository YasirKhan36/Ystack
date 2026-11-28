# Security

Ystack is Markdown instructions plus a small Python installer and a few bundled scripts. Skills tell coding agents to run commands, open pull requests, and start other agents, so an instruction that could make an agent leak secrets, run something destructive, or act outside what the user authorized counts as a security problem here.

## Reporting a problem

Please don't open a public issue. Use the [private reporting form](https://github.com/YasirKhan36/Ystack/security/advisories/new) instead, and include:

- the skill or file involved
- the request you gave the agent and the harness you used
- what the agent did, and what it should have done instead

You'll get a reply within a week. Fixes go out on `main`, with a note in the release.

## What's in scope

- Skill instructions that lead an agent to expose secrets, skip a permission check, or take an action the user didn't authorize
- The installer, `tools/install.py`, changing files outside what its preview shows, or a rollback that doesn't restore them
- Bundled scripts under `skills/*/scripts/`

Problems in Claude Code, Codex, T3 Code, or other harnesses themselves should go to those projects.
