# Choosing your reviewers

Ystack starts with Claude Opus and GPT Sol. Pick who reviews, how many people to ask, and how to reach them by editing the Reviewers table. `council` gives one fresh review to each row. [POLICY.md](../POLICY.md#reviewers)

## Where to edit

| To change | Edit |
|---|---|
| Which models review, how many, and at what effort | The rows of the Reviewers table in [POLICY.md](../POLICY.md#reviewers) |
| Which review gates a delivered PR | The **Delivery review** line in [POLICY.md](../POLICY.md#reviewers). It defaults to `council` in loop mode with GPT Sol. Write `council` for a panel of every row. |
| How a default model family is started outside T3 Code | The `Outside T3 Code` routes in [shared/runtime.md](../shared/runtime.md) |
| The brief and number of rounds | [skills/council/SKILL.md](../skills/council/SKILL.md). The findings and verdict format is in [shared/runtime.md](../shared/runtime.md#review-findings-and-verdicts). |
| Which model reads a draft cold | The **Cold reader** line in [POLICY.md](../POLICY.md#reviewers), used by [Write cold check](../skills/write/references/cold-check.md). |

Start a new agent session to load the edited policy. Installed pointers already lead to the file in your checkout.

## The columns

- **Reviewer** is the name reports use.
- **Model** describes the model the agent should look up, such as `latest Claude Opus`. Use a specific model ID when you want to pin it.
- **Effort** is the reasoning effort to request, where the route supports one.
- **Route** says how the model may be started. `default` means the routes for that family in `shared/runtime.md`: T3 Code's `delegate_task`, a native subagent, or the `claude` or `codex` CLI. Anything else is the exact command or harness provider the agent must use. The agent uses only what the row allows.

A row whose model no allowed route can reach is reported as missing in the council's reply. It is never replaced by a different model, so a typo or an expired sign-in shows up instead of quietly changing who reviewed your work.

## Example: add Gemini as a third reviewer

Use a route you already have access to. In T3 Code, choose a provider that offers Gemini in `orchestrator_capabilities`. Other harnesses can use a Gemini-capable subagent or a signed-in Gemini CLI.

If your harness offers Gemini directly, the row needs no command:

```markdown
| Reviewer | Model | Effort | Route |
|---|---|---|---|
| Claude Opus | latest Claude Opus | high | default |
| GPT Sol | latest GPT Sol | high | default |
| Gemini | latest Gemini Pro | high | the harness's Gemini provider |
```

Outside T3 Code, name the CLI command in the row if that is your reviewer route. Give it a saved review brief and use plan mode for the read-only pass.

```markdown
| Gemini | latest Gemini Pro | high | `gemini --approval-mode plan -m <model> -p "Follow the review brief on stdin." < <brief.md> > <out.md>` run in the repository |
```

Check that your version supports `plan` with `gemini --help`. When a route does not support the requested effort, report the effort it actually used. [Gemini CLI reference](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/cli-reference.md)

Now `council` starts three members and reconciles three verdicts.

## Example: swap a reviewer

To use Gemini in place of GPT Sol, replace the Sol row with the Gemini row and keep two rows. To run one reviewer only, keep one row; `council` then gives you a single independent review with the same brief and ledger.

## When a skill is copied on its own

A `council` folder copied without the rest of Ystack has no `POLICY.md` to read. It then uses the reviewers you name in the request ("council with Opus and Gemini"), or the default roster, Claude Opus and GPT Sol at high effort, and says which roster it used. To make your choice stick in a project, put a Reviewers table like the one above in that project's `AGENTS.md` or `CLAUDE.md`.
