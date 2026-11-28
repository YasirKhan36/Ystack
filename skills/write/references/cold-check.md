# Independent cold check

Follow [Ystack runtime rules](ystack-runtime.md) for delegation.

You know what the author meant, so you cannot fully read the text cold. Give the text under review to a separate agent with a fresh context, in a workspace that exposes only the reader's text. Use the **Cold reader** set in `POLICY.md`. If it's unavailable or unset, use a reviewer row on a different model from the one that wrote the text. Use the runtime rules' delegation route if it can keep the agent away from the sources. Otherwise use the [sandboxed CLI route](isolated-reader.md). If no route can keep the agent away from the sources, still run the check with a fresh agent. Give it only the text in its brief, tell it not to open files or search, and call the result an unisolated check in your reply. It's weaker, because the agent could still look, but it's far better than skipping the step.

Give the agent only what the real reader will see: the text itself and one or two sentences about who the reader is and what they came to find out. Do not give it the author's intent, the source facts, or your own findings, because those would bias it. Ask it to return, for each passage or bullet:

- the one-sentence takeaway a reader would form
- anything it would assume about scope, emphasis, who did the work, certainty, or what was left out
- the exact wording that led it to each assumption

Compare the reader's answers with the intended meaning and supported facts. Draft the smallest revision that fixes each consequential mismatch. For an audit, present revisions as suggestions and leave the original untouched. A fix is substantial if it changes the likely takeaway about the main claim, scope, ownership, certainty, or what the audience should do. Treat changes to emphasis or placement as substantial when they alter that takeaway. Minor wording and punctuation edits do not trigger another pass.

If the first check needed substantial fixes and you can draft them, send the revised text to a new reader with the same audience-only brief. Keep the first reader's findings and the author's intent out of the second brief. Verify that the second reader saw the corrected meaning. If substantial fixes are needed but you cannot draft a supported revision, report that the recheck is pending.

Stop after two checks. If the second reader still finds a consequential mismatch, report it and identify the wording that needs work. If you revise it again, say that the new wording has not been independently checked.

If the configured and fallback readers are unavailable or a required check fails, say which pass is incomplete.

**Reply:** which passes ran, whether they were isolated, and what the reader inferred or what still needs work.
