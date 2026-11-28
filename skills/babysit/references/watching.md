# Watching a PR

Never write your own watcher, polling loop, or `sleep` loop. Use one watcher per PR, and never run two on the same PR: every watcher on a GitHub account shares one rate limit.

**T3 Code:** handle the current checks and comments first and push your fixes. Then call `watch_pull_request` and end your turn. T3 wakes you when a check fails, required checks pass, someone comments or reviews, or the branch conflicts. A wake is news, not a merge decision: run the live readiness check below. Only the thread that owns the PR watches it; a delegated child never calls `watch_pull_request`. Call `unwatch_pull_request` before you stop for any reason other than a merge or close. If T3 stops with "could not read it", run `gh api rate_limit --jq .resources.graphql`. If `remaining` is near 0, wait for `reset` with one background command, then watch again; otherwise diagnose the read failure directly. Never re-watch in a tight loop.

**Everywhere else:** run `pr-wait` from the skill's absolute path (`scripts/pr-wait` beside its `SKILL.md`):

```bash
python3 <absolute-skill-directory>/scripts/pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]
```

- `ready` (default): required checks green, Greptile or Macroscope reviewed the head, and no unresolved threads.
- `green`: required checks, or reported CI checks when the base requires none. Use this when the repo has no Greptile or Macroscope, or `ready` never exits.
- `any-change`: exit on the first event.

It exits 0 when the condition is met or the PR merges, 1 when it needs you (a required check failed, conflicts, unresolved threads, PR closed), and 2 on bad input or when another watcher already holds the PR. In Claude Code, run it with the Monitor tool at its maximum `timeout_ms` (1800000, 30 minutes) and start it again each time it expires; elsewhere run one long command. Restart it after a push, after handling an exit 1, or on resume. If another watcher already holds the PR, use its events, and stop that process only if its events cannot reach you. When an event needs no action, keep waiting without a status message. If GraphQL is unavailable, REST still gives the PR and check runs at `repos/<owner>/<repo>/pulls/<n>` and `repos/<owner>/<repo>/commits/<sha>/check-runs`, but readiness still needs review evidence.
