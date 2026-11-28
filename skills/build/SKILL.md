---
name: build
description: "Use when implementing an existing specification, plan, or tickets, including test-first, inline, delegated, or parallel multi-step execution."
---

# Build

Build what the spec, plan, or tickets describe, task by task, without stopping for routine permission. Done when every task's check has passed on the current code, the final check through the normal entry point has passed, and no material finding is open.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

## Set up

1. A spec or ticket is enough to start. Add only the task detail you need; use `game-plan` when the work needs an executable plan first. When the user or the repo asks for test-first, build each task with [test-first](references/test-first.md).
2. For a plan with several tasks, run the [pre-flight scan](references/preflight.md) once before Task 1.
3. Choose a mode. Work [inline](references/inline.md) when tasks are coupled or small. [Delegate](references/delegated.md) when tasks are independent and well specified; run them in parallel only when their writes do not overlap.
4. Keep a ledger only when the work may span sessions or a context compaction: plan path, starting commit, task states, check commands and results, decisions, and open findings. Put it in the repo's scratch convention or in `.ystack/work/<plan>/`, which the [execution helpers](references/execution-helpers.md) create and ignore. To pick up such work, follow [resuming](references/resuming.md).

## Each task

1. Record BASE when the task's commits will be reviewed as a range.
2. Implement through the normal entry points, keeping existing callers and data working.
3. Run the task's focused checks and the typechecker. Read the output.
4. When the plan conflicts with the spec or the code, follow the spec, make the smallest correction, and record why. Ask only when the choice belongs to the user or access is missing.
5. Mark the task done only after its check passes, then start the next one.

Resolve review findings with the [fix loop](references/fix-loop.md). After three failed fixes on one problem, switch to `repro`.

## Parallel work

Split only work that has separate files, separate state, and no ordering between pieces. Related failures often share a cause: investigate them together first. Batch [small same-shape edits](references/batching.md) into one brief.

Each brief names one focused scope, pastes the context the worker needs (error text, test names, file paths), states what it must not change, and says what to return:

- BAD: "Fix the race condition."
- GOOD: "Fix the 3 failing tests in `src/agents/abort.test.ts` (names and errors below). Do not just raise timeouts; find the cause. Do not change files outside `src/agents/`. Return the cause, the files changed, and the test output."

In T3 Code, call `orchestrator_capabilities` once, then start one `delegate_task` per piece with model and effort in `target.options` and worktree isolation in its arguments when needed. Outside T3, use native subagents. Do local work while they run. When they return, read every report, check the diffs for overlapping edits, and run the combined suite yourself.

## Finish

Run the [final review](references/final-review.md): the full suite, the original request through its normal entry point, and `red-pen` when the workflow calls for an independent review. Stage only files this work owns. Land the work the way the user asked, through `full-stop` or `full-send` if they invoked one. Otherwise leave the branch and say how to land it. Never guess a merge target.

**Reply:** what was built, each check command with its observed result, decisions and corrections to the plan, and any open finding or unverified part.
