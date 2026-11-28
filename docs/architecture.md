# How Ystack fits together

Ystack is a folder of skills plus the small amount of glue that lets every coding agent on a machine find them. Nothing runs unless a skill starts it, like the PR watcher or the design preview; otherwise the agents just read files.

## The three layers an agent sees

| Layer | File | When the agent reads it | What it holds |
|---|---|---|---|
| Policy | [`POLICY.md`](../POLICY.md) | Every session, through a pointer in the harness's global instruction file | Where the skills live, the default models, what `full-send`, `full-stop`, `takeover`, and `companion` permit |
| Skill | `skills/<name>/SKILL.md` | When the request matches the skill's `description`, or the user names it | One workflow: its steps, examples, and a `**Reply:**` line saying what "done" looks like |
| Runtime | [`shared/runtime.md`](../shared/runtime.md) | Only when a skill that delegates, handles PRs, or uses harness tools links it | How to start other agents in each harness, wait for them, link and watch PRs, and keep secrets out |

Every harness lists each skill's `name` and `description` at the start of a session and loads the body only when it is used, so a skill's description decides when it runs and its body costs nothing until then. Long material (templates, checklists, examples for one branch of a workflow) sits in the skill's `references/` folder and loads only at the step that links it.

Rules that apply to many skills live once, in `POLICY.md` or `shared/runtime.md`, instead of being repeated in each skill. Each skill that needs the runtime has `references/ystack-runtime.md`, a symlink to the one shared copy.

## Calls and reflexes

Every skill is one of two kinds, and the split is a design rule, not a label.

A **call** is a tool from the developer's side: a whole job you decide to run, like a review, a release, or a handoff. You pick the moment, and some calls carry a permission that only your request can grant, like the merge in `full-send`. So a call's description triggers only on the user's request, and `POLICY.md` tells agents never to start one on their own, only to suggest it. Inside a call, the steps are defaults the user's request can change. Each call names its guarantees in an `**Always:**` line, and those hold unless the user explicitly waives one, which the reply then reports.

A **reflex** is a skill in the ordinary sense: how a good engineer works. Reproduce before fixing, prove before claiming, isolate risky work, plan before a long build. Nobody should have to ask for those, so a reflex's description names the situations it fits, and the agent applies it whenever the work calls for it.

`POLICY.md` names the calls, and every other skill is a reflex. `tools/validate.py` holds the line: each call's description must trigger on the user's request, each call must have its `**Always:**` line, and the README lists each kind in its own table.

## How each harness finds the skills

`tools/install.py` selects harnesses from existing config folders or explicit `--harness` flags. It links the chosen profile into their skill roots and writes a `POLICY.md` pointer where the harness supports an instruction file.

| Harness | Skills folder | Global instructions | Reviewer launch route | Companion coordination |
|---|---|---|---|---|
| T3 Code (primary) | its provider's folder | its provider's file | `delegate_task` | Direct thread messages and shared board |
| Claude Code | `~/.claude/skills` | `~/.claude/CLAUDE.md` | Agent tool; `codex exec` for GPT Sol | Shared board at check-in |
| Codex | `~/.agents/skills` | `~/.codex/AGENTS.md` | native subagents; `claude -p` for Claude Opus | Shared board at check-in |
| Cursor | `~/.agents/skills` | a user rule in Cursor's settings (added by hand) | native subagents | Shared board at check-in |
| Gemini CLI | `~/.agents/skills` | `~/.gemini/GEMINI.md` | native subagents, or either CLI | Shared board at check-in |
| OpenCode | `~/.agents/skills` | `~/.config/opencode/AGENTS.md` | native subagents | Shared board at check-in |
| GitHub Copilot CLI | `~/.agents/skills` | `~/.copilot/copilot-instructions.md` | native subagents | Shared board at check-in |
| Pi | `~/.agents/skills` | `~/.pi/agent/AGENTS.md` | native subagents on its configured model, or either CLI | Shared board at check-in |

The installer skips personal skill collisions and prunes retired links owned by this checkout. Cursor users add a user rule pointing at `POLICY.md`. T3 Code reads the selected provider's configuration. In VS Code, use the workspace or user skill location supported by your Copilot version.

I've run the installer and validator against all seven selectable harness configurations in throwaway home folders on macOS, and CI runs the installer tests on Linux and macOS. The table shows how each harness is wired up. The companion board helper needs Git and a filesystem lock, so on Windows run it in WSL.

See [Installing and checks](install.md) for profiles, backups, rollback, and copying one skill.

[Curation](curation.md) records where every skill came from, the upstream commit each collection was compared against, and why each upstream skill was kept, merged, or dropped.
