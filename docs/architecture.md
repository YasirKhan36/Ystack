# How Ystack fits together

Ystack is a folder of skills plus the small amount of glue that lets every coding agent on a machine find them. Nothing runs in the background; the agents read files.

## The three layers an agent sees

| Layer | File | When the agent reads it | What it holds |
|---|---|---|---|
| Policy | [`POLICY.md`](../POLICY.md) | Every session, through a pointer in the harness's global instruction file | Where the skills live, the default models, what `full-send`, `full-stop`, `takeover`, and `companion` permit |
| Skill | `skills/<name>/SKILL.md` | When the request matches the skill's `description`, or the user names it | One workflow: its steps, examples, and a `**Reply:**` line saying what "done" looks like |
| Runtime | [`shared/runtime.md`](../shared/runtime.md) | Only when a skill that delegates, handles PRs, or uses harness tools links it | How to start other agents in each harness, wait for them, link and watch PRs, and keep secrets out |

Every harness lists each skill's `name` and `description` at the start of a session and loads the body only when it is used, so a skill's description decides when it runs and its body costs nothing until then. Long material (templates, checklists, examples for one branch of a workflow) sits in the skill's `references/` folder and loads only at the step that links it.

Rules that apply to many skills live once, in `POLICY.md` or `shared/runtime.md`, instead of being repeated in each skill. Each skill that needs the runtime has `references/ystack-runtime.md`, a symlink to the one shared copy.

## How each harness finds the skills

`tools/install.py` links every skill folder into two places and adds a pointer to `POLICY.md` in each harness's global instructions.

| Harness | Skills folder | Global instructions | Starting another agent |
|---|---|---|---|
| T3 Code (primary) | its provider's folder | its provider's file | `delegate_task` |
| Claude Code | `~/.claude/skills` | `~/.claude/CLAUDE.md` | Agent tool; `codex exec` for GPT Sol |
| Codex | `~/.agents/skills` | `~/.codex/AGENTS.md` | native subagents; `claude -p` for Claude Opus |
| Cursor | `~/.agents/skills` | a user rule in Cursor's settings (added by hand) | native subagents |
| Gemini CLI | `~/.agents/skills` | `~/.gemini/GEMINI.md` | native subagents, or either CLI |
| OpenCode | `~/.agents/skills` | `~/.config/opencode/AGENTS.md` | native subagents |
| GitHub Copilot CLI | `~/.agents/skills` | `~/.copilot/copilot-instructions.md` | native subagents |
| Pi | `~/.agents/skills` | `~/.pi/agent/AGENTS.md` | native subagents on its configured model, or either CLI |

The installer writes the Codex and Claude Code pointers, plus pointers for other harnesses whose config directories exist. It keeps the older `~/.codex/skills/human` link when `human` is selected. Cursor users can add a user rule pointing at `POLICY.md`. In VS Code, use the workspace or user skill location supported by your Copilot version.

See [Installing and checks](install.md) for profiles, backups, rollback, and copying one skill.

## Records

[Curation](curation.md) records where every skill came from, the upstream commit each collection was compared against, and why each upstream skill was kept, merged, or dropped.
