# Picking up work with `takeover`

How `takeover` finishes a PR, branch, or agent thread someone else started, and keeps their credit.

Inherited work is where agents cut the most corners. They trust the last agent's summary, defend code because it already exists, or quietly drop the original author. [`takeover`](../skills/takeover/SKILL.md) treats the handoff as context, not proof:

1. **It reads what's there.** The source PR, branch, or thread, including review findings and your corrections, matched against the current head and any uncommitted work.
2. **It keeps the history.** For a replacement PR, it brings the original commits onto a new branch and adds its fixes as separate commits. Git authorship and co-author trailers stay intact, the new PR credits the contributors and links the original, and a squash carries human credit into the squash commit.
3. **It checks the goal still fits.** It fetches the intended base and checks whether the base already solves the problem or has moved underneath it. It rebases so both the work's intent and the base's newer behavior survive, and compares the result with `git range-diff`. If the work is superseded, it says so instead of forcing it through.
4. **It proves it again.** It reproduces the original failure and runs realistic workflows with `receipts`, independently of whatever the last agent claimed.
5. **It finishes the way you asked.** A PR goes through the same delivery steps as [`full-stop`](full-stop.md) and gets watched with `babysit`. The original PR is merged or closed only if you authorized it.

It pairs well with `full-stop`. Run `full-stop` in one thread, then have a fresh [`companion`](companion.md) thread take over the PR. The new thread starts from the goal on the board and the PR as it stands, with none of the first thread's reasoning, so it checks the work against what you asked for rather than what the author thought was good enough.
