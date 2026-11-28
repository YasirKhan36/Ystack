# Proving work with `repro`

How `repro` and `receipts` make "fixed" and "done" mean something you can rerun.

[`repro`](../skills/repro/SKILL.md) starts from a feedback loop. Most bad agent fixes come from the agent reading code, forming a theory, and editing until the symptom seems to go away. This skill makes it build a feedback loop first: one command that fails on your exact symptom, gives the same result every run, takes seconds, and doesn't need you. The skill lists ten ways to get one, from a failing test or a curl script up to a `git bisect run` harness or a fuzz loop for bugs that only happen sometimes. It then tightens the loop by pinning time, seeding random numbers, and isolating the network until the result is repeatable.

Only then does the agent theorize. It writes three to five ranked hypotheses that each could be proven wrong, tests them one variable at a time, and tags its debug logging with a unique prefix so every line can be found and removed afterwards. The fix is the smallest change to the root cause. Where there's a test seam, the reproduction becomes a test that is watched failing and then passing. After three failed fixes, it stops and raises the design with you instead of trying a fourth. The reply includes the loop command with its failing and passing output, copied exactly.

The feedback loop is also what lets the agent work on its own. A command that goes red and then green is something the agent can check without asking you whether the bug is fixed.

[`receipts`](../skills/receipts/SKILL.md) applies the same rule to every other claim. Before the agent says something is fixed, passing, or ready, it runs the command that proves it and shows you what it saw, failures and skipped tests included.

**With thanks.** The guides on condition-based waiting, layered validation, and root-cause tracing are condensed from the `systematic-debugging` skill in [Jesse Vincent](https://github.com/obra)'s [Superpowers](https://github.com/obra/superpowers), and the waiting example comes from it unchanged. The human-step loop template comes from [Matt Pocock](https://github.com/mattpocock)'s `diagnosing-bugs`, with an exit status added.
