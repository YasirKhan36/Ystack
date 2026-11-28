# Merging with `full-send`

How `full-send` carries a change all the way through the merge.

[`full-send`](../skills/full-send/SKILL.md) runs every step of [`full-stop`](full-stop.md): the change on a branch, proof with `receipts`, the delivery review approving that exact revision, the PR, the `babysit` watch, and the readiness gate. Then, instead of handing you the PR, it merges.

Saying "full send" is the permission. It covers the commits, pushes, tests, and merge the workflow needs, so it doesn't stop to ask for each one. The merge still has to earn it:

- **The gate runs twice.** It passes once before the finish, then the agent fetches and runs it again right before merging, so nothing that landed in between slips past.
- **The merge goes through branch protection.** It uses a merge method the repository allows and pins the head it checked where the merge command supports it. It never uses `--admin` or any other bypass.
- **It reports what actually happened.** With a merge queue or auto-merge, it keeps watching until GitHub reports the PR merged, then gives you the merge commit SHA it saw, along with the proof and the decisions it made for you.

If the repository requires a human approval, that's the one thing it can't give itself. It stops with the PR ready and tells you the approval is all that's left.

Anything outside the grant, like deleting data, touching production, or closing a PR, still comes to you first. If you can't answer, the PR stays open and unmerged, and the agent's final reply starts with the question.
