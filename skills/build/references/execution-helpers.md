# Execution helpers

Optional scripts for a ledger kept under `.ystack/work/<plan>/` (self-ignored, one folder per plan path). Run them from the target repository's checkout, calling each script by its absolute path in this skill's `scripts/` folder.

- `bash <skill>/scripts/sdd-workspace PLAN_FILE` prints the plan's scratch folder.
- `bash <skill>/scripts/task-brief PLAN_FILE N` prints the `### Task N` section.
- `bash <skill>/scripts/task-start PLAN_FILE N` prints the brief and the current BASE.
- `bash <skill>/scripts/task-done PLAN_FILE N BASE -- COMMAND ARGS...` runs the check and records the task done only on exit 0.
- `bash <skill>/scripts/review-package PLAN_FILE BASE HEAD` packages the committed range BASE..HEAD for review. Review uncommitted work from `git diff` separately.

Keep the BASE these scripts record when a task spans several commits. Run two executions of the same plan in separate worktrees.
