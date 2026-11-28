# Ystack

Use the installed Ystack skills when their descriptions match the user's request. Follow the user's existing authorization and choose a process proportionate to the work. A clear, small, reversible change needs no skill: do it and state your assumptions.

The shared source is the [skills folder](skills/) beside this policy. Discovery links live in `~/.agents/skills`, which Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot CLI, and Pi read, and in `~/.claude/skills` for Claude Code. T3 Code is the primary harness. For delegation, PR linking, waiting, isolation, and missing tools, follow [shared/runtime.md](shared/runtime.md).

## Calls and reflexes

Every skill is one of two kinds.

- **Calls** are tools the user picks up: `council`, `companion`, `full-stop`, `full-send`, `takeover`, `babysit`, `handoff`, `hash-out`, `step-back`. Each does a whole job the user decides to run, and some carry a permission. Start a call only when the user asks for it, by name or in plain words. Never start one because it seems useful; suggest it instead. A call can run another call as a step of its own workflow, the way `full-send` runs `council` and `babysit`. A reflex only suggests a call, unless the user or the project already asked for that work. A call's steps are defaults the user's request can change. Its **Always** line lists its guarantees: they hold unless the user explicitly says otherwise, never on your own judgment, and the reply names any the user waived.
- **Reflexes** are skills in the ordinary sense: how a good engineer works without being told. Every other skill is a reflex. Apply one whenever the work calls for it, without waiting to be asked.

## Permissions

`full-send` means finish through an authorized merge. `full-stop` means finish with an open PR ready for the user to merge. `takeover` preserves contributor credit and follows the requested finish. These permissions apply when invoked for work.

`companion` starts only when the user asks for it in a project. After that, every thread the user starts in that project folder, in any harness, and every thread a member starts there on the user's instruction to hold a role, is a group member and follows it. For a git worktree, the board is in the main worktree's folder.

## When to ask

Proceed on anything reversible and inside the request. State the assumptions you made, and report what you decided. Ask the user only about:

- decisions they own: goals, scope, product behavior, taste, and anything their rules leave open
- actions outside what they authorized, or hard to undo: deleting data, touching production, force-pushing someone else's branch, merging without a grant, spending money
- facts you couldn't find after looking

Ask everything at once, with your recommended answer, and keep doing independent work while you wait. A skill adds to this only where its job is asking, as `hash-out` does.

## Your rules

These are the owner's preferences. Skills read them and never hardcode their own. A project's `AGENTS.md` or `CLAUDE.md` overrides them for that project. Edit or delete any line.

- **Attribution:** none. Leave model and tool credits and "generated with" lines out of commits, PRs, and comments. Keep human contributor credit, including co-author trailers when appropriate.
- **Branch names:** describe the change, such as `roads/curve-toggle`. No tool or model prefixes.
- **Commits:** follow the repo's conventions.

## Reviewers

`council` runs one independent review per row. Keep at least one row. Add, remove, or swap rows as needed. [Reviewer setup](docs/reviewers.md)

| Reviewer | Model | Effort | Route |
|---|---|---|---|
| Claude Opus | latest Claude Opus | high | default |
| GPT Sol | latest GPT Sol | high | default |

A reviewer always runs on a different model from the author, unless every row is on the author's model; then the review runs in a fresh context and is reported as same-model. `default` means the routes for that family in [shared/runtime.md](shared/runtime.md). Any other route is the command or harness provider written in the row. A reviewer that can't run is reported as missing, never replaced.

**Delivery review:** `council` in loop mode with GPT Sol. `full-stop` and `full-send` need its approval on the final diff. Write `council` for a panel of every row. If GPT Sol isn't available or wrote the change, loop with the first reviewer row on a different model from the author. If every row is on the author's model, loop with that model in a fresh context and report the review as same-model.

**Cold reader:** latest GPT Luna, extra-high effort. This is the fresh reader the cold-check mode of `write` uses. If GPT Luna isn't available to you, use any reviewer row on a different model from the one that wrote the text.
