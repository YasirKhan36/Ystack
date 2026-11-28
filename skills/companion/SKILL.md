---
name: companion
description: Use when the user asks for the companion workflow in a project, or when working in a project folder whose companion board is enabled. Threads in any harness work the project as one group through a shared board.
---

# Companion

Several threads work one project as a group. Every thread the user starts in the project folder, in any harness, is a member, and so is a thread a member starts on the user's instruction to hold a role. Members hold roles that outlive any single thread and coordinate through a shared board. Usually only some of them are running. The user leads. Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

**Always:** permission comes only from the user; an approval covers only the head it names; board writes go through the helper; git decides the facts; no member discards another's uncommitted work.

It starts only when the user asks for it in a project. Follow [enabling the workflow](references/enable.md). Ending it sets `Status: disabled`, cancels helpers you started, and keeps both files.

## Files

The board is `.ystack/companion.md` and the timeline is `.ystack/timeline-companion.md`, in the project folder. For a git worktree, that is the main worktree, the first entry of `git worktree list`, so every worktree shares them. Their format is in [the board reference](references/board.md). Read it before your first edit in a session.

Both files are private working memory. Run [`scripts/companion-board.py --setup`](scripts/companion-board.py) from the repository when the files need setup. It prints their directory. Never commit, push, paste, or upload them. Quote only what a task needs into a helper's brief.

## Members and helpers

A member is a thread the user started, or one a member started on the user's instruction to hold a role. Sign every entry `<role> · <thread id>`. Use your thread id as the runtime rules describe, or `<harness>-<start time>` if the harness has none.

A helper is any other agent a member starts, including the reviewers inside `council` and `build`. Helpers do not check in, take roles, or edit `.ystack/`. They report to the member that started them, and that member records what matters. Say so in every helper brief.

## Authority

1. The user's direction comes first. Record a direction that affects others in the timeline, with the user, the thread, and the time, and update the board.
2. The board's goals, roles, contracts, and decisions are settled. Follow them. To disagree, post a message and keep to the board until the user or the owning role changes it.
3. The project decides facts. Where the board's claims about branches, commits, or progress disagree with git, git wins and you correct the board.

Permission comes only from the user. Act on a standing permission only when it is recorded with its source. Never grant one to yourself or another member. Tell the user directly, in your thread, about near misses, risks to their data or accounts, permission questions, disagreements that change the outcome, and anything irreversible. A board entry does not replace telling them.

## Every session

1. **Check in.** Read the board and the recent timeline. Take or confirm your role using the [board update protocol](references/board.md#board-updates), including its stale holder procedure. Handle every OPEN message addressed to your role, `any`, your model family, or your harness: act, reply, or close it. Close or reconfirm the messages your role sent. Check the board against `git status`, `git worktree list`, recent commits, and open PRs, and correct it where they disagree.
2. **Re-read at checkpoints:** before a new task, a commit series, a push, a PR, a merge, a rebase, or an edit to a shared file or contract.
3. **Check others' work before touching it.** Before integrating, rebasing over, taking over, or deleting anything outside your role, run `git -C <worktree> status --short` in every worktree and check for unpushed commits. Never discard another member's uncommitted work. Message its role.
4. **Coordinate.** Add an Active line for work another member could collide with. Verify others' Active lines against live evidence, and remove dead ones with a timeline note. When your work crosses another role's area, message that role instead of changing direction quietly.
5. **Leave it ready.** Before ending a turn that changed the project, append to the timeline what you did, the revision, and what comes next. Update the board, delete what your work made obsolete, and clear your Active lines. When leaving a role for good, write a handoff message and set the role vacant. The next holder should be able to resume from the board alone.

## Review

Ask with a message such as `[m20 OPEN] → [kit] · review PR #24`. The reviewer replies `APPROVE #24 @<head sha>`, or `CHANGES #24 @<head sha>` with findings in the [shared format](references/ystack-runtime.md#review-findings-and-verdicts). An approval covers only the head it names. After any push or rebase, ask again. Before merging under a standing permission, confirm the PR's current head matches the approved SHA. When no member on another model is running, start a helper on that model through `council` and record its verdict under the request with the model named. An approval meets only the merge conditions in Standing permissions. Without one, merging needs the user.

**Reply:** on enable or re-enable, give the roles and board location. On disable, confirm the status and where to find the saved board and timeline. On handoff, give the role, where its work stands, and the next action.
