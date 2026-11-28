# Watching a PR with `babysit`

How `babysit` follows a pull request through review and CI until it's ready, without you refreshing the page.

A PR that's open isn't a PR that's done. Checks fail, reviewers leave comments, bots post findings, and the base branch moves underneath it. [`babysit`](../skills/babysit/SKILL.md) stays with the PR through all of that. `full-stop` and `full-send` use it for their last step, and you can call it on any PR of your own.

## What it does

**It handles what's already there first.** It reads the latest head's CI and every unresolved review thread, across all pages, including threads from before the last push. Each finding is checked against the current code. Real ones get fixed, and the rest get an answer with the code or check behind it. It tells a repository failure apart from an infrastructure flake.

**It answers in the thread, then resolves.** Every reply leads with the conclusion and cites the evidence, follows your attribution rules, and is checked for secrets before posting. A thread is resolved only after GitHub confirms the reply.

**It waits on a watcher, not on itself.** In T3 Code it uses the harness's PR watch. Everywhere else it runs `pr-wait`, a script that tracks the exact commit on the PR, every required check, every review thread, and the gating review bots. A result for an older commit never counts, a retargeted base reloads its required checks, and a check it couldn't read blocks readiness instead of passing it. Only one watcher runs per PR, because every watcher on your account shares one GitHub rate limit.

**It checks readiness live, every time.** After every watcher exit and every wake, it reads the PR directly: out of draft, every required check passing on the latest head, no unresolved threads, required approvals in, mergeable under branch protection, and current with its base. A watcher saying `ready` never replaces that check. If the branch falls behind or base commits touch the PR's files, it rebases, pushes, and checks again.

**It merges only if you said so.** Watching a PR carries no merge grant. When the PR is ready, closes, merges, or needs something only you can do, it tells you, with the verified head, the checks, and the review and merge state.

**With thanks.** The `babysit` watcher, `pr-wait`, is [Theo Browne](https://github.com/t3dotgg)'s from [TStack](https://github.com/t3dotgg/tstack)'s `babysit-pr`, kept close to the original with fixes for head tracking, retargeted bases, and review-thread pagination.
