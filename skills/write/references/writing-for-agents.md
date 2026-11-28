# Writing and changing skills

This is the standard every skill in `skills/` is held to. Point your agent at this file when you ask it to write or edit a skill.

## What makes a skill work

These come from comparing Ystack with the collections people rate most highly: [pstack](https://github.com/cursor/plugins/tree/main/pstack), [Anthropic's skills](https://github.com/anthropics/skills) and its [authoring guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Superpowers](https://github.com/obra/superpowers), and [Matt Pocock's skills](https://github.com/mattpocock/skills).

1. **One job.** The first sentence says what the skill produces. If a skill does two jobs, it is two skills, or one of them belongs in another skill.
2. **Every line changes what the agent does.** Cut anything a capable model does anyway: "read the relevant files", "be careful", "use the available tools". If deleting a line changes nothing, delete it.
3. **Concrete beats abstract.** A command, an exact output format, a ranked list, or a bad/good pair teaches more than a paragraph of principle. Short, memorable key words help ("a *tight*, *red* feedback loop").
4. **Say what done looks like.** End a workflow with a `**Reply:**` line that names what the final message contains and what evidence it shows.
5. **Say shared rules once.** Authorization, model choice, harness mechanics, and secrets belong in `POLICY.md` and `shared/runtime.md`. A skill states a permission or gate only when granting or checking it is the skill's job.
6. **Point at neighbors where they overlap.** One line, "Use `x` for y", where two skills could claim the same request.
7. **Keep the body short.** Most `SKILL.md` files are 15 to 60 lines. Put long templates and one-branch detail in `references/` and link them at the step that needs them, one level deep.
8. **Decide whether it's a call or a reflex.** A call is a tool the user picks up: a whole job they choose to run, often with a permission attached. Its description says "Use when the user asks for…", it is listed with the calls in `POLICY.md`, and it states its guarantees in an `**Always:**` line under its first paragraph. Everything else in a call is a default the user's request can change, so keep the guarantees to what makes the call worth using. A reflex is a habit of good work the agent applies on its own, and its description names the situations it fits. If a skill would be wrong to start unasked, it's a call.
9. **Write the description for selection.** "Use when ..." plus the situations and words that should trigger it. Don't summarize the workflow there: agents follow a summary instead of reading the skill.

## Checklist for a change

- [ ] `name` in the frontmatter matches the folder name.
- [ ] The description starts with "Use when" (personal skills may differ) and stays under about 250 characters.
- [ ] `agents/openai.yaml` has a complete `short_description` under 80 characters (Codex shows it in its skill list).
- [ ] The skill links `references/ystack-runtime.md` only if it delegates, handles PRs, or uses harness tools, and that file is a symlink to `../../../shared/runtime.md`.
- [ ] If you changed a description: `python3 tools/eval_routing.py claude --single` still passes, and new trigger phrases have a case in `tools/routing-cases.json`.
- [ ] `python3 tools/validate.py`, `python3 tools/test_install.py`, and `python3 tools/test_workflow_scripts.py` pass.

## Adding or removing a skill

To add one, create `skills/<name>/SKILL.md` and `agents/openai.yaml`, add it to the loop table and to the Calls or Reflexes table in the README, list it in `POLICY.md` if it's a call, give a call its own doc in `docs/`, and add it to `lean` in [profiles.json](../../../profiles.json) if it belongs in the smaller install. Note where it came from in [curation](../../../docs/curation.md) if it adapts someone else's work. Run the checklist and apply your chosen profile to link it.

To remove one, delete its folder, remove it from the README and `profiles.json`, and record why in [curation](../../../docs/curation.md). Apply your chosen profile to remove its links.

## Testing a skill's behavior

A routing test proves a skill is chosen; it does not prove the skill works. For a workflow you changed, run a fresh agent on a small repository with a planted problem, once with the old version (`git worktree add <dir> main`) and once with the new one, and compare what each produced. Check the result yourself: tests pass, the bug is named, nothing outside the task changed.
