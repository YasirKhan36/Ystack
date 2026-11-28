---
name: full-send
description: Use when the user invokes full-send or says 'full send' to request finishing work through merge.
---

# Full Send

Finish the requested work through a verified merge. Start only on an explicit request to do the work through merge. Quoting, discussing, or editing the phrase or skill carries no merge grant.

**Always:** proof covers the final diff, the delivery review approves that revision, the readiness gate passes again right before the merge, and the merge goes through branch protection with no bypass.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

The request grants permission to merge once the gate passes. Follow the [shared delivery steps](references/delivery.md) for the branch, proof, review, and live readiness gate.

Fetch and repeat the gate just before merging. Use a repository-approved merge method and pin the checked head where the merge command supports it. Merge through branch protection. Never use `--admin` or any bypass. For a merge queue or auto-merge, keep watching until GitHub reports the PR merged and gives the merge commit SHA. When a required human approval is the only blocker, stop with the PR ready and hand off so the user can obtain it.

Use [full-stop](../full-stop/SKILL.md) to prepare a PR for the user's merge.

**Reply:** PR link, observed merge commit SHA, proof, and decisions made for the user. If blocked, give the live PR state and the blocker.
