---
name: council
description: Use when the user requests a council, a review loop, independent reviews from other models, or feedback from every configured reviewer.
---

# Council

Get work reviewed by models that did not write it, then check every finding against the code. Done when each reviewer's verdict is in for the current revision and every finding has an outcome in the ledger.

**Always:** reviewers who didn't write the work, on a different model whenever the roster has one; every reviewer gets the same frozen snapshot; every finding is answered in the ledger; an approval counts only for the revision it reviewed.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools. A council request grants permission to review. Edit, push, or update a PR only when the user also asked for that.

## Start

Open a todo list with one entry per phase: Choose reviewers, Freeze, Review, Reconcile, Report.

## 1. Choose reviewers

1. Take reviewers from the request ("council with Opus and Gemini"), else the Reviewers table in `POLICY.md`, else the project's instructions, else Claude Opus and GPT Sol at high effort.
2. Skip any row on the author's model and say so. If every row is on the author's model, run it in a fresh context and report the review as same-model.
3. Report a reviewer that cannot run as missing. Never substitute another model. State the lineup you used.
4. Pick the mode. **Panel** (default) gets one review from every reviewer. **Loop** uses one reviewer in rounds until it approves: the reviewer the user names, the Delivery review for delivery work, or else the first row on a different model from the author. Keep the same loop reviewer across rounds.

## 2. Freeze what is reviewed

1. Run `git status --short` and keep unrelated work out of scope.
2. For a named PR, read `baseRefName,baseRefOid,headRefOid` with `gh pr view`. Fetch `refs/heads/<base>` and `refs/pull/<number>/head` from the base repository, including for fork PRs. Check the fetched commits match those OIDs, and retry if either moved. Snapshot with `--base <merge-base-sha> --head <pr-head-sha>`.
3. For local work, take the merge base from the fetched default branch.
4. If the user asked for fixes, fix what you already know about and run the covering checks first.
5. Run the [snapshot helper](scripts/review-snapshot.py) from the source repository with `--base <sha>`. It captures HEAD. For uncommitted work, append `-- <path> ...` and name every in-scope staged, unstaged, and untracked path. It overlays their working versions without touching your index. For a staged-only review, snapshot a commit of the staged input, or report that the helper captured the working version.
6. Record the returned revision, source directory, diff, and scope. Check the patch covers the requested work.
7. For a design with no code, copy the document once and record its SHA-256.
8. For a UI change, capture before-and-after evidence once, for every reviewer.

## 3. Review

1. Start every reviewer in a fresh context with its configured model and effort, in parallel when you can.
2. Give each the same snapshot, unedited, and the brief below, and tell it to read only the snapshot. A fresh-context T3 delegate or native subagent qualifies.
3. Use a route that enforces read-only access when one can, like the GPT CLI route's sandbox. Record each reviewer's isolation as enforced, confined (a tools-and-folder limit, like the Claude CLI route), or instructed.
4. Record the model and effort each run used. Wait as the runtime rules describe.

```
Review only. Do not edit files, commit, push, comment, or start agents.
Snapshot: <source path>  Diff: <patch path>  Revision: <snapshot revision>
Goal: <what the work must do>  Out of scope: <...>  Checks run: <results>
Read the patch and surrounding files from the snapshot only. Run read-only checks.
Find bugs, broken callers, missing requirements, and code the goal does not need.
Skip style unless it hides a bug.
Reply in the Ystack findings format: F-numbered findings marked blocker, should,
or nit, each with Claim, Evidence, and Fix, then VERDICT: APPROVE or CHANGES
and the exact Revision reviewed.
Later rounds: mark each earlier ID resolved or still open, with the reason.
```

The format is the [shared findings format](references/ystack-runtime.md#review-findings-and-verdicts).

## 4. Reconcile

1. Check every finding against the files yourself. Do not agree just to end the review.
2. Fix the ones you accept with the smallest change, when the user asked for fixes. Otherwise report them.
3. Answer the rest with evidence: a file and line, a test, or command output.
4. Keep a ledger: ID, reviewer, outcome (fixed, disputed, or declined), reason.
5. If your fixes changed the input, take a new snapshot and start a new round. Each round is a new delegation per reviewer, with the brief, the delta, and the ledger. Later rounds look only at changed code and open findings.
6. Accept a verdict only if its revision matches the round. Before reporting approval, rerun the snapshot with the same options plus `--expect <revision>`. For a named PR, re-read its live OIDs first. For a document, compare its SHA-256. If anything changed, the verdict belongs to the old input: review the current one.

Rounds:

- **Panel:** stop when every reviewer approves the current revision.
- **Loop:** three rounds by default. Go to five for an open blocker or should in security, permissions, data loss, or concurrency, or when the user asks. Stop once the current diff is approved and only nits remain.
- A finding still disputed after two replies, or a round limit reached without approval, goes to the user, with each side in two or three lines.

**Reply:** each reviewer's model, effort, and isolation; the rounds; every verdict as returned; the fixes made; what was declined and why; anything still open. Put this in a PR description only when the user asked for a PR update.
