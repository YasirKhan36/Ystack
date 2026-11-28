# Ystack

Use the installed Ystack skills when their descriptions match the user's request. Follow the user's existing authorization and choose a process proportionate to the work. A clear, small, reversible change needs no skill: do it and state your assumptions.

The shared source is the [skills folder](skills/) beside this policy. Discovery links live in `~/.agents/skills`, which Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot CLI, and Pi read, and in `~/.claude/skills` for Claude Code. T3 Code is the primary harness. For delegation, PR linking, waiting, isolation, and missing tools, follow [shared/runtime.md](shared/runtime.md).

`full-send` means finish through an authorized merge. `full-stop` means finish with an open PR ready for the user to merge. `takeover` preserves contributor credit and follows the requested finish. These permissions apply when invoked for work.

`companion` starts only when the user asks for it in a project. After that, every thread the user starts in that project folder, in any harness, is a group member and follows it. For a git worktree, the board is in the main worktree's folder.

## When to ask

Proceed on anything reversible and inside the request. State the assumptions you made, and report what you decided. Ask the user only about:

- decisions they own: goals, scope, product behavior, taste, and anything their rules leave open
- actions outside what they authorized, or hard to undo: deleting data, touching production, force-pushing someone else's branch, merging without a grant, spending money
- facts you couldn't find after looking

Ask everything at once, with your recommended answer, and keep doing independent work while you wait. A skill adds to this only where its job is asking, as `hash-out` does.

## Your rules

These are the owner's preferences. Skills read them and never hardcode their own. A project's `AGENTS.md` or `CLAUDE.md` overrides them for that project. Edit or delete any line.

- **Attribution:** none. Don't add model names, co-author trailers, or "generated with" lines to commits, PRs, or comments.
- **Branch names:** describe the change, such as `roads/curve-toggle`. No tool or model prefixes.
- **Commits:** follow the repo's conventions.

## Reviewers

`council` runs one independent review per row. Keep at least one row. Add, remove, or swap rows as needed. [Reviewer setup](docs/reviewers.md)

| Reviewer | Model | Effort | Route |
|---|---|---|---|
| Claude Opus | latest Claude Opus | high | default |
| GPT Sol | latest GPT Sol | high | default |

`default` means the routes for that family in [shared/runtime.md](shared/runtime.md). Any other route is the command or harness provider written in the row. A reviewer that can't run is reported as missing, never replaced.

**Delivery review:** `council` in loop mode with GPT Sol. `full-stop` and `full-send` need its approval on the final diff. Write `council` for a panel of every row. If GPT Sol isn't available to you, loop with the first reviewer row instead.

**Cold reader:** latest GPT Luna, extra-high effort. This is the fresh reader the cold-check mode of `write` uses. If GPT Luna isn't available to you, use any reviewer row on a different model from the one that wrote the text.
