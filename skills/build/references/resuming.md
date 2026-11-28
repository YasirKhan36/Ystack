# Resuming

1. Run `bash <skill>/scripts/sdd-workspace PLAN_FILE` from the plan's working tree. It finds the workspace by its `plan-path` marker and moves a matching legacy `.superpowers/sdd/` workspace into `.ystack/work/` if needed. Open `progress.md` in the returned folder and read the spec, current task, decisions, BASE, checks, and open findings. For an older ledger with no marker, confirm which plan owns it before writing its `plan-path` and rerunning the helper.
2. Reconcile each entry with `git log`, `git status`, and the files. A "done" line holds only for the revision it recorded: later edits, a failed rerun, a reopened finding, or a changed requirement reopen the task. Append the new state; don't rewrite history.
3. Resume at the first unfinished task, or at a pending fix from its last verified state. Keep the original BASE so the review covers the whole task range, including uncommitted and untracked work.
4. Rerun a check when the code or its dependencies changed since it last passed.
5. Leave other plans' workspaces and the user's unrelated edits alone.
