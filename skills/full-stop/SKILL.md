---
name: full-stop
description: Use when the user requests the full-stop workflow to prepare a PR for their merge, including the phrase 'full stop' in that workflow context.
---

# Full Stop

Prepare an open PR for the user to merge. An explicit full-stop request grants the branch and testing permissions in the [shared delivery steps](../full-send/references/delivery.md). Follow those steps through the readiness gate and hand off.

**Always:** proof covers the final diff, the delivery review approves that revision, the readiness gate passes on the live PR, and the PR is never merged, auto-merged, or queued.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

Never merge, enable auto-merge, enter a merge queue, push to the default branch, bypass protection, or delegate those actions.

Before work, before every push, and before handoff, check any existing PR for auto-merge and merge-queue membership. Disable auto-merge and dequeue the PR if set. Verify both are off before continuing. If you cannot prevent automatic merging, report the blocker. Include any changes to these settings in the handoff.

- **Ready to merge** when the live gate passes and the PR is open.
- **Waiting for required approval** when a required human approval is the only blocker. Hand off so the user can obtain it.
- **Blocked** when another condition prevents readiness. Give the blocker, what you tried, and what is needed.
- If someone else merged it, report the observed merge.

**Reply:** PR link, final head SHA, verdict, proof, review outcome, remaining risks, and whether the PR is open and unmerged.
