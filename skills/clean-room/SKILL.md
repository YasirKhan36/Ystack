---
name: clean-room
description: "Use when work needs an isolated git worktree: the user asks for an isolated checkout, or the task must not disturb changes in the current working tree."
---

# Clean Room

Give the task its own worktree, or confirm it already has one. Done when you are working in an isolated checkout whose path, branch, base, and owner are recorded and whose baseline checks have run.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

## 1. Check for existing isolation

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" && pwd -P)
git rev-parse --show-superproject-working-tree   # prints a path inside a submodule
git branch --show-current                        # empty on detached HEAD
```

If `GIT_DIR != GIT_COMMON` and you are not in a submodule, you are already in a linked worktree: use it and skip to "3. Set up". On a detached HEAD there, note that a branch is needed at finish.

## 2. Create one

1. Use the harness's own mechanism first: in T3 Code, the worktree isolation arguments of `delegate_task`; elsewhere a native tool such as `EnterWorktree`. Running `git worktree add` behind a native tool leaves state the harness cannot see or clean up.
2. Without one, place it where the user or repo says, else in an existing ignored `.worktrees/` or `worktrees/`. Confirm it is ignored first with `git check-ignore -q .worktrees`; an unignored folder commits the whole tree. If it is not ignored, add it to `.git/info/exclude` rather than editing a tracked `.gitignore`.
3. `git worktree add "$path" -b <task-branch>` with a name no other branch uses.
4. If the sandbox denies creation and isolation was optional, say so and work in place.
5. Record the absolute path, branch, base commit, and that this task created it. Cleanup removes only what this record says you own.

## 3. Set up

Run the repo's setup with its own package manager and lockfile, then its baseline checks. Record failures that exist before any change.

## 4. Clean up

When the work has landed or the user is done with it, remove only the worktrees and branches this task created. A path under `.worktrees/` doesn't prove ownership; use the record or the harness's own exit. Keep a worktree still in use for a PR. Before removing one, run `git status --short` there and ask before discarding uncommitted or untracked work. Delete a merged branch only after the merged result passes its checks.

**Reply:** the worktree path and branch, whether it was reused or created (and by what), and the baseline check result.
