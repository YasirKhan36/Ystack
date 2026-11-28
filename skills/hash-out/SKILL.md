---
name: hash-out
description: "Use when the user asks to brainstorm, be grilled, or think through an idea or decision with them."
---

# Hash Out

Reach a shared understanding of what to build and why, then hand off. Done when no decision the user owns is left open and the user confirms the playback.

**Always:** the user makes the decisions that are theirs, every question comes with a recommendation, and the work is settled only when the user confirms the playback.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

A clear request does not need this skill: state any reversible assumptions and do the work. Settle minor implementation details yourself.

## Discovery

1. Look up facts yourself (code, docs, tools) before asking. Ask the user only for decisions and for facts you cannot reach.
2. Ask the question whose answer most changes the outcome. Give your recommended answer with it.
3. When a real choice exists, compare two or three approaches grounded in this project and recommend one.
4. Play back the settled intent: outcome, audience, success criteria, chosen approach, and the assumptions you supplied.
5. If a durable design is useful or requested, write it in the project's existing doc convention. For a substantial one, run the [builder check](builder-check-prompt.md) and bring back only questions the user owns. Use `game-plan` when the next step needs an executable plan.

## Grilling

"Grill me", "grill with docs", "stress-test this", or an explicit interview request switches to rounds. Map the decisions as a **design tree**. The **frontier** is every decision whose prerequisites are settled. Ask the whole frontier in one round, then wait for answers before the next. A question that depends on another question still open in this round belongs to a later round. Format each question:

```
❓ **Q1** - **<question title>**: <question body, with the choices if there are any>

➡️ <your recommended answer>
```

Word each question so a bare "yes" accepts the recommendation. Dispatch a subagent for facts a question needs and ask the rest of the frontier meanwhile; only questions downstream of that lookup wait. The session ends when the frontier is empty. The result stays in the conversation unless the user asks for it to be written down.

## Showing instead of telling

When the user would understand a question better by seeing it (layouts, visual styles, diagrams), show it. Use the harness's own preview or artifact tools, or the [browser companion](visual-companion.md).

If you start the browser companion, stop that visual session when the visual questions are settled, when the user asks to stop, or before handing off the design. Preserve screens the user asked to keep. If the harness exits abruptly, the server's owner watchdog or idle timeout handles cleanup.

**Reply:** the settled decisions, the recommended approach and the alternatives dropped, the assumptions you made, and the next step.
