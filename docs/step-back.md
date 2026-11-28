# Resetting direction with `step-back`

How `step-back` makes an agent stop working the latest message and check the whole effort against what you actually wanted.

Long sessions drift in a way no single turn shows. The agent answers each message well and loses the thread across them. It weights the last thing you said over the first. It defends what it built an hour ago. It reports things as fine because agreeing is what it was rewarded for, and it rarely suggests a change that would throw away its own recent work. The underlying patterns have been measured. Models [get lost in long conversations](sources.md#laban-et-al-2025) and rarely recover, [lean toward agreeing with the user's views](sources.md#sharma-et-al-2023), stay [anchored to a starting point](sources.md#lou-et-al-2024) even when asked to reflect, and sometimes [pass a check instead of doing the task](sources.md#metr-2025). Defending their own earlier work and holding back fixes that would undo it are the same pulls, applied to a long session.

Asking the same agent to "think harder" doesn't fix this, because the drift is in its context. [`step-back`](../skills/step-back/SKILL.md) works on the context instead. It's a call: it runs only when you ask for it, so it never interrupts work that's on track.

## What it does

**It rebuilds the goal from your words.** The agent rereads your messages from the start of the task, not its own summaries of them, and gives your first request the same weight as your latest one. If the session was compacted, it recovers them from the transcript, the PR or issue, or the companion board and threads, and says which it couldn't find. It writes down the goal in your terms, who the work is for, everything you've rejected or corrected and the pattern behind it, and anything it called done without checking.

**It asks the bigger question first.** Before judging any detail, it answers what the work is for and what a demanding expert would expect it to be. [Answering the abstract question first](sources.md#zheng-et-al-2023) improved model reasoning in the study it comes from, and here it keeps the audit anchored to the goal instead of the last request.

**It audits itself on the questions it would rather skip.** Where it met the wording of a request but not its purpose. Which checks passed because they were weakened or skipped. What it would not build this way if it started today, starting with its own recent changes. What it smoothed over. The single misunderstanding behind your repeated corrections. And at least one approach that isn't a variation of the current one.

**It gets a fresh read from another model.** A reviewer on a different model, in a fresh context, gets your messages verbatim, the project's goals, and a frozen, read-only snapshot of the current work. It doesn't get the agent's narrative or opinion of the work, so it can't inherit the drift. Every finding it makes reaches you, with the agent's response and evidence, including the ones the agent disputes.

**It reports before it changes anything.** The most important gap comes first, then every problem ranked by consequence, with the evidence and the cost of fixing it, including work that would be thrown away. It gives the alternatives with their trade-offs and its recommendation, and it doesn't soften a problem because it caused it. It asks you about anything that reverses your own decisions or discards work you approved, and goes ahead with the reversible fixes inside your request.

## When to reach for it

When you've corrected the same kind of mistake twice. When the work is technically passing but doesn't feel like what you asked for. Before a long-running task goes into its next phase. It costs one fresh reviewer, which is cheap next to another hour in the wrong direction.

```
step back. are we still building what I actually asked for?
```
