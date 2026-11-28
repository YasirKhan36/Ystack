# Writing with `write`

How `write` drafts in your voice, checks what readers will take away, and writes instructions agents can follow.

Most of what an agent produces for you ends up read by someone: a PR description, a status update, a release note, a README. [`write`](../skills/write/SKILL.md) handles all of it as one skill with three modes, and it picks the mode from your request: draft, check, or agents.

Every mode starts from who reads the text and what they need. It never adds facts, numbers, or experience you didn't give it. When background would make the piece stronger, it lists it under the draft as **Could add**, so adding it is one reply and you never have to strip anything out. If the text carries no facts at all, it says in one sentence what the text actually says, gives you a version with blanks for the missing facts, and asks for them, instead of polishing empty sentences. When it edits your own words, it changes only what's broken and never adds experience or numbers you didn't give it.

## Draft: your voice

Most humanizers scrub the surface: em dashes, "delve," lists of three. That barely matters. In the [StoryScope study](sources.md#storyscope), a classifier that ignored word choice entirely and looked only at how stories were built still told human writing from AI writing at 93.2% macro-F1, and scrubbing the obvious stylistic tells barely moved it. The tell is the shape of the writing.

So the [voice guide](../skills/write/references/human.md) fixes the shape first. It works from nine measured gaps between human and AI writing: stating the moral, describing feelings through the body instead of naming them, vague settings, keeping the reader at a distance, tidy endings, no side threads, strict chronology, flat tension, and always reaching for the expected version. Each principle comes with how it translates from fiction to posts, emails, scripts, and essays. It keeps your facts and meaning and changes the structure, not the substance. Ask it to audit instead and it lists each structural problem with the line it appears in.

## Check: what readers will take away

A sentence can be true and still mislead. "We tested the import and shipped the export" invites a teammate to wonder whether the export went out untested. The [reader inference guide](../skills/write/references/reader-inference.md) reads the text as its audience would, with only what that audience sees, and checks what they'd assume about scope, emphasis, who did the work, certainty, and what was left out. It builds on [Grice](sources.md#grice-1975) and [Roberts](sources.md#roberts-2012): readers infer meaning beyond what's said, and what counts as relevant depends on the question they came with. Each fix is the smallest change that makes the likely takeaway match what's true.

Drafting always ends with this check, done by the agent itself. Check mode runs it on its own, for text you already have. You can't read your own text cold, though, and neither can the agent that wrote it. So when you ask for a fresh reader, the [cold check](../skills/write/references/cold-check.md) hands the finished wording to a separate model, the **Cold reader** in `POLICY.md`, in a workspace that contains only that text. Its brief has the text and one or two sentences about the audience, and nothing about what you meant, so it can't read your intent into the words. It returns, for each passage, the takeaway a reader would form, what it would assume, and the exact wording behind each assumption. If the first read calls for a substantial fix, a second fresh reader checks the revision, again without the first reader's notes. When no route can keep the reader away from your files, it says the check was unisolated instead of passing it off as a clean read.

## Agents: instructions for agents

Agents mode writes anything an agent will act on: skills, prompts, delegation briefs, `AGENTS.md` files, and system prompts. The [writing-for-agents guide](../skills/write/references/writing-for-agents.md) keeps them short and concrete, says what done looks like, leaves judgment where the model is good at it, and makes every brief self-contained. Ystack's own skills follow it, plus the extra rules in [CONTRIBUTING](../CONTRIBUTING.md#the-skill-standard).

## How it was tested

Every change to `write` was tested before it stayed. Each test gave a model the skill and a passage in a read-only sandbox with nothing else in it, used a short prompt like "rewrite it", and compared the unedited outputs. Most tests ran on GPT 6.2 Sol, the final rounds also ran on Claude Opus and Claude Haiku, and anything that mattered ran at least twice, because one run can't tell a real difference from chance.

**Inventing facts was the first problem.** On a paragraph of pure corporate filler, the older `write` produced confident advice the paragraph never contained, and different advice each time. The fix is a rule in the skill itself: never add facts, numbers, experience, or claims the user didn't give. With nothing to work with, it says what the text actually says, gives a version with blanks, and asks.

**The original `human` guide wrote the best prose, partly by adding facts.** On an AI-written essay about the Panama Canal, the old standalone `human` skill opened with "a ship has to go uphill" in most runs, and it added details the essay never mentioned, like "days at sea" and "decades", in every run. Three things came out of testing that:

- The percentages in the guide made no difference to behavior, so they were replaced with plain-language reasons.
- The guide's own before-and-after example invented its "After" details (a client count, an invoice total, a Christmas aside), and the principles push the same way. With no example at all, the skill still added facts. So the example was replaced with one where every fact in the "After" comes from the "Before", and the principles now say that when rewriting, you don't add facts, names, or events, though you can show what the text says more concretely. A stripped-down example was tried too and made every output flat, so the replacement keeps its voice.
- Background that would make a piece stronger goes under **Could add**, after the draft, not into it. Adding is one reply, and removing is the annoying direction.

**Rewrites now change only what's broken.** On a status update with two planted slop sentences among four good ones, the skill kept all four good sentences word for word and cut only the two bad ones, in every run. Casual text stays casual, every claim and contrast in the original survives, and a light edit comes back as before-and-after pairs, not a reprinted text. "Start over" is how you ask for a full rebuild.

**The final round covered ten cases on every model:** clean text, a casual team message, facts buried in filler, résumé bullets, a doc with code, a passage with an instruction aimed at the AI planted in it, empty filler, check only, an agent prompt, and adding a fact on request.

| Model | Result |
|---|---|
| Claude Opus | Left clean text and the casual message alone in most runs, and raised real reader questions instead of making cosmetic edits. Drafts from scratch added nothing the request didn't give. |
| Claude Haiku | The most literal: left clean and casual text unchanged in every run that loaded the skill. |
| GPT 6.2 Sol | Kept every fact and handled filler, code, injection, and drafts well, but still retouched sentences that were already fine, and tidied the casual message. More rules didn't change that, so they were removed rather than stacked. |

Across every model and every case, `write` never invented a fact, never followed the planted instruction, and never changed code.
