---
name: write
description: Use when the user invokes /write, wants natural prose, asks what readers infer or wants a fresh cold read, or needs to write skills, prompts, or instructions for agents.
---

# Write

Write so the reader gets what the text is for, whether that reader is a person or an agent. Know who reads it and what they need before you change a word. Follow [Ystack runtime rules](references/ystack-runtime.md) when running the independent cold check.

Never add facts, numbers, experience, or claims the text and the user didn't give you. When well-known background would make the piece stronger, list it after the draft under **Could add**, one line each, and leave the draft without it. The user adds what they want. If the text carries none, say in one sentence what it actually says, give a version with `[blanks]` for the missing facts, and ask for them. When editing the user's own text, change only what's broken and keep their phrasing.

## Modes

Pick the mode from the request.

- **Draft** (default): write or edit prose with the [human guide](references/human.md). Scale the edit to the problem: change only sentences that have one, and rebuild the whole piece only when the user asks to start over. Then read the final wording yourself with the [reader inference guide](references/reader-inference.md) and fix what a reader would get wrong. Always do this check when drafting.
- **Check**: the user asks only what readers will take away from existing text, or for an audit. Use the [reader inference guide](references/reader-inference.md) on its own and leave the text untouched.
- **Agents**: skills, prompts, and agent instructions, with the [writing-for-agents guide](references/writing-for-agents.md).

The [cold check](references/cold-check.md) hands the reader-inference check to an independent agent, which reads the text without knowing what the author meant. It costs a second model run, so use it only when the user asks for a fresh reader or names the Cold reader in `POLICY.md`.

Honor "just draft it" or "skip the check". A check limited to spelling, facts, links, or formatting calls for that specific check instead. For a draft sent to the cold check, send the finished wording. For a check alone, start with the supplied wording.

**Reply:** follow the user's requested format when given. Otherwise: for a draft from scratch, deliver the finished draft and stop; for a light rewrite (fewer than half of sentences changed), reply with original/new/reason pairs without reprinting the full text (or one line if nothing needed changing); for a substantial rewrite, deliver the full text plus the list of changed sentences and reasons; for a check or audit, list findings without editing. Append **Could add** only when there is one, and mention the cold check only when one ran.
