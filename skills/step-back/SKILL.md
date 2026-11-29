---
name: step-back
description: "Use only when the user invokes step-back by name, or explicitly asks you to step back and reassess the whole direction of the work."
---

# Step Back

Stop working the latest message and check the whole effort against what the user actually wants. Done when the user has an honest, ranked account of where the work stands against their goal, including what you would undo, and at least one approach unlike the current one.

**Always:** the goal is rebuilt from the user's own words, a reviewer on another model reads the work fresh, every one of its findings reaches the user, and nothing changes before the report.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation.

Do not edit, commit, or push until you have reported. Your recent turns are the least reliable evidence here: you wrote them, they dominate your context, and you are inclined to defend them.

## 1. Rebuild the goal from the source

Reread the user's own words from the start of the task, not your summaries of them: the first request, every correction, every "no", and every repeated complaint. Give early messages the same weight as recent ones. If the conversation was compacted or resumed, recover the originals from the harness's transcript or thread-reading tool, the issue or PR text, and, in a companion project, the board, the timeline, and the other members' threads. Name any messages you could not recover and mark the goal as reconstructed. Read the project's stated goals too (README, spec, plan, `POLICY.md`, an enabled companion board).

Write down:

- the goal in one sentence, in the user's terms;
- who the work is for and what would make their life easier;
- what the user has rejected or corrected, and the pattern behind it;
- anything you stated as done that you did not verify.

## 2. Ask the step-back question

Before judging details, answer the higher-level question the task depends on: what is this work for, and what would a demanding expert in this field expect it to be? Judge the work against that answer, not against the last request.

## 3. Audit the work honestly

Check the current state, the files and the running behavior, against the goal. For each problem give the evidence. Answer each of these directly:

- **Letter or intent.** Where did you satisfy the wording of a request but not what it was for? Did any check pass because it was weakened, special-cased, or skipped?
- **What you would undo.** Starting today with what you now know, what would you not build this way? Name your own recent changes first.
- **What you smoothed over.** What did you report as fine that isn't, or leave out because it was inconvenient?
- **The repeating mistake.** If the user corrected you more than once, what single misunderstanding explains those corrections?
- **A different approach.** Name at least one approach unlike the current one, not a variation of it, and what it would cost.

## 4. Get a fresh read

Freeze the current work with council's [snapshot helper](../council/scripts/review-snapshot.py), naming any uncommitted paths. Start one reviewer in a fresh context: the first row of the Reviewers roster in `POLICY.md` on a different model from you, through the runtime rules' read-only route. If that model can't run, report it as missing. Only when every row is on your model, use a fresh-context agent on your model and report the read as same-model. Give the reviewer the user's messages verbatim, the project goals, and the snapshot, and tell it to read only the snapshot. Do not give it your narrative, your audit, or your opinion of the work. Ask it for the largest gaps between what the user wants and what exists, what it would undo, and one approach unlike the current one.

Check each of its findings against the files and record your disposition, agreed or disputed, with the evidence. Report every finding, including the ones you dispute, and say which of yours it contradicted. Once the reviewer has finished and you have checked its findings, remove the temporary snapshot with `review-snapshot.py --cleanup <snapshot-root>` unless the user asked to keep it.

## 5. Report

Lead with the single most important gap. Then list the problems most consequential first, each with its evidence and the cost of fixing it, including work that would be thrown away. Give the alternatives with their trade-offs, your recommendation, and what you would change in how you work. Do not soften a problem because you caused it.

End the turn after the report so the user can steer before anything changes. Ask, in one batch with your recommendation for each, about changes that reverse the user's own decisions or throw away work they approved, and list the reversible, in-scope fixes you are ready to make once they confirm (carry out reversible fixes only if the user already authorized fixing in the same request).

**Reply:** the goal as rebuilt, the top gap, the ranked problems with evidence, what you would undo, the alternatives, every finding from the fresh reader with your disposition and which of yours it contradicted, and your recommendation.
