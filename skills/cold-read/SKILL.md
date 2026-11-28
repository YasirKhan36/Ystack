---
name: cold-read
description: Audit or revise writing for what readers infer about scope, emphasis, ownership, certainty, and omissions. Use when a valid statement sounds narrower than intended, a qualifier or contrast draws unwanted attention, comparable claims imply a difference, or the user asks what a passage makes readers assume.
---

# Cold Read

Follow [Ystack runtime rules](references/ystack-runtime.md) when you start the independent check.

Use this skill to align what a passage implies with what its author means and can support. Use `human` for natural voice and narrative structure. When both are requested, use `human` to shape the draft and run this skill on the final wording. Either skill works independently.

## Read it as the audience

1. Identify the reader, what they already know, and the question the passage is supposed to answer. Read the whole passage with only the context that reader will see.
2. Paraphrase the likely takeaway in one sentence. Ask what the reader would infer about the scope of the work, the most important result, who did it, and what limitations or exceptions matter.
3. Find the wording or placement that creates any unintended takeaway. Apply the smallest revision that fixes the inference while keeping the user's voice, length, and facts.
4. Read the revision cold. Check the strongest claim and its nearest neighbors. A revision succeeds when the likely takeaway matches the supported facts and the reader's question.
5. Run the independent check below on the finished wording.

## Independent check

You know what the author meant, so you cannot fully read the text cold. After your own pass, give the finished text to a separate agent with a fresh context, in a workspace that exposes only the reader's text. Use the **Cold reader** set in `POLICY.md`. If it's unavailable or unset, use a reviewer row on a different model from the one that wrote the text. Use the runtime rules' delegation route if it can keep the agent away from the sources. Otherwise use the [sandboxed CLI route](references/isolated-reader.md). If no route can keep the agent away from the sources, still run the check with a fresh agent. Give it only the text in its brief, tell it not to open files or search, and call the result an unisolated check in your reply. It's weaker, because the agent could still look, but it's far better than skipping the step.

Give the agent only what the real reader will see: the text itself and one or two sentences about who the reader is and what they came to find out. Do not give it the author's intent, the source facts, or your own findings, because those would bias it. Ask it to return, for each passage or bullet:

- the one-sentence takeaway a reader would form
- anything it would assume about scope, emphasis, who did the work, certainty, or what was left out
- the exact wording that led it to each assumption

Compare its answers with the intended meaning and the supported facts. Each place where they differ is a finding. Fix it with the smallest revision that works, the same way as step 3. If you changed anything that matters, send the revised text to a new agent with the same brief, and stop after that recheck. Do not argue with the reviewer's reading. If a reasonable reader formed it, the text allows it.

If the cold reader and its fallback models are all unavailable, or the check fails, say so in your reply and treat the check as incomplete.

## What to look for

- **One example reads as the whole scope.** In a broad summary, establish the actual range of work before giving a selected example. In a project bullet, name the discrete result directly. If the full range is unknown, frame the supported detail as an example rather than filling in the missing scope.
- **A true detail receives the wrong weight.** Ask why the reader would think this detail was singled out, moved to the opening, qualified, or repeated. Give the relevant result the main clause. Keep technical detail when it proves the claim or helps the reader decide what to do.
- **An unasked contrast sets up the wrong question.** Check words like “just,” “even,” “only,” and “actually,” plus denials and corrective asides. State the supported action directly. Keep a distinction when it answers a real ambiguity or prevents a material overclaim.
- **Neighboring claims imply an unsupported difference.** Compare roles, options, or findings given similar importance. Give them comparable detail when the evidence supports it. Preserve differences that matter, such as individual versus shared ownership or a measured result versus a projection.
- **Adjacency implies a relationship.** Keep results attached to the work, timeframe, and population they describe. Avoid implying that an activity caused a metric, a skill was used at a specific employer, or a team achievement was solo work unless the facts support that reading.
- **The draft depends on unseen context.** Treat a standalone form field, excerpt, message, or heading as the reader's whole view. Add only the context needed for the intended interpretation.

Specific facts, opening placement, and endings carry meaning. Adapt those techniques from `human` to the reader's task. A broad summary often needs scope first. An achievement bullet often needs the outcome first. End when the requested point is clear.

## Examples

- **Experience summary:** “As a consultant, I launched a bilingual catalogue” can read as the whole role. If the work spans both delivery and automation, write “My consulting work spans website delivery and internal automation. I relaunched a bilingual catalogue that recorded a 19.5% product-to-contact click rate.”
- **Résumé bullet:** “Enabled staff editing and tracked a 19.5% click rate” gives the routine task the lead. If the application calls for impact, write “Recorded a 19.5% product-to-contact click rate after relaunching the bilingual catalogue.” Keep “click rate” to preserve what was measured.
- **Project update:** “We tested the import and released the export” may invite questions about export testing. If both passed verification, say so. If only import was verified, retain the distinction and state what is known about release status when that matters.
- **Unasked contrast:** Replace “I did more than build the interface” with “I built the interface and integrated the backend APIs” when both contributions are supported.

## Output

For a rewrite or draft, apply the checks silently and return the finished text in the requested format. Add one line saying whether the independent check ran and what it changed. For an audit, show the phrase, the likely inference, and a minimal revision, ordered by consequence. Describe interpretations as contextual possibilities. Preserve uncertainty when the evidence does.

The approach draws on [Grice's conversational implicature](https://web.stanford.edu/class/psych205/papers/Grice-1975.pdf), [Roberts's question under discussion](https://www.asc.ohio-state.edu/roberts.21/LSA/Roberts.InfoStr.2012.pdf), and selected techniques from the existing `human` skill.
