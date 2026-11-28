---
name: write
description: Use when the user invokes /write, wants natural prose, asks what readers infer or wants a fresh cold read, or needs to write skills, prompts, or instructions for agents.
---

# Write

Follow [Ystack runtime rules](references/ystack-runtime.md) when running the independent cold check.

Use the `write` skill from a plain-language request or invoke it by name. Use `/write` in Claude Code or `$write` in Codex, followed by the request. Read the guidance that matches the job:

- [Human](references/human.md) for drafting or editing prose in the user's voice.
- [Reader inference](references/reader-inference.md) for checking what an audience will assume about scope, emphasis, ownership, certainty, and omissions.
- [Writing for agents](references/writing-for-agents.md) for skills, prompts, and agent instructions.
- [Independent cold check](references/cold-check.md) when the request asks for a separate check of the wording.

Combine the guides when the job calls for it. For prose that needs both voice and an inference check, shape the draft first, then read the final wording as the audience. Preserve the user's voice, facts, and intended scope.

Run the independent checker when the user asks for a fresh reader, asks for Luna, or adds a review pass in ordinary words. For example, “rewrite this and check it” or “draft this and check what a reader would take away” asks for the checker. A check limited to spelling, facts, links, or formatting calls for that specific check. Routine drafting, editing, and inference audits use your own pass unless the user asks for a separate check. Honor requests such as “just draft it” or “skip the independent check.”

For a draft or rewrite, send the finished wording to the checker. If the user asks only for a check, start with the supplied wording.

**Reply:** the draft, edit, or audit in the requested format, with the independent check's status when it applies.
