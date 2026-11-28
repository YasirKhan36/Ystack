# Delegated execution

The parent keeps orchestration, integration, and the final claim. Workers implement; reviewers read.

1. Capture BASE for each task before dispatch.
2. Brief the worker with [implementer-prompt.md](../implementer-prompt.md): the exact task text, owned files, interfaces it consumes and produces, check commands, and whether it may commit.
3. An isolated worker returns its worktree path and either commit SHAs (if authorized) or a patch that includes untracked work. The worker returns DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, or BLOCKED. Handle anything but DONE with [handling-reports.md](handling-reports.md).
4. In the worker's checkout, review the whole task range BASE..HEAD (plus working-tree changes if uncommitted) with [task-reviewer-prompt.md](../task-reviewer-prompt.md). Resolve "cannot verify from diff" items with [cannot-verify.md](cannot-verify.md).
5. Send fixes back to the original worker when possible. Re-review only the open findings and the fix range with [re-review-prompt.md](../re-review-prompt.md), each round as a new review run.
6. Inspect each worker's diff and integrate it in task order. Cherry-pick the reviewed commits or run `git apply --check` and apply the reviewed patch. Resolve overlap, then run the task checks and the combined suite in the parent checkout.
