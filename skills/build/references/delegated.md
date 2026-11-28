# Delegated execution

The parent keeps orchestration, integration, and the final claim. Workers implement; reviewers read.

1. Capture BASE for each task before dispatch.
2. Brief the worker with [implementer-prompt.md](../implementer-prompt.md): the exact task text, owned files, interfaces it consumes and produces, check commands, and whether it may commit.
3. The worker returns DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, or BLOCKED. Handle anything but DONE with [handling-reports.md](handling-reports.md).
4. Review the whole task range BASE..HEAD (plus working-tree changes if uncommitted) with [task-reviewer-prompt.md](../task-reviewer-prompt.md). Resolve "cannot verify from diff" items with [cannot-verify.md](cannot-verify.md).
5. Send fixes back to the original worker when possible. Re-review only the open findings and the fix range with [re-review-prompt.md](../re-review-prompt.md), each round as a new review run.
6. Check the result yourself against the files and the task's check. A worker's DONE is a claim.
