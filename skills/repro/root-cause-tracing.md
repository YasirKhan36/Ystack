# Root-cause tracing

A bug often shows up deep in the call stack, far from where the bad value started. Fix it where it starts, not where it appears.

1. Write down the symptom exactly: `Error: git init failed in ~/project/packages/core`.
2. Find the code that directly produced it: `execFileAsync('git', ['init'], { cwd: projectDir })`.
3. Walk up the callers one level at a time, and record the value each one passed: `projectDir = ''`, and an empty `cwd` falls back to `process.cwd()`.
4. Keep going until you reach the origin of the bad value: a test read `context.tempDir` before `beforeEach` had set it.
5. Fix the origin. Then add [layered validation](defense-in-depth.md) so the same value can't get that far again.

When you can't trace by reading, log right before the dangerous operation, not after it fails. Include the value, `process.cwd()`, the relevant environment, and `new Error().stack`. In tests, use `console.error`, because the logger may be suppressed. Run and filter: `npm test 2>&1 | grep 'DEBUG git init'`.

When something appears during a test run and you don't know which test causes it, bisect with `bash ./find-polluter.sh '<artifact>' '<test glob>'` from this folder. It runs the tests one at a time (using `npm test --` by default) and stops at the first one that leaves the artifact behind. For another test runner, append `-- <runner> [args...]` (for example, `bash ./find-polluter.sh '.git' 'tests/**/test_*.py' -- pytest`).
