# Shipping with `full-stop`

How `full-stop` takes a branch to a PR that's proven, reviewed, and green, and leaves the merge to you. [`full-send`](full-send.md) runs the same steps and then merges.

[`full-stop`](../skills/full-stop/SKILL.md) is for leaving an agent alone with real work and checking the result later without redoing it. Ask for it and the agent takes the branch through five steps without waiting for you:

1. Finish the smallest change that meets the goal, on a branch.
2. Rebase onto the latest base, then prove it with `receipts`. That means running the checks CI runs, reproducing the bug and showing it gone, and exercising UI changes in the app. The output is saved as evidence.
3. Get the delivery review set in `POLICY.md`, a [`council`](council.md) panel or loop, to approve that exact revision.
4. Open or update the PR with the problem, the fix, and the proof in its description.
5. Watch it with [`babysit`](babysit.md). Its watcher is a script that tracks the exact commit on the PR, every required check, and every review thread, so a result for an older commit never counts. The agent fixes real findings and CI failures, and redoes the proof and review after any rebase or change to what was approved.

Before every push, a script checks the branch name and the outgoing commits against your attribution rules, so a model credit you didn't want never reaches the remote.

Then comes a readiness gate. The proof has to cover every change in the final diff, the review has to have approved that exact diff with no reviewer missing, and a live check runs on the current PR head right before the finish. `full-stop` ends there. It hands you an open PR, and it actively turns off auto-merge and merge queues so the PR can't merge without you. If it hits something outside what you authorized, such as deleting data, touching production, or force-pushing someone else's branch, it stops and asks you.

## A second look before you're back

The reviewers inside `full-stop` each get a fresh context, but the session that wrote the code writes their brief and decides which findings to act on. For a PR you're leaving unattended, two habits add a check from a clean context. Both use [`companion`](companion.md) threads, since a companion thread starts from the board, not from the author's conversation.

- **A verifier member.** Before stepping away, start a second thread, ideally on the other model, as a reviewer member. It checks the PR with its own fresh context and the board's record of what the change is supposed to do. The author's reasoning doesn't come with it. A one-off subagent check gets only the author's summary and returns a single verdict. A verifier member can see the PR change, recheck it after new pushes, and leave its findings where the author's thread reads them.
- **A takeover pass.** Run `full-stop` in one thread to get a branch to a reviewed PR. Then open a fresh companion thread and use [`takeover`](takeover.md) on that PR. The new thread starts with only the goal from the board and the PR as it stands. It has none of the first thread's reasoning, trade-offs, or opinions about what was good enough. It verifies the work against what was asked for, finishes or fixes what's missing, and keeps the original author's credit. That gives you a check from a clean context on the actual goal, rather than one muddled by the session that wrote the code.
