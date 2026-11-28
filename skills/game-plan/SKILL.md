---
name: game-plan
description: "Use when a multi-step implementation needs executable repository-specific tasks or tickets from an existing spec or requirements."
---

# Game Plan

Write a plan that makes every decision a fresh implementer could not infer, and leaves ordinary coding judgment to them. Use the repo's plan convention, or `docs/plans/<topic>.md` when the plan should last.

## Header

Goal, architecture, stack, source spec, exact global constraints, the execution method if chosen, and the main review risks. Then map which file owns which responsibility before you split tasks.

## Tasks

Use `### Task N` headings; `build` parses them. Each task delivers one checkable behavior and fits one review. Fold setup and docs into the task they serve. Each task names:

- the files it touches and the interfaces it consumes and produces, with exact names, types, and binding values;
- the steps, where a code step gives the interface and any non-obvious algorithm choice, and a test step gives the behavior and assertion;
- the check, as a command and its expected result.

```markdown
### Task 2: Reject expired invite tokens

Files: `src/invites/accept.ts`, `src/invites/accept.test.ts`
Consumes: `InviteToken { id, expiresAt: Date }` from Task 1
1. Test: accepting a token whose `expiresAt` is in the past returns `{ ok: false, reason: "expired" }`.
2. Code: compare `expiresAt` with the injected `clock.now()`, not `Date.now()`.
Check: `npm test -- accept` → 1 new test passes, 0 failures.
```

Write test-first steps only where TDD is required or a specific regression needs one. Do not transcribe code the interface and tests already determine.

## Self-review

- Every requirement maps to a task.
- Names, types, signatures, and values agree across tasks.
- Every task ends on a check an implementer can run.
- The plan is no longer than the work needs.

If the user wants the tasks as issues, publish one issue per task to their tracker, in dependency order, with each blocker linked. Go on to `build` if the user already asked for execution.

**Reply:** the plan path, the task count, and any decision left open for the user.
