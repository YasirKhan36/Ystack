---
name: takeover
description: Use when the user asks you to take over inherited work in a PR, branch, or agent thread.
---

# Takeover

Continue the inherited work to the user's requested finish and preserve the original contributors' credit.

**Always:** the original contributors keep their authorship and credit, and the inherited work is verified again independently, not taken on trust.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

1. Read the source PR, branch, or thread for findings and user corrections. Match the handoff to the current head and any uncommitted work. Treat the handoff as context, not proof, and do not defend an implementation only because another agent built it.
2. For a replacement PR, import the original commits onto a new branch and add your fixes separately. Honor an explicit in-place or stacked continuation. Preserve unrelated work and obtain authorization before changing the original PR.
3. Preserve Git authorship and existing co-author trailers. Credit contributors in the new PR and link the original. If the work is squashed, carry human author and co-author credit into the squash commit using verified identities.
4. Fetch the intended base and check whether the goal still fits it: the base may already solve it, or APIs and invariants may have moved. Rebase, resolving conflicts to keep both the work's intent and the base's newer behavior, and compare with `git range-diff`. Keep intended behavior, and rework only what the same goal needs. If the work is superseded or no longer fits, stop and say so. Recheck the source PR for changes made during the takeover.
5. Use [receipts](../receipts/SKILL.md) to verify the original failure and realistic workflows independently.
6. When the finish includes a PR, open it as in the [delivery steps](../full-send/references/delivery.md), and watch it with [babysit](../babysit/SKILL.md). Merge or close the original PR only when authorized.

**Reply:** What you inherited and changed, observed verification, preserved credit, and any remaining decision.
