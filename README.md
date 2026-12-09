![Ystack, the setup I've settled into: a set of skills for coding agents. Decide, build, prove, review, ship, carry on.](.github/banner.png)

Anyone who spends real time with agentic coding tools runs into problems. Most of us hit the same ones sooner or later, whatever model or harness we use.

I spent months working through mine. I tried different frameworks and skill collections, used them on real projects, and kept what held up. Ystack is the stack I ended up with, and it's what I use every day. It stands on other people's work, and most of the best ideas in it are theirs. [Credit](#credit) says whose.

I'm not publishing it to solve every issue you run into. Everyone's work is a little different. This is my solution to the problems I ran into, and I hope some of it is useful to you.

It's 17 skills built around one loop: decide what to build, build it, prove it works, get it reviewed by someone who didn't write it, ship it, and keep going across sessions. Each skill does one job in that loop as concrete steps, and ends with something you can check yourself. That last part matters more than it sounds. Studies of self-correction found that models struggle to catch mistakes by rereading their work and can improve when they get reliable feedback from a test or command ([Sources](docs/sources.md#kamoi-et-al-2024)).

They come in two kinds. Nine are **calls**: tools you pick up, the way you'd reach for a debugger or a deploy script. You decide when, and naming one hands the agent a whole job. The other eight are **reflexes**: skills in the ordinary sense, the habits a good engineer has without being asked, like reproducing a bug before fixing it. The agent is meant to use them on its own whenever the work calls for them. "Meant to" is doing some work in that sentence. A skill is an instruction, not a guarantee, and a model deep into a long session will sometimes skip one. When it matters, name the skill.

I run it in T3 Code with Claude Opus and GPT Sol reviewing each other, because those are the subscriptions I have. The models, the number of reviewers, and the harness are all settings, so yours can be different.

## Quick start

You need Git and Python 3.11 or later.

```sh
git clone https://github.com/YasirKhan36/Ystack.git
cd Ystack
python3 tools/install.py --profile full           # preview the changes
python3 tools/install.py --profile full --apply   # link the skills
```

The full profile is all 17 skills. `--profile lean` installs 11 and leaves out `game-plan`, `build`, `clean-room`, `pixel-peep`, `takeover`, and `handoff`. The installer finds your harnesses from their config folders, skips personal skills with the same names, and prints a record you can pass to `--rollback` to undo it. [Installer options](docs/install.md)

### Or let your agent set it up

If you'd rather not edit anything by hand, paste this into a coding agent (Claude Code, Codex, T3 Code, or any harness Ystack supports). It looks at your setup, asks you a few questions, and does the rest. Fork the repo first if you want your settings kept in Git:

```
Set up Ystack (https://github.com/YasirKhan36/Ystack) for me. Ask before anything you can't undo.

1. Clone my fork of Ystack, or the main repo if I don't have one, somewhere permanent like ~/Projects/Ystack. Read README.md, POLICY.md, and docs/reviewers.md first.
2. Find out what I have: which coding harnesses are installed, which models I can reach in each one, and whether I use GitHub. Tell me what you found.
3. Ask me, in one message:
   - lean or full profile
   - which models should review my work, and at what effort
   - my rules for attribution, branch names, and commits
   - whether I already use the Superpowers or Matt Pocock plugins
4. Edit POLICY.md to match my answers: the Your rules section, the Reviewers table, the Delivery review line, and the Cold reader line. Only use models I can actually reach.
5. Run python3 tools/install.py --profile <my choice> and show me the preview. Add --disable-overlapping-plugins if I use those plugins. Once I've seen the preview, run it again with --apply and give me the rollback record path it prints.
6. Run python3 tools/validate.py --installed --profile <my choice> and fix any errors. Personal skills it kept in place are listed separately; leave them unless I say otherwise.
7. If this is my fork, commit the POLICY.md change and push it to my fork.
8. Finish with a short summary: what's installed, who reviews, my rules, and three prompts I should try first in a new session.
```

Skills load at the start of a session, so open a new one when it's done.

**Just want to try one?** Ask your agent to copy `receipts` from the checkout ([how](docs/install.md#copy-one-skill)), then in a new session say "use receipts to check whether the test suite passes." You get the command it ran and exactly what it saw.

**Jump to:** [the loop](#the-loop) · [calls](#calls) · [reflexes](#reflexes) · [your rules](#your-rules) · [how it works](#how-it-works) · [council and companion](#council-and-companion) · [writing](#writing) · [what isn't here](#what-isnt-here) · [make it yours](#make-it-yours) · [questions](#questions) · [credit](#credit)

## The loop

| Stage | Skills | What you get |
|---|---|---|
| Decide | `hash-out`, `game-plan` | Decisions settled before code, and a plan where every task ends in a check. [How](docs/hash-out.md) |
| Build | `build`, `clean-room` | Work done in an isolated checkout, alone or fanned out to helpers, with tests first when you want them. [How](docs/planning.md) |
| Prove | `repro`, `receipts`, `pixel-peep` | No "fixed" or "done" without a command you can rerun, and no UI called done until it's been seen working in the app. [How](docs/repro.md) |
| Review | `red-pen`, `council` | Findings checked against the code, from reviewers who didn't write it. [How](docs/council.md) |
| Ship | `full-stop`, `full-send`, `babysit`, `takeover` | A PR that's proven, reviewed, and green, merged only if you said so. [How](docs/full-stop.md) |
| Carry on | `handoff`, `companion` | State written down where the next thread can read it. [How](docs/companion.md) |

Two skills sit outside the loop. [`write`](#writing) handles any prose, at any stage, and [`step-back`](docs/step-back.md) checks whether the loop is still pointed at what you asked for.

Everything else is either yours to decide, in [your rules](#your-rules), or something a capable agent already does well from a plain request. See [what isn't here](#what-isnt-here).

## Calls

Calls are tools, and how you use one is up to you. `companion` can be two threads you approve step by step or a dozen running on their own. `council` can be a one-off sanity check or the gate every merge goes through. `takeover` can rescue an abandoned PR or give your own a clean-eyes pass.

A call's steps are defaults your request can change. What stays fixed is a short list of guarantees, the part that makes the call worth using: `full-send`, for one, never merges without proof and an approved review. Those hold unless you say otherwise, and the reply tells you when you did. Some calls also carry a permission, like "full send" carrying the merge. The agent never starts a call on its own. When one would help, it suggests it.

Each call owns one whole job and leaves the rest to the others, so they combine. A `companion` thread runs `full-stop` and gets its review from `council`. A fresh thread uses `takeover` on that PR to check it with clean eyes. A `step-back` before a `full-send` makes sure what lands is what you wanted.

| Call | What you get | Lean |
|---|---|---|
| [`council`](skills/council/SKILL.md) | Reviews from models that didn't write the work: a panel with one review from every model on your roster, or a loop of rounds with one reviewer until it approves the final diff. [How](docs/council.md) | ✓ |
| [`companion`](skills/companion/SKILL.md) | One project worked by many threads across models, sharing a board of goals, roles, contracts, and messages that stays on your machine and out of Git, plus a history that is only ever added to. [How](docs/companion.md) | ✓ |
| [`full-stop`](skills/full-stop/SKILL.md) | A verified, reviewed PR with green checks that's ready for you to merge. [How](docs/full-stop.md) | ✓ |
| [`full-send`](skills/full-send/SKILL.md) | The same, carried through the merge. [How](docs/full-send.md) | ✓ |
| [`takeover`](skills/takeover/SKILL.md) | Someone else's PR, branch, or thread, rebased, finished, and with their credit kept. [How](docs/takeover.md) | |
| [`babysit`](skills/babysit/SKILL.md) | Watches a PR through review and CI, fixes real findings, and answers every thread. [How](docs/babysit.md) | ✓ |
| [`handoff`](skills/handoff/SKILL.md) | Writes a self-contained brief so another session can carry on, when `companion` isn't on. [How](docs/handoff.md) | |
| [`hash-out`](skills/hash-out/SKILL.md) | An interview that settles the decisions before anything gets built. [How](docs/hash-out.md) | ✓ |
| [`step-back`](skills/step-back/SKILL.md) | A stop-and-reassess of the whole effort against what you actually asked for: what's off, what the agent would undo, and an approach unlike the current one, checked by a fresh model. [How](docs/step-back.md) | ✓ |

`full-stop` and `full-send` need a GitHub remote and a reviewer they can reach. If you only have one model, see [Questions](#questions).

## Reflexes

Ask for the outcome and the agent applies its reflexes. They're the reminders you'd otherwise type into every session: reproduce it first, don't touch what I have open, show me it actually works. You can name any of them, but you rarely have to remember one.

The harness shows the agent each skill's one-line description, and the agent loads the one your request matches. In the [routing check](docs/install.md#checks), Claude Sonnet picked the expected skill for 76 to 78 of 80 everyday requests.

| Reflex | What it does | Lean |
|---|---|---|
| [`game-plan`](skills/game-plan/SKILL.md) | Breaks the work into repo-specific tasks, each with the check that proves it, and can publish them as issues | |
| [`build`](skills/build/SKILL.md) | Carries out a plan inline, through helpers, or in parallel when their writes don't overlap, test-first when you ask | |
| [`clean-room`](skills/clean-room/SKILL.md) | Moves work into an isolated checkout, and cleans up only what it created | |
| [`repro`](skills/repro/SKILL.md) | Reproduces the bug with a failing check first, then fixes it when you ask | ✓ |
| [`receipts`](skills/receipts/SKILL.md) | Shows the evidence before any claim that something is fixed, passing, or ready | ✓ |
| [`pixel-peep`](skills/pixel-peep/SKILL.md) | Builds web UI to defaults drawn from five design collections, then checks it in the running app: narrow widths, worst-case data, keyboard, interrupted motion, layout shift | |
| [`red-pen`](skills/red-pen/SKILL.md) | Reviews code and ranks findings by severity, each with a concrete failure case | ✓ |
| [`write`](skills/write/SKILL.md) | Drafts in your voice, checks what readers will infer, and writes instructions for agents | ✓ |

## Your rules

Preferences don't belong in skills. Whether commits mention a model, how branches are named, and which models review are your call, so they live in [`POLICY.md`](POLICY.md), and every skill reads them from there.

| Setting | Default |
|---|---|
| Attribution | None: no model or tool credits or "generated with" lines. Human co-authors keep their credit |
| Branch names | Describe the change, such as `roads/curve-toggle` |
| Commits | Follow the repo's conventions |
| Reviewers | Claude Opus and GPT Sol |
| Delivery review | A `council` loop with GPT Sol |
| Cold reader for `write` | GPT Luna |

A project's `AGENTS.md` or `CLAUDE.md` overrides any of these for that project.

`POLICY.md` also sets when an agent stops to ask you: only for decisions that are yours, actions you didn't authorize or can't undo, and facts it couldn't find after looking. Everything else it decides, then tells you what it decided and why. Calls carry their own permissions too. Saying "full send" authorizes the commits, pushes, tests, and merge that workflow needs, so it doesn't stop to ask for each one. That's what lets you hand off a whole task instead of steering every step.

## How it works

Ystack installs no always-on service. Model calls go through your harness and the providers you set up, PR work goes through your `gh` login, and a reviewer gets the code it needs to review. Agents read three kinds of files:

- **`POLICY.md`** loads every session, through a short pointer the installer adds to each harness's global instructions. Cursor has no global instruction file, so there you add a user rule by hand ([setup](docs/architecture.md#how-each-harness-finds-the-skills)). It holds your rules, your reviewers, and when an agent should stop and ask you.
- **`skills/<name>/SKILL.md`** loads only when a request matches the skill. Until then, the harness sees just its name and one-line description.
- **`shared/runtime.md`** loads when a skill starts another agent, handles a PR, or needs a harness tool. It's written once and linked from each skill that needs it.

Models don't reliably do the same thing twice, so the split between code and instructions is deliberate. Anything that has to happen the same way every time is a script: installing, watching a PR, validating the skills. Anything that needs judgment, like what to test or whether a finding is real, is left to the model. The skill spells out the steps it must not skip and leaves the rest open. When a model keeps getting a step wrong, that step becomes code. Anthropic's [skill-writing guidance](docs/sources.md#anthropic-skill-authoring) calls this matching the degrees of freedom to how fragile the task is. Its [guide to building agents](docs/sources.md#anthropic-agent-design) makes a similar distinction between fixed workflows and decisions the model makes.

<details>
<summary>Where each harness finds the skills</summary>

| Harness | Skills folder | How a second agent starts |
|---|---|---|
| T3 Code | its provider's folder | `delegate_task`, on either provider |
| Claude Code | `~/.claude/skills` | Agent tool, or `codex exec` |
| Codex | `~/.agents/skills` | subagents, or `claude -p` |
| Cursor, Gemini CLI, OpenCode, Copilot CLI, Pi | `~/.agents/skills` | subagents, or either CLI |

</details>

The scripts are tested like any other code. Three suites run in CI on Linux and macOS for every change, covering the installer and its rollback, the PR watcher, the review snapshot, the companion board, and the attribution check that `full-stop` and `full-send` run before every push. A routing eval checks that the skill descriptions pick the right skill. T3 Code is the primary harness because it runs Claude and Codex threads side by side. [Architecture](docs/architecture.md) has the details.

## Council and companion

Most of Ystack makes one agent more careful. These two calls do something a single agent can't. `council` puts the work in front of reviewers who didn't write it, and `companion` keeps the project's state outside any one thread. Models tend to rate their own output higher than comparable output from others, and struggle to correct reasoning errors without outside feedback. Long sessions have a problem of their own: models can miss information in the middle of a long context, and do worse as the input grows ([Sources](docs/sources.md)). Those findings shaped `council`'s fresh reviews and `companion`'s short board. If I had to cut Ystack down to a few skills, these two would stay.

| | `council` | `companion` |
|---|---|---|
| **What it is** | Reviewers who didn't write the work | A group of threads working one project |
| **How long it runs** | One review, or a few rounds | Days or weeks |
| **Who takes part** | The reviewers on your roster, read-only | Threads you start, each holding a role |
| **What it leaves behind** | Findings, a verdict, and a ledger of what was fixed | A board of goals and decisions, and a timeline of how they changed |
| **Reach for it when** | You want a check before something ships or can't be undone | The work is too big or too long for one context window |

**`council`** hands the work to reviewers who didn't write it, always on a different model from the author when your roster has one. They all get the same frozen snapshot of the source and diff, or the design document, with a brief that leaves out the author's opinion. An approval only counts if it matches that snapshot, and the author has to answer every finding in a ledger. It runs as a panel, with every reviewer at once, or as a loop, with one reviewer until it approves the final diff. I'd rather have two reviewers disagree in a comment than find out in production. [How council works, and why not just ask the same model](docs/council.md).

**`companion`** turns every thread you start in a project into a member of one group. Each thread holds a role and works from a shared board of goals, contracts, and messages, so no single context has to hold the whole project. I plan with one thread, then have it start as many others as the work needs, and they prompt each other until it's done, inside the permissions I've given them. [How companion works, how I use it, and why not five subagents](docs/companion.md).

They work together. A `companion` role asks another role for review, and when no thread on another model is running, it starts one through `council`.

## Writing

[`write`](skills/write/SKILL.md) has three modes. For "Make this release note sound like me," it drafts, working on the draft's structure and keeping your facts and voice. For "Will this update make the team think the rollout is finished?", it checks what a reader would infer from the wording. For "Write a skill for our deploy process," it writes for agents, turning the process into steps an agent can follow and outcomes it can verify. [How it works](docs/write.md)

Ask for a draft with `/write make this release note sound like me`. To include a fresh reader, try `/write make this release note sound like me and check what readers would take away`. The [independent check](skills/write/references/cold-check.md) gives GPT Luna the context the audience gets. If the first pass calls for a substantial fix, a second fresh reader checks the revision. In Codex, use `$write` with the same wording.

Say your update reads, "We tested the import and shipped the export." A teammate might read that as a sign that the export went out untested. If both passed, say so. If only the import passed, say what you know about the export. A fresh reader can flag the ambiguity before your teammate has to ask. Models are bad at catching this in their own writing, and I think it's the most common way good work gets misread.

## What isn't here

Some jobs don't need a skill. A capable agent does them well from a plain request, and a skill would only add another opinion to argue with. Ask for them directly:

```
open a PR for this branch. title it with why it matters.
we're mid-rebase with a conflict in api.ts. keep both sides' intent.
build two throwaway versions of this drag-and-drop so I can feel which works.
how does Postgres implement advisory locks? cite the docs and source.
```

Project conventions such as issue labels, glossaries, and decision records belong in the project's own `AGENTS.md` or `CLAUDE.md`. [The curation record](docs/curation.md) lists every skill that was cut and why.

## Make it yours

Ystack is my setup. Fork it and make it yours. Every skill is a Markdown file, so if one handles your repo badly, edit it. You don't have to do any of this by hand: tell your agent what you want, like "add Gemini as a reviewer" or "start my branch names with feature/", and it edits the files.

- **Swap the models.** The reviewer roster is a table in [`POLICY.md`](POLICY.md). Add Gemini, drop to a single reviewer, or change the effort level. `council` runs one reviewer per row. The delivery review that `full-stop` and `full-send` require, and the cold reader for `write`, are set there too. [Reviewer setup](docs/reviewers.md) shows the edits.
- **Change the lean set.** Edit the `lean` list in [`profiles.json`](profiles.json) and apply the lean profile again.
- **Fix a step that's wrong for your repo.** Skills are plain Markdown. Edit the one that misbehaves and run `python3 tools/validate.py`. The [skill-writing guide](skills/write/references/writing-for-agents.md) explains the shape the skills follow.
- **Set your rules** for attribution, branch names, and commits in the Your rules section of [`POLICY.md`](POLICY.md#your-rules). Override them for one repo in its `AGENTS.md` or `CLAUDE.md`.
- **Take in upstream changes** by merging `main` into your fork and applying your profile again.

## Questions

<details>
<summary>I only pay for one model. Is Ystack still useful?</summary>

Yes. The reflexes and most calls work with any model. Set `council` to a single reviewer row and it still gets you a reviewer with fresh context and no stake in the diff. The default delivery review loops with GPT Sol, so change the **Delivery review** line to a model you have.

</details>

<details>
<summary>Why skills and not hooks?</summary>

Hooks are specific to each harness, and skills work across all eight. The parts that must happen the same way every time are already enforced in code the skills run: the PR watcher, the review snapshot, the locked companion board, and the attribution check before every delivery push. Skills carry the judgment around them, like what to test or whether a finding is real. [Harness capabilities](docs/architecture.md#how-each-harness-finds-the-skills)

</details>

<details>
<summary>Does Ystack send anything off my machine?</summary>

The installer creates links and edits local configuration. Companion stores its board in `.ystack/`, makes sure Git ignores it, and refuses to set up if any of it is already tracked. Review snapshots leave the board out. Model calls run through your harness and configured providers. A reviewer can receive the code or task-relevant excerpts it needs for the review.

</details>

<details>
<summary>Where do skill changes go?</summary>

Usually into your fork. Fixes that help everyone are welcome upstream (see [Contributing](#contributing)). Profiles, plugin options, and the local checks are in [Installing and checks](docs/install.md).

</details>

## Credit

Ystack began from Superpowers, Matt Pocock's skills, and TStack, which overlap a lot. With two of them installed, I had two brainstorming skills, two versions of TDD, and two code reviews giving the agent conflicting instructions. Of the 50 Superpowers and Matt Pocock skills, Ystack keeps 8, folds 15 into a stronger sibling, adapts 2 into guidance inside `write`, and drops 25. TStack's 9 became 5. Those were judgment calls, and you may disagree with some of them. That's why each one is written down in [the curation record](docs/curation.md), with each collection pinned to the commit it was compared against, so you can compare any skill with its original.

- **[Jesse Vincent](https://github.com/obra)** for [Superpowers](https://github.com/obra/superpowers). Ystack's debugging, TDD, planning, worktree, and verification discipline starts with his.
- **[Matt Pocock](https://github.com/mattpocock)** for [his skills](https://github.com/mattpocock/skills). Ystack's design interviews, debugging feedback loop, and plan handoffs come from his.
- **[Theo Browne](https://github.com/t3dotgg)** for [TStack](https://github.com/t3dotgg/tstack) and [T3 Code](https://github.com/pingdotgg/t3code). `council`, `full-send`, `full-stop`, `takeover`, and `babysit` began as TStack's.
- **[Lauren Tan](https://github.com/poteto)** for [pstack](https://github.com/cursor/plugins/tree/main/pstack). Every skill here was rewritten in its format: one job per skill, concrete steps, and a line that defines when the work is done. Its README showed me how to write about a personal setup.
- **[Vercel](https://github.com/vercel-labs/web-interface-guidelines)**, **[Jakub Krehel](https://github.com/jakubkrehel/make-interfaces-feel-better)**, and **[Emil Kowalski](https://github.com/emilkowalski/skills)** for the Web Interface Guidelines, Make Interfaces Feel Better, and Emil's design-engineering skills. `pixel-peep`'s defaults, worst-case data, and interruption checks come from them.
- **[Paul Bakaus](https://github.com/pbakaus/impeccable)** for Impeccable and **[Leonxlnx](https://github.com/Leonxlnx/taste-skill)** for Taste Skill. `pixel-peep`'s visual-design rules and AI-slop tells come from them.
- **The StoryScope authors** (Russell, Rajendhran, Pham, Iyyer, and Wieting) for showing how much narrative structure can reveal about the authorship of fiction. `write` draws on that finding.

Ystack is MIT licensed. The collections it draws on are MIT licensed too, except Impeccable, which is under the Apache License 2.0. Their licenses are in [`licenses/`](licenses/). [Curation](docs/curation.md) shows which upstream skill became which Ystack skill.

## Contributing

If a skill worked well for you, I'd like to hear what you used it for. If an instruction keeps sending the agent the wrong way, open a PR with the prompt, what happened, and what you changed. The [contribution guide](CONTRIBUTING.md) has the local checks.
