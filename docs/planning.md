# Planning and building

How `game-plan` and `build` turn settled decisions into working code, with every task ending in a check the agent runs itself. The decisions come first, from [`hash-out`](hash-out.md) or a spec you already have.

## Plan: `game-plan`

[`game-plan`](../skills/game-plan/SKILL.md) writes the plan a fresh implementer could follow without asking you anything. It starts by mapping which file owns which responsibility, then splits the work into tasks that each deliver one behavior you could check, small enough for one review. Every task names its files, the exact interfaces it consumes and produces, and the command that proves it, with the expected result:

```markdown
### Task 2: Reject expired invite tokens

Files: `src/invites/accept.ts`, `src/invites/accept.test.ts`
Consumes: `InviteToken { id, expiresAt: Date }` from Task 1
1. Test: accepting a token whose `expiresAt` is in the past returns `{ ok: false, reason: "expired" }`.
2. Code: compare `expiresAt` with the injected `clock.now()`, not `Date.now()`.
Check: `npm test -- accept` → 1 new test passes, 0 failures.
```

The plan decides what an implementer couldn't infer and leaves ordinary coding judgment to them. Before handing it over, it checks that every requirement maps to a task and that names and types agree across tasks. It can publish the tasks as issues in dependency order, with blockers linked.

## Build: `build`

[`build`](../skills/build/SKILL.md) carries out a spec, a plan, or a set of tickets without stopping for routine permission. A task is done only when its check passes on the current code, and the build is done only when the full suite and the original request pass through the normal entry point.

For a plan with several tasks, it first scans the plan for tasks that contradict each other or would fail review, so problems surface before any code is written. Then it picks a mode. Coupled or small tasks run inline. Independent ones go to helpers, in parallel only when their files don't overlap, each in its own worktree. Every helper gets a brief that names its scope, what it must not touch, and what to return. The parent reads every report, checks the diffs for overlap, and runs the combined suite itself.

The repetitive parts are scripts, not instructions. `task-brief` pulls one task out of the plan so its text never has to pass through the parent's context. `task-start` records the commit each task's review range starts from, `task-done` runs the task's check and records the task complete only if it passes, and `review-package` gathers the diff a reviewer needs into one file. For work that may outlast a session, a ledger in `.ystack/work/` records task states, checks, and decisions, so a new session resumes from it.

Ask for tests first, or work in a repo that requires them, and `build` switches to test-first mode. Each change goes in as a vertical slice: one test, run and seen failing for the reason it should, then the smallest code that passes it, then cleanup while it's green. A test that passes on its first run gets questioned, because it's testing existing behavior or nothing. The reply reports why each slice went red and that it went green.

When the plan and the code disagree, `build` follows the spec, makes the smallest correction, and records why. Review findings go through a fix loop that checks each one against the code before acting on it. After three failed fixes on one problem, it switches to `repro` instead of guessing a fourth time. It lands the work the way you asked, through `full-stop` or `full-send` if you invoked one, and reports each check with the output it saw.

**With thanks.** Some of `build`'s guides are other people's work, nearly word for word. The test and mocking guides come from [Matt Pocock](https://github.com/mattpocock)'s `tdd` skill, and the guide to writing good tests comes from `test-driven-development` in [Jesse Vincent](https://github.com/obra)'s [Superpowers](https://github.com/obra/superpowers). The `task-start` and `task-done` scripts began as Jesse's, from Superpowers' `executing-plans`, with small changes.
