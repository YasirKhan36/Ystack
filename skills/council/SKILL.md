---
name: council
description: Use when the user requests a council, a review loop, independent reviews from other models, or feedback from every configured reviewer.
---

# Council

Get the work reviewed by reviewers who did not write it, then check their findings against the code. Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

**Always:** reviewers who didn't write the work, on a different model whenever the roster has one; every reviewer gets the same frozen snapshot; every finding is answered in the ledger; an approval counts only for the revision it reviewed.

Take reviewers from the Reviewers table in the loaded `POLICY.md`, or from the request ("council with Opus and Gemini"). Without either, check the project's instructions, then use Claude Opus and GPT Sol at high effort, or whichever of the two you can reach. Reviewers run on a different model from the author. Skip a row on the author's model and say so. If every row is on the author's model, run it in a fresh context and report the review as same-model. State the lineup you used. Never substitute a model for one that cannot run. Report it as missing.

Two modes:

- **Panel** (default): one review from every reviewer, reconciled once per snapshot.
- **Loop**: one reviewer in rounds until it approves the final diff. Use the reviewer the user names, the configured Delivery review for delivery work, or the first roster row on a different model from the author for a manual loop without a named reviewer. Keep that reviewer across rounds.

A council request grants permission to review. Edit files, push, or update a PR only when the user also asked for that.

## 1. Freeze what is reviewed

Isolate the change with `git status --short` and keep unrelated work out of scope. For a named PR, read `baseRefName,baseRefOid,headRefOid` with `gh pr view` or the harness equivalent. From the base repository, fetch `refs/heads/<base>` and `refs/pull/<number>/head` (also for fork PRs), and verify the fetched commits match those OIDs. Retry if either moved. Compute the merge base from those two commits and snapshot with `--base <merge-base-sha> --head <pr-head-sha>`. For local work, use the fetched default branch to find the merge base. For a design that has no code yet, review the document.

If the user asked for fixes, fix what you already know about and run the covering checks first. For a UI change, give every reviewer the same before-and-after evidence.

Run [the snapshot helper](scripts/review-snapshot.py) from the source repository with `--base <sha>`. It captures HEAD by default. For uncommitted work, append `-- <path> ...` and name all in-scope staged, unstaged, and relevant untracked paths. The snapshot overlays the working versions of those paths on HEAD without changing your index. For staged-only review, use a commit representing the staged input or clearly report that this helper captures the working version.

Record the returned revision, source directory, diff, and exact scope. Check that the patch covers the requested work. Every reviewer gets that same snapshot or an exact copy, with no edits to it. For a design outside Git, copy the exact document once and record its SHA-256.

## 2. Start the reviewers

Start the selected reviewers in fresh contexts with their configured models and efforts. Give each only the snapshot and brief, and tell it to read only the snapshot. A fresh-context T3 delegate or native subagent qualifies; its independence comes from starting without the author's conversation. When a route can enforce read-only access to the snapshot alone, as the GPT CLI route's sandbox does, use that. Record a route as enforced only when it does, and a tools-and-folder limit like the Claude CLI route as confined. Record for each reviewer whether its isolation was enforced or instructed. Start reviewers in parallel when you can. Record the model and effort each run used and wait as the runtime rules describe.

Every reviewer gets the same self-contained brief. The format it asks for is the [shared findings format](references/ystack-runtime.md#review-findings-and-verdicts).

```
Review only. Do not edit files, commit, push, comment, or start agents.
Snapshot: <source path>  Diff: <patch path>  Revision: <snapshot revision>
Goal: <what the work must do>  Out of scope: <...>  Checks run: <results>
Read the patch and surrounding files from the snapshot only. Run read-only checks.
Find bugs, broken callers,
missing requirements, and code the goal does not need. Skip style unless it hides a bug.
Reply in the Ystack findings format: F-numbered findings marked blocker, should,
or nit, each with Claim, Evidence, and Fix, then VERDICT: APPROVE or CHANGES
and the exact Revision reviewed.
Later rounds: mark each earlier ID resolved or still open, with the reason.
```

## 3. Reconcile

Check every finding against the files yourself. Fix the ones you accept with the smallest change when the user asked for fixes. Otherwise report them. Answer the rest with evidence: a file and line, a test, or command output. Do not agree just to end the review. Keep a ledger with the ID, reviewer, outcome (fixed, disputed, or declined), and reason.

If your fixes changed the input, capture a new snapshot and start a fresh review. Each round is a new delegation for every reviewer. Send the brief, the delta since the last round, and the ledger. Later rounds look only at changed code and open findings.

Accept a verdict only if its revision matches the round. Before reporting approval, rerun the snapshot command with the same base, head option, and scope plus `--expect <revision>`. For a named PR, first re-read its live base and head OIDs and start a new round if either changed. For a standalone document, compare its current SHA-256. If the input changed, the verdict belongs to the old input. Capture and review the current input before calling it approved.

## Rounds

- Panel: stop when every reviewer approves the current revision.
- Loop: three rounds by default. Go to five only for an open blocker or should in security, permissions, data loss, or concurrency, or when the user asks. Stop early once the current diff is approved and only nits remain.
- A finding still disputed after two replies, or a round limit reached without approval, goes to the user, with each side in two or three lines.

**Reply:** each reviewer's model and effort, the rounds, every verdict as returned, the fixes made, what was declined and why, and anything still open. Put this in a PR description only when the user asked for a PR update.
