# Writing for agents

Use this for anything an agent will read and act on: a skill, a prompt, a delegation brief, an `AGENTS.md` or `CLAUDE.md`, a system prompt, or tool instructions. The reader is a capable model with no memory of your conversation.

## What makes instructions work

1. **One job.** The first sentence says what the agent should produce. If the instructions do two jobs, split them or move one elsewhere.
2. **Every line changes what the agent does.** Cut what a capable model does anyway: "read the relevant files", "be careful", "use the available tools". If deleting a line changes nothing, delete it.
3. **Concrete beats abstract.** A command, an exact output format, a ranked list, or a bad and good pair teaches more than a paragraph of principle.
4. **Say what done looks like.** End with what the final reply contains and what evidence it shows.
5. **Leave judgment where the model is good at it.** Spell out the steps that must not be skipped and the checks that must pass. Leave choices the model makes well open, and turn a step it keeps getting wrong into a script.
6. **Say shared rules once.** Put rules that apply everywhere in the file the agent already loads for every task, such as `AGENTS.md`, and keep them out of each task's instructions.
7. **Self-contained.** Include the facts the agent needs: paths, revisions, names, constraints, and what it may change. Never rely on context it can't see.
8. **Keep it short, and load detail late.** Put long templates and one-case detail in a separate file and link it at the step that needs it.
9. **Write the trigger for selection.** When instructions are chosen by a description, as skills are, say when to use them and the words that should trigger them. Don't summarize the workflow there, because agents follow a summary instead of reading the body.

## Testing instructions

Choosing the instructions is not the same as following them. Run a fresh agent on a small, realistic task, once with the old version and once with the new one, and compare what each produced. Check the result yourself: the right thing happened, the right evidence came back, and nothing outside the task changed.
