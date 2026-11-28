---
name: babysit
description: Use when the user asks to monitor, watch, or babysit a pull request through review and CI.
---

# Babysit

Follow a PR through review and CI until its live state is ready, it closes or merges, or progress needs the user. Merge only if the user requested it.

**Always:** readiness is checked live on the latest head after every wake, every reply is posted before its thread is resolved, and nothing merges unless the user asked.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

## Review

Check the latest head's CI and paginate through all unresolved review threads, including threads from before the latest push. Check each finding against the current code. Fix real findings and CI failures. Distinguish repository failures from infrastructure flakes.

Before resolving a thread, reply in it to explain the fix or the dismissal. Lead with the conclusion and cite the code or check behind it. Add any attribution the user's rules in `POLICY.md` ask for, and none otherwise. Check every comment for secrets and private details before posting, and resolve a thread only after GitHub confirms the reply. Read `.macroscope/check-run-agents/*.md` when cited by a Macroscope finding. CodeRabbit is advisory. Evaluate its findings without waiting for its review.

Keep fixes in scope. Prefer deleting or narrowing code. Explain declined findings and list follow-ups.

## Watch

Run the live readiness check below before starting a watcher. With no required checks configured, include the reported CI checks. If there are no relevant checks and no gating bot, report the live state when the PR is ready. For a pending review or draft status, follow the live recheck instructions below.

Wait with one watcher per PR, never your own polling or `sleep` loop. [Watching](references/watching.md) covers the watcher for each harness, including exit codes and rate limits. Read it before you start a watcher.

## Live readiness

After every watcher exit regardless of exit code, and on every T3 wake or resume, read the live PR. If GitHub reports merged or closed, report that outcome. For an open PR, verify:

- The PR is out of draft and every required check passes on the latest head SHA. If the base requires no checks, verify the reported CI checks the watcher uses.
- No unresolved review threads remain across all pages. Required reviews and approvals are complete, and no human review still requests changes. Configured gating bots have reviewed the latest head and their findings are fixed or dismissed with a written reason. An advisory bot request for human review can be dismissed with evidence. Repository-required human approvals still apply.
- GitHub reports the PR mergeable under branch protection. The branch is current with its base, with no conflicts or unchecked base commits touching PR files.

Confirm the head and base are still current when the checks are complete. A watcher result of `green` or `ready` cannot substitute for this check. Rebase, push and recheck if the branch is `BEHIND` or `DIRTY`, or if base commits since the last green run touch this PR's files.

If evidence is missing or pending, keep watching unless progress needs the user. Use `--until any-change` for pending changes that produce events when `pr-wait` would otherwise repeat the same result. For draft status, thread resolutions, and approvals that can change without an event, recheck the live PR on the next wake or resume. Outside T3, use one delayed live recheck if there is no event to wait for. If progress depends on someone marking the PR ready or taking another action, surface that blocker. If an overlapping PR makes this one obsolete, report it and ask before closing unless already authorized.

Before an authorized merge, fetch and repeat the gate.

**Reply:** PR link, verified head SHA, required checks, review and mergeability state, and the outcome or blocker.
