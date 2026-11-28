# Writing with `write`

How `write` drafts in your voice, checks what readers will take away, and writes instructions agents can follow.

Most of what an agent produces for you ends up read by someone: a PR description, a status update, a release note, a README. [`write`](../skills/write/SKILL.md) handles all of it as one skill with three jobs, and it picks the guide that matches the request.

## Your voice

Most humanizers scrub the surface: em dashes, "delve," lists of three. That barely matters. In the [StoryScope study](sources.md#storyscope), a classifier that ignored word choice entirely and looked only at how stories were built still told human writing from AI writing at 93.2% macro-F1, and scrubbing the obvious stylistic tells barely moved it. The tell is the shape of the writing.

So the [voice guide](../skills/write/references/human.md) fixes the shape first. It works from nine measured gaps between human and AI writing: stating the moral, describing feelings through the body instead of naming them, vague settings, keeping the reader at a distance, tidy endings, no side threads, strict chronology, flat tension, and always reaching for the expected version. Each principle comes with how it translates from fiction to posts, emails, scripts, and essays. It keeps your facts and meaning and changes the structure, not the substance. Ask it to audit instead and it lists each structural problem with the line it appears in.

## What readers will take away

A sentence can be true and still mislead. "We tested the import and shipped the export" invites a teammate to wonder whether the export went out untested. The [reader inference guide](../skills/write/references/reader-inference.md) reads the text as its audience would, with only what that audience sees, and checks what they'd assume about scope, emphasis, who did the work, certainty, and what was left out. It builds on [Grice](sources.md#grice-1975) and [Roberts](sources.md#roberts-2012): readers infer meaning beyond what's said, and what counts as relevant depends on the question they came with. Each fix is the smallest change that makes the likely takeaway match what's true.

You can't read your own text cold, and neither can the agent that wrote it. When you ask for a fresh reader, the [cold check](../skills/write/references/cold-check.md) hands the finished wording to a separate model, the **Cold reader** in `POLICY.md`, in a workspace that contains only that text. Its brief has the text and one or two sentences about the audience, and nothing about what you meant, so it can't read your intent into the words. It returns, for each passage, the takeaway a reader would form, what it would assume, and the exact wording behind each assumption. If the first read calls for a substantial fix, a second fresh reader checks the revision, again without the first reader's notes. When no route can keep the reader away from your files, it says the check was unisolated instead of passing it off as a clean read.

## Instructions for agents

The third job is writing skills, prompts, and agent instructions. The [writing-for-agents guide](../skills/write/references/writing-for-agents.md) is also the standard every Ystack skill is held to: one job per skill, every line changing what the agent does, concrete steps over principles, a `**Reply:**` line that says what done looks like, shared rules stated once, and a description written for selection rather than as a summary. It ends with the checklist a change has to pass and how to test that a skill behaves, not just that it gets picked. Point your agent at it when you ask for a new skill or a fix to one.
