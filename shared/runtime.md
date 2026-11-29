# Ystack runtime rules

Shared rules for skills that delegate, open or watch pull requests, or use harness-specific tools. T3 Code is the primary harness: when its tools are listed, use them. Read the active tool descriptions and use what this session actually has.

## Models

Delegates and reviewers come from the Reviewers roster in `POLICY.md`. Without a loaded `POLICY.md` (a skill copied on its own), use the reviewers the user or the project's instructions name, or else the default roster: Claude Opus and GPT Sol, both at high effort, on the default routes below. Resolve exact model IDs and effort options at runtime; do not hardcode them. A step with its own model line in `POLICY.md`, such as the Cold reader for `write`'s cold check, uses that model and effort, and its fallback when the model is unavailable.

Use the route named in each row. `default` means the routes below for that model's family. An API key, a model family outside the roster, or a new paid service needs the user's explicit direction. Report any member that cannot run as missing.

## T3 Code

- **Delegation.** Call `orchestrator_capabilities` once before the first `delegate_task`, and pick each roster model from what it returns; a row whose model it does not offer is missing. Put the model in `target.model` and discovered provider options (such as `effort`) in `target.options`. Use `delegate_task` for cross-provider work, background work, requested settings, and worktree isolation (isolation goes in the delegation arguments). Native subagents are fine for an ordinary same-provider task with inherited settings.
- **Waiting.** Keep each returned task ID and follow the result's `next` instruction. A completion notice that will wake you means end the turn. Polling, sleeping, or messaging the child thread does not replace it. Cancel delegates that are replaced or no longer needed.
- **Rounds.** Each review or recheck is a new `delegate_task` with the brief, the current revision, prior findings, and your objections.
- **Threads.** `create_threads` and `t3_thread_launch` create top-level threads. Use them only when the user asks for a new thread. A launched thread doesn't report back on its own, so its brief names your thread id and tells it to send its result with `t3_thread_send`. Your own thread id is `T3CODE_THREAD_ID`.
- **Worktrees.** Isolate a delegate's writes with the worktree arguments of `delegate_task`. For your own work, use the harness's worktree tool when it has one.
- **Pull requests.** When `pull_request_*`, `ci_logs`, and `ci_rerun` tools are listed, use them instead of `gh` to read, list, create, update, review, reply on, close, or merge PRs and inspect or rerun CI. `pull_request_create` links the PR automatically; after creating, taking over, or pushing a PR by other means, the next tool call links its full URL with `link_pull_request` or `link_pull_requests`, one URL per stack layer. Report a linking failure. Handle findings and push before `watch_pull_request`. Unwatch before a final handoff or a permission question.
- **Secrets and browser.** Ask for secrets only the user can provide with `request_secret`. Browser work starts with `preview_status`, then `preview_open` if needed.

## Outside T3 Code

If the T3 tools are not listed, check callable tools once, then follow the [routes outside T3 Code](ystack-runtime-outside.md).

## Review findings and verdicts

Every review in Ystack (`red-pen`, `council`, and a `companion` review) uses this format, so a finding means the same thing wherever it came from:

```
F1 [blocker|should|nit] path/to/file.ts:42 (spec|standards)
Claim: what is wrong, in one sentence.
Evidence: the input, caller, or command output that shows it.
Fix: the smallest change that resolves it.
```

- **blocker:** the intended case is wrong, or there's a security, data-loss, or broken-core-behavior problem.
- **should:** a real bug callers will hit, or a broken contract, within the change's scope.
- **nit:** out of scope, rare, or style.

The verdict is `APPROVE` when no blocker or should is open, and `CHANGES` otherwise, with one sentence of reasoning and anything the reviewer couldn't check. Later rounds keep each finding's ID and mark it resolved or still open, with the reason.

## Briefs and integration

Every brief is self-contained: the goal, the exact repo and revision or files, the facts the child needs, what it may change, and the reply format. A child works directly and starts no agents of its own unless the brief says so. The parent integrates: read every report, check the actual files and behavior, and treat a child's "done" as a claim to verify.

Run `git status --short` before editing. Parallel work is fine when writes do not overlap. Reviewers see a stable checkout or a recorded commit.

## Pull requests

The parent owns PR monitoring. Children return the PR URL, head SHA, and check and review state, and never start a watch. Before calling a PR ready, check the latest head's required checks, every unresolved review thread, and mergeability.

## Questions, secrets, and authorization

Ask material questions with the harness's question tool, and keep doing independent work while it is open. Existing user authorization carries across turns. `full-send`, `full-stop`, and `takeover` grant their permissions only when the user invokes that workflow for real work; installing or discussing a skill is not an invocation. Keep secrets out of prompts, transcripts, command arguments, and saved artifacts.

## Verification

Test the user's behavior through its normal entry point and state exactly what you observed. A structural check or an agent's claim proves less than a working user flow.
