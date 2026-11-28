# Proving and shipping work

How `repro`, `full-stop`, and `full-send` let you leave an agent alone with real work and check the result later without redoing it.

**[`repro`](../skills/repro/SKILL.md)** starts from a feedback loop. Most bad agent fixes come from the agent reading code, forming a theory, and editing until the symptom seems to go away. This skill makes it build a feedback loop first: one command that fails on your exact symptom, gives the same result every run, takes seconds, and doesn't need you. The skill lists ten ways to get one, from a failing test or a curl script up to a `git bisect run` harness or a fuzz loop for bugs that only happen sometimes. It then tightens the loop by pinning time, seeding random numbers, and isolating the network until the result is repeatable.

Only then does the agent theorize. It writes three to five ranked hypotheses that each could be proven wrong, tests them one variable at a time, and tags its debug logging with a unique prefix so every line can be found and removed afterwards. The fix is the smallest change to the root cause. Where there's a test seam, the reproduction becomes a test that is watched failing and then passing. After three failed fixes, it stops and raises the design with you instead of trying a fourth. The reply includes the loop command with its failing and passing output, copied exactly.

The feedback loop is also what lets the agent work on its own. A command that goes red and then green is something the agent can check without asking you whether the bug is fixed.

**[`full-stop`](../skills/full-stop/SKILL.md) and [`full-send`](../skills/full-send/SKILL.md)** carry that through to the PR. Ask for either one and the agent takes the branch through five steps without waiting for you:

1. Finish the smallest change that meets the goal, on a branch.
2. Prove it with `receipts`. That means running the checks CI runs, reproducing the bug and showing it gone, and exercising UI changes in the app. The output is saved as evidence.
3. Get the delivery review set in `POLICY.md`, a `council` panel or loop, to approve the current diff.
4. Rebase, then open or update the PR with the problem, the fix, and the proof in its description.
5. Watch it with `babysit`, fixing real findings and CI failures, and redoing the proof and review whenever the behavior changes.

Then comes a readiness gate. The proof has to cover every change in the final diff, the review has to have approved that exact diff with no reviewer missing, and a live check runs on the current PR head right before the finish. `full-stop` ends there. It hands you an open PR, and it actively turns off auto-merge and merge queues so the PR can't merge without you. `full-send` goes on to merge through branch protection, never with an admin bypass, and reports the merge commit SHA it saw. If either one hits something outside what you authorized, such as deleting data, touching production, or force-pushing someone else's branch, it stops and asks you.

**A second look before you're back.** The reviewers inside `full-stop` each get a fresh context, but the session that wrote the code writes their brief and decides which findings to act on. For a PR you're leaving unattended, two habits add a check from a clean context. Both use `companion` threads, since a companion thread starts from the board, not from the author's conversation.

- **A verifier member.** Before stepping away, start a second thread, ideally on the other model, as a reviewer member. It checks the PR with its own fresh context and the board's record of what the change is supposed to do. The author's reasoning doesn't come with it. A one-off subagent check gets only the author's summary and returns a single verdict. A verifier member can see the PR change, recheck it after new pushes, and leave its findings where the author's thread reads them.
- **A takeover pass.** Run `full-stop` in one thread to get a branch to a reviewed PR. Then open a fresh companion thread and use `takeover` on that PR. The new thread starts with only the goal from the board and the PR as it stands. It has none of the first thread's reasoning, trade-offs, or opinions about what was good enough. It verifies the work against what was asked for, finishes or fixes what's missing, and keeps the original author's credit. That gives you a check from a clean context on the actual goal, rather than one muddled by the session that wrote the code.
