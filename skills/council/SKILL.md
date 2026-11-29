---
name: council
description: Use when the user requests a council, a review loop, independent reviews from other models, or feedback from every configured reviewer.
---

# Council

Get work reviewed by models that did not write it, then check every finding against the code. Done when each reviewer's verdict is in for the current revision and every finding has an outcome in the ledger.

**Always:** reviewers who didn't write the work, on a different model whenever the roster has one; every reviewer gets the same frozen snapshot; every finding is answered in the ledger; an approval counts only for the revision it reviewed.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools. A council request grants permission to review. Edit, push, or update a PR only when the user also asked for that.

## 1. Choose reviewers

1. Take reviewers from the request ("council with Opus and Gemini"), else the Reviewers table in `POLICY.md`, else the project's instructions, else Claude Opus and GPT Sol at high effort.
2. Skip any row on the author's model and say so. If every row is on the author's model, run it in a fresh context and report the review as same-model.
3. Report a reviewer that cannot run as missing. Never substitute another model. State the lineup you used.
4. Pick the mode. **Panel** (default) gets one review from every reviewer. **Loop** uses one reviewer in rounds until it approves: the reviewer the user names, the Delivery review for delivery work, or else the first row on a different model from the author. Keep the same loop reviewer across rounds.

## 2. Freeze what is reviewed

1. Run `git status --short` and keep unrelated work out of scope.
2. For a named PR, read its base branch and head SHA with `pull_request_read` in T3 Code, or `gh pr view --json baseRefName,baseRefOid,headRefOid` outside T3. Fetch `refs/heads/<base>` and `refs/pull/<number>/head` from the base repository (including for fork PRs), confirm the fetched head matches the live PR head (and base OID when reported) and retry if either moved, then snapshot with `--base <merge-base-sha> --head <pr-head-sha>`.
3. For local work, take the merge base from the fetched default branch. If the user asked for fixes, fix known issues and run covering checks first.
4. Run the [snapshot helper](scripts/review-snapshot.py) from the source repository with `--base <sha>` (captures HEAD). For uncommitted work, append `-- <path> ...` naming every in-scope staged, unstaged, and untracked path; it overlays working versions without touching your index. For a staged-only review, snapshot a commit of the staged input or note that the working version was captured. Record the returned revision, source directory, diff, and scope, and verify the patch covers the requested work.
5. For a design with no code, copy the document once and record its SHA-256. For a UI change, capture before-and-after evidence once, for every reviewer.

## 3. Review

1. Start every reviewer in a fresh context with its configured model and effort, in parallel when you can, giving each the same unedited snapshot and the brief below. A fresh-context T3 delegate or native subagent qualifies.
2. Prefer a route that enforces read-only access (such as the GPT CLI sandbox). Record each reviewer's model, effort, and isolation (`enforced`, `confined`, or `instructed`), and wait as the runtime rules describe.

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

1. Check every finding against the files yourself. Do not agree just to end the review. Keep a ledger: ID, reviewer, outcome (`fixed`, `disputed`, or `declined`), and reason backed by a file and line, test, or command output.
2. In a review-only panel, once every available reviewer has answered for the current revision and you have checked their findings, report right away (even on `CHANGES`) and list any extra checks as optional follow-ups instead of widening scope.
3. When fixes are requested, apply the smallest fix for accepted findings, take a new snapshot, and start a new round per reviewer with the brief, delta, and ledger (later rounds check only changed code and open findings).
4. Accept a verdict only if its revision matches the round. Before reporting approval, rerun the snapshot with the same options plus `--expect <revision>` (re-reading live PR OIDs for a named PR, or comparing SHA-256 for a document). If anything changed, review the current input.
5. Once all reviewers have finished or been cancelled and reconciliation is complete, remove the temporary snapshot directory with `review-snapshot.py --cleanup <snapshot-root>` unless the user asked to keep it as evidence.

Rounds: **Panel** stops when every available reviewer approves the current revision (or after one reconciled pass when review-only). **Loop** runs up to three rounds by default (five for an open blocker or should in security, permissions, data loss, or concurrency, or when asked), stopping once the current diff is approved and only nits remain. Escalate any finding still disputed after two replies, or a round limit reached without approval, with each side in two or three lines.

**Reply:** each reviewer's model, effort, and isolation; the rounds; every verdict as returned; the fixes made; what was declined and why; anything still open. Put this in a PR description only when the user asked for a PR update.
