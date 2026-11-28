![Ystack, the setup I've settled into: a set of skills for coding agents. Decide, build, prove, review, ship, carry on.](.github/banner.png)

Anyone who spends real time with agentic coding tools runs into problems. Most of us hit the same ones sooner or later, whatever model or harness we use.

I spent months working through mine. I tried different frameworks and skill collections, used them on real projects, and kept what held up. Ystack is the stack I ended up with, and it's what I use every day. It stands on other people's work, and most of the best ideas in it are theirs. [Credit](#credit) says whose.

I'm not publishing it to solve every issue you run into. Everyone's work is a little different. This is my solution to the problems I ran into, and I hope some of it is useful to you.

It's 16 skills built around one loop: decide what to build, build it, prove it works, get it reviewed by someone who didn't write it, ship it, and keep going across sessions. Each skill does one job in that loop as concrete steps, and ends with something you can check yourself.

I run it in T3 Code with Claude Opus and GPT Sol reviewing each other, because those are the subscriptions I have. The models, the number of reviewers, and the harness are all settings, so yours can be different.

## Quick start

You need Git and Python 3.11 or later.

```sh
git clone https://github.com/YasirKhan36/Ystack.git
cd Ystack
python3 tools/install.py --profile lean           # preview the changes
python3 tools/install.py --profile lean --apply   # link the skills
```

### Or let your agent set it up

If you'd rather not edit anything by hand, fork the repo, then paste this into a coding agent (Claude Code, Codex, T3 Code, or any harness Ystack supports). It looks at your setup, asks you a few questions, and does the rest:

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
6. Run python3 tools/validate.py --installed --profile <my choice> and fix anything it reports.
7. If this is my fork, commit the POLICY.md change and push it to my fork.
8. Finish with a short summary: what's installed, who reviews, my rules, and three prompts I should try first in a new session.
```

Skills load at the start of a session, so open a new one when it's done.

**Jump to:** [the loop](#the-loop) · [calls and reflexes](#calls-and-reflexes) · [your rules](#your-rules) · [how it works](#how-it-works) · [council and companion](#council-and-companion) · [writing skills](#two-writing-skills) · [combinations](#combinations-i-reach-for) · [what isn't here](#what-isnt-here) · [make it yours](#make-it-yours) · [credit](#credit)

## The loop

| Stage | Skills | What you can count on |
|---|---|---|
| Decide | `hash-out`, `game-plan` | Decisions settled before code, and a plan where every task ends in a check |
| Build | `build`, `clean-room` | Work done in an isolated checkout, alone or fanned out to helpers, with tests first when you want them |
| Prove | `repro`, `receipts` | No "fixed" or "done" without a command you can rerun. [How](docs/shipping.md) |
| Review | `red-pen`, `council` | Findings checked against the code, from reviewers who didn't write it. [How](docs/reviews.md) |
| Ship | `full-stop`, `full-send`, `babysit`, `takeover` | A PR that's proven, reviewed, and green, merged only if you said so. [How](docs/shipping.md) |
| Carry on | `handoff`, `companion` | State written down where the next thread can read it. [How](docs/companion.md) |
| Write | `human`, `cold-read` | Prose that doesn't read like a model wrote it, or imply more than you meant |

Everything else is either yours to decide, in [your rules](#your-rules), or something a capable agent already does well from a plain request. See [what isn't here](#what-isnt-here).

## Calls and reflexes

The skills come in two kinds. **Calls** are the 10 you ask for by name. **Reflexes** are the 6 the agent loads on its own when your request matches them.

### Calls

```
council: what would you block this change on?
run a council loop on this branch.
full stop. get this to a PR I can merge.
full send. land it once it's green and reviewed.
start the companion workflow for this project.
grill me on this background-job design before I build it.
take over PR 41. keep the original author's credit.
humanize this cover letter.
```

| Call | What you get | Lean |
|---|---|---|
| [`council`](skills/council/SKILL.md) | Reviews from models that didn't write the work: a panel with one review from every model on your roster, or a loop of rounds with one reviewer until it approves the final diff | ✓ |
| [`companion`](skills/companion/SKILL.md) | One project worked by many threads across models, sharing a private board of goals, roles, contracts, and messages, plus a history that is only ever added to | ✓ |
| [`full-stop`](skills/full-stop/SKILL.md) | A verified, reviewed PR with green checks that's ready for you to merge | ✓ |
| [`full-send`](skills/full-send/SKILL.md) | The same, carried through the merge | ✓ |
| [`takeover`](skills/takeover/SKILL.md) | Someone else's PR, branch, or thread, rebased, finished, and with their credit kept | |
| [`hash-out`](skills/hash-out/SKILL.md) | An interview that settles the decisions before anything gets built | ✓ |
| [`repro`](skills/repro/SKILL.md) | A failing reproduction first, then the fix that makes it pass | ✓ |
| [`red-pen`](skills/red-pen/SKILL.md) | Findings ranked by severity, each with a concrete failure case | ✓ |
| [`human`](skills/human/SKILL.md) | A draft restructured so it no longer reads like a model wrote it, based on the StoryScope study (University of Maryland and Google DeepMind) | ✓ |
| [`cold-read`](skills/cold-read/SKILL.md) | Text that leaves its reader with the right takeaway, checked by a fresh agent that sees only what the reader sees: PR descriptions, status updates, reports, docs, and résumés | ✓ |

`full-stop` and `full-send` need a GitHub remote and a reviewer they can reach. The default reviewers are Claude Opus and GPT Sol. If you only have one of them, see [Questions](#questions).

### Reflexes

The other 6 skills are reflexes. The agent is meant to pick them up on its own when the work calls for them. "Meant to" is doing some work in that sentence. A skill is an instruction, not a guarantee, and a model deep into a long session will sometimes skip one. When it matters, name the skill.

You usually won't need to, though. Every harness shows the agent each skill's one-line description at the start of a session, and the agent loads a skill when your request matches it. The descriptions are written around situations, not commands, so plain requests are enough:

> **"The date parser returns the wrong day for timestamps near midnight. Fix it."**
> This is a bug report, so `repro` loads first. The agent makes the wrong day show up on command before it touches the parser. Then "fix it" means claiming a result, so `receipts` loads. That reply has to include the same command passing.
>
> **"Implement the plan in docs/plan.md, but don't touch what I have open."**
> A written plan loads `build`. Keeping your uncommitted work safe loads `clean-room`, so the work happens in a separate checkout and your files stay as they are.
>
> **"The reviewer left comments on my PR. Go address them."**
> `babysit` loads. It reads every open thread, checks each finding against the current code, fixes the ones that are real, and replies in each thread before resolving it, including the findings it declined. Then it watches CI until the PR is ready.

None of those requests mention a skill. Each one brings in steps a bare agent would usually skip. That's most of the value of the reflexes: the steps people forget to ask for happen because of how the request reads. If one doesn't load when you expect it to, name it.

| Reflex | What it does | Lean |
|---|---|---|
| [`game-plan`](skills/game-plan/SKILL.md) | Breaks the work into repo-specific tasks, each with the check that proves it, and can publish them as issues | |
| [`build`](skills/build/SKILL.md) | Carries out a plan inline, through helpers, or in parallel when their writes don't overlap, test-first when you ask | |
| [`clean-room`](skills/clean-room/SKILL.md) | Moves work into an isolated checkout, and cleans up only what it created | |
| [`receipts`](skills/receipts/SKILL.md) | Shows the evidence before any claim that something is fixed, passing, or ready | ✓ |
| [`babysit`](skills/babysit/SKILL.md) | Watches a PR through review and CI, fixes real findings, and answers every thread | ✓ |
| [`handoff`](skills/handoff/SKILL.md) | Writes a self-contained brief so another session can carry on, when `companion` isn't on | |

Where each skill came from, and what was cut and why, is in [curation](docs/curation.md).

## Your rules

Preferences don't belong in skills. Whether commits mention a model, how branches are named, and which models review are your call, so they live in [`POLICY.md`](POLICY.md), and every skill reads them from there.

| Setting | Default |
|---|---|
| Attribution | None: no model names, co-author trailers, or "generated with" lines |
| Branch names | Describe the change, such as `roads/curve-toggle` |
| Commits | Follow the repo's conventions |
| Reviewers | Claude Opus and GPT Sol |
| Delivery review | A `council` loop with GPT Sol |
| Cold reader for `cold-read` | GPT Luna |

A project's `AGENTS.md` or `CLAUDE.md` overrides any of these for that project.

## How it works

Nothing runs in the background. Agents just read files:

- **`POLICY.md`** loads every session, through a short pointer the installer adds to each harness's global instructions. It holds your rules, your reviewers, and when an agent should stop and ask you.
- **`skills/<name>/SKILL.md`** loads only when a request matches the skill. Until then, the harness sees just its name and one-line description.
- **`shared/runtime.md`** loads when a skill starts another agent, handles a PR, or needs a harness tool. It's written once and linked from each skill that needs it.

| Harness | Skills folder | How a second agent starts |
|---|---|---|
| T3 Code | its provider's folder | `delegate_task`, on either provider |
| Claude Code | `~/.claude/skills` | Agent tool, or `codex exec` |
| Codex | `~/.agents/skills` | subagents, or `claude -p` |
| Cursor, Gemini CLI, OpenCode, Copilot CLI, Pi | `~/.agents/skills` | subagents, or either CLI |

T3 Code is the primary harness because it runs Claude and Codex threads side by side. The rest of the repo is support: `tools/` has the installer, validator, tests, and routing eval, `docs/` explains the bigger skills and where everything came from, and `profiles.json` lists the lean set. [Architecture](docs/architecture.md) has the details.

## Council and companion

These are the two calls where more than one agent works on the same thing, and they solve different problems. `council` gets you a second opinion on a piece of work. `companion` keeps a whole project moving across many threads.

| | `council` | `companion` |
|---|---|---|
| **What it is** | Reviewers who didn't write the work | A group of threads working one project |
| **How long it runs** | One review, or a few rounds | Days or weeks |
| **Who takes part** | The reviewers on your roster, read-only | Threads you start, each holding a role |
| **What it leaves behind** | Findings, a verdict, and a ledger of what was fixed | A board of goals and decisions, and a timeline of how they changed |
| **Reach for it when** | You want a check before something ships or can't be undone | The work is too big or too long for one context window |

They work together. A `companion` role asks another role for review, and when no thread on another model is running, it starts one through `council`.

### Council: a second opinion that isn't the author

An agent that reviews its own work in the same session is mostly rereading its own reasoning. It already decided what the code was supposed to do, so it checks whether the code does that, not whether that was right. [`council`](skills/council/SKILL.md) hands the work to reviewers who didn't write it, by default on a different model family, and then makes the author answer every finding.

It runs in two modes:

- **Panel.** Every reviewer on your roster gets the same work at the same time, and none of them sees the others' reviews. I use it before anything hard to reverse, such as a migration, auth, or a delete, where two independent reads are worth the wait.
- **Loop.** One reviewer works in rounds: it reviews, the author fixes, and it rechecks until it approves the final diff. This is the default delivery review for `full-stop` and `full-send`, so a PR never reaches you with only its author's approval.

What makes it more than "ask another model":

- **The work is frozen.** Reviewers get an exact commit or file list, so every reviewer sees the same thing and nothing changes under them.
- **The brief is the same for everyone, and it isn't the author's opinion.** It gives the goal, what's out of scope, and the checks that ran. It doesn't say what the author thinks is fine. For a UI change, it includes before-and-after screenshots, so reviewers judge what users will see.
- **Findings come in one format.** Each one is graded blocker, should, or nit, with the claim, the evidence, and the fix. The verdict is approve or changes. `red-pen` and `companion` use the same format, so a finding means the same thing wherever it came from.
- **The author can't wave findings away.** It checks every finding against the code itself, and keeps a ledger of what it fixed, disputed, or declined, with a reason for each. If the fixes change behavior, the reviewers look again.
- **Disagreements come to you.** A finding still disputed after two replies goes to you, with each side in a couple of lines. A reviewer that can't run is reported as missing, never quietly swapped for another model.

<details>
<summary><b>Why not just ask the same model to double-check?</b></summary>

A second pass by the same model, or a subagent the author briefed, starts from the author's framing. It's told what the change is for and, usually, what the author already believes about it. So it tends to look in the same places and accept the same assumptions. A different model family makes different mistakes, and a brief that leaves out the author's opinion lets the reviewer form its own. In my experience that catches more of what matters, though I haven't measured it.

A same-model check is still fine for small, low-stakes changes. `red-pen` does that, and it hands anything large or risky to `council`.

</details>

Reviews cost time and tokens, and a loop can run for several rounds. For a one-line change, skip it.

### Companion: a team that keeps itself going

The name `companion` only tells half the story. It sounds like one partner, but it scales to however many threads the work needs. Every thread you start in the project joins one group, holds a role, and works from a shared board of goals, contracts, and messages. [How the board works](docs/companion.md).

Here's how I like to use it. It starts with one thread. I work the idea through with a single agent, using whatever skills fit, usually `hash-out` and then `game-plan`. Once I'm happy with the plan, I tell that thread to turn on `companion` and start the other threads. I decide how many, which models, and what role each one gets. From there the threads keep prompting each other until the work is done. In T3 Code, one thread can message another directly. A Codex thread finishes a piece, posts it to the board, and prompts the thread whose role picks it up next. A Claude thread finds a bug in another role's code and sends back the failing case, and that role fixes it. Before any PR, the author asks a thread on the other model to review it. Every thread reads the same goals, roles, and contracts from the board, so none of them drifts off on its own version of the task. Parts of Ystack were built this way.

<details>
<summary><b>Why not just spawn five subagents?</b></summary>

Because subagents waste what the newest models are good at. A current model can hold a large design in its head, notice when a task is solving the wrong problem, and make sound calls without supervision. A subagent gets to use very little of that. It gets a narrow prompt written for one step, no view of where the project is going, and no room to act on anything outside its brief. The smarter the model, the more that narrow prompt wastes, and the more it misses that it could have caught.

A companion thread gets what a capable model needs to do its best work:

- **The larger picture.** It starts from the board: your goals, the contracts between parts of the project, and the decisions already made. It knows why the work matters and what it has to fit with, so it can see when something is off even if nobody asked it to look there.
- **Ownership of a whole area.** It holds a role, not a step. It decides how to get its part done, follows problems across files, and pushes back through the board when another role's choice doesn't work for its own.
- **Room to think.** It spends its whole context window on its role. Nothing gets squeezed into one report and handed back, and nothing depends on a parent whose own context is filling up with everyone else's results.
- **An equal voice.** A subagent can only answer the question it was asked. A companion thread can recommend a different approach, object to another role's plan, or propose a change to a contract, and the other threads have to respond on the board. The threads align with each other as peers, so the best idea wins whichever model had it. Findings go on the board too, where you can see them and the author has to close each one with a reason.
- **Decisions you can trace.** When a subagent makes a call, the reasoning lives in a session that ends with its task, and all that's left is the parent's summary. On a companion project, every decision lands in the timeline with who made it, when, and why, along with the approaches that were tried and dropped. Weeks later you can still find out why the code is the way it is, and so can the next thread.
- **Time.** It's still there after the next push to check again, and it can hold a role for a week. When it compacts or ends, the board and the timeline let the next thread in that role carry on.
- **Peers.** Threads message each other directly, and each role's code gets used by roles running on another model. Mismatched assumptions surface early, and they go straight to the role that owns the code, with a failing case.

That's why the setup gets better as the models do. A smarter model has more to contribute, and here it has a voice to contribute with and a record that keeps what it decided. A better model then means better work, not just a better answer to a small question. I'm still the lead: once the threads are prompting each other, I mostly step in for direction, permissions, and anything irreversible, and the board leaves a record I can audit.

Subagents are still the better tool inside a thread, for a batch of independent tasks that report back once. `build` uses them that way.

</details>

This uses a lot of tokens, more with every thread you add. The threads also sometimes agree with each other too quickly. I still read the board, and I still review what lands.

## Two writing skills

Most of what a coding agent produces is code, but plenty of what ships is prose: PR descriptions, READMEs, release notes, the email explaining why the deadline moved. These two skills are the only ones here that aren't about code. If I had to cut Ystack down to a few skills, these two would stay.

**[`human`](skills/human/SKILL.md) fixes the shape of the writing, not just the surface.** Most "humanizers" swap out em dashes and the word "delve." The [StoryScope study](https://arxiv.org/abs/2604.03136) (University of Maryland and Google DeepMind) found that isn't where machine writing gives itself away. A classifier that ignored word choice entirely and looked only at structure (how a piece states its point, names feelings, refers to the world, and ends) told human writing from model writing with a 93% F1 score, and scrubbing the obvious tells barely moved it. So `human` works on structure. It stops the piece from spelling out its own moral, names the actual book, person, or number instead of a vague reference, and ends on something concrete. It can write a draft from scratch, rewrite one, or just list what gives the draft away.

**[`cold-read`](skills/cold-read/SKILL.md) checks what a reader will take away, which is often not what you wrote.** Readers don't just take in the literal words. They infer from what you chose to mention, what you put first, what you qualified, and what you left out. A sentence can be true in every word and still mislead. Models are bad at this, and I think it's the most common way good work gets misread. They check each sentence for accuracy, but they write from inside the author's context, so they can't see what the text implies to someone who wasn't there.

It shows up everywhere text gets handed to someone:

- **A status update** that says "we tested the import and shipped the export" makes the reader wonder whether the export was tested.
- **A PR description** with one careful qualifier makes the reviewer suspect the one area you meant to reassure them about.
- **An agent's own report** that says "the tests pass" reads as "it works," even when the tests never touch the change. That matters here more than anywhere, since the whole stack runs on agents telling you what they did.
- **A résumé line** like "Helped migrate the billing service" is accurate, and it tells a recruiter you were a helper.
- **A summary that leads with one example** reads as the whole scope of the work.

The skill reads the passage as its actual audience would: who they are, what they already know, and what question they came with. It writes down the takeaway they'd form, finds the wording or placement that causes a wrong one, and makes the smallest fix that keeps your voice and facts. Because the author can't read their own text cold, it then gives the finished text to a separate agent that sees only what the real reader sees, with none of your intent or notes. Where that agent's reading differs from what you meant, the text gets another fix. The approach comes from linguistics, specifically Grice's work on implicature and Roberts's on the question a reader brings to a text.

Use `human` to shape a draft and `cold-read` on the final wording. Either one works alone.

## Combinations I reach for

These are the sequences I use most:

- **`hash-out` → `game-plan` → `companion`.** Get grilled on a design until the decisions are settled, turn it into a plan with a check for each step, then split the plan into roles across threads. The plan is what keeps two models building the same thing.
- **`repro`, then `build` test-first.** Make the bug fail on command, keep that failure as a test, then fix it. The proof of the fix is the reproduction you started with.
- **`full-stop` with a `council` loop.** Get the branch to a reviewed, green PR, with one reviewer going over the diff in rounds until it approves the final version. I do the merge myself.
- **`council` before anything hard to reverse.** Migrations, auth, deletes. I'd rather have two reviewers disagree in a comment than find out in production.
- **`takeover` on an abandoned PR.** Rebase it onto today's `main`, check whether it still makes sense, and finish it with the original author's name still on it.
- **`human` → `cold-read`.** Every README, PR description, status update, and résumé line I care about goes through both.

## What isn't here

Some jobs don't need a skill. A capable agent does them well from a plain request, and a skill would only add another opinion to argue with. Ask for them directly:

```
open a PR for this branch. title it with why it matters.
we're mid-rebase with a conflict in api.ts. keep both sides' intent.
build two throwaway versions of this drag-and-drop so I can feel which works.
how does Postgres implement advisory locks? cite the docs and source.
write a skill for our deploy process, following docs/writing-skills.md.
```

Project conventions such as issue labels, glossaries, and decision records belong in the project's own `AGENTS.md` or `CLAUDE.md`. [The curation record](docs/curation.md) lists every skill that was cut and why.

## Make it yours

Ystack is my setup. Fork it and make it yours. Every skill is a Markdown file, so if one handles your repo badly, edit it.

- **Swap the models.** The reviewer roster is a table in [`POLICY.md`](POLICY.md). Add Gemini, drop to a single reviewer, or change the effort level. `council` runs one reviewer per row. The delivery review that `full-stop` and `full-send` require, and the cold reader for `cold-read`, are set there too. [Reviewer setup](docs/reviewers.md) shows the edits.
- **Change the lean set.** Edit the `lean` list in [`profiles.json`](profiles.json) and apply the lean profile again.
- **Fix a step that's wrong for your repo.** Skills are plain Markdown. Edit the one that misbehaves and run `python3 tools/validate.py`. [Writing skills](docs/writing-skills.md) explains the shape the skills follow.
- **Set your rules** for attribution, branch names, and commits in the Your rules section of [`POLICY.md`](POLICY.md#your-rules). Override them for one repo in its `AGENTS.md` or `CLAUDE.md`.
- **Take in upstream changes** by merging `main` into your fork and applying your profile again.

## Installing in detail

```sh
python3 tools/install.py [--profile lean|full] [--apply] [--disable-overlapping-plugins]
python3 tools/install.py --rollback <record>
```

- **Preview first.** Without `--apply`, the installer prints every link and config file it would change and touches nothing.
- **Apply.** `--apply` links each selected skill folder into the skills folder of every harness it finds. It also adds a short, clearly marked pointer to `POLICY.md` in their global instructions. Every changed file is backed up under `backups/<time>/`.
- **Roll back.** `--rollback <record>` restores the state from before that install. It stops without changing anything if an installed file was edited since.
- **Switch profiles** by running again with the other profile. Links for skills outside the new profile are removed. `full` is the default.
- **Using other plugins?** If Superpowers or Matt Pocock's plugins are installed too, you'll load two copies of the same skill. Preview `--disable-overlapping-plugins` and apply it to turn their entries off in Codex and Claude Code.
- **Just one skill.** Every skill folder works on its own. Use `cp -RL` so the shared runtime link comes along:

  ```sh
  cp -RL skills/receipts ~/.agents/skills/   # ~/.claude/skills/ for Claude Code
  ```

  Workflows that link to other skills, such as `full-stop`, need the whole checkout.

## Checks

| Command | What it proves |
|---|---|
| `python3 tools/validate.py` | Frontmatter, Codex metadata, links, symlinks, script syntax, and profiles are all consistent, and the README mentions every skill. Add `--installed` to check a live install. |
| `python3 tools/test_install.py` | Repeat installs, profile switches, rollback, and plugin changes behave correctly in a throwaway home folder. |
| `python3 tools/eval_routing.py claude --single` | A model that sees only the skill descriptions picks the expected skill for each case in `tools/routing-cases.json`. Use `codex <binary>` to test GPT. This one makes model calls. |

CI runs the first two checks on Linux and macOS for every PR and push to `main`. It makes no model calls.

## Questions

**I only pay for one model. Is Ystack still useful?** Yes. The reflexes and most calls work with any model. Set `council` to a single reviewer row and it still gets you a reviewer with fresh context and no stake in the diff. The default delivery review loops with GPT Sol, so change the **Delivery review** line to a model you have.

**Why skills and not hooks?** Hooks are tied to one harness, while every harness can read the same text, so a workflow written as a skill behaves the same in Claude Code and in Codex. The tradeoff is enforcement. A hook can block an action, while a skill can only ask for something.

**Does Ystack send anything off my machine?** No. The installer only creates links and edits local config files. `companion` keeps its board in an untracked `.ystack/` folder that git ignores, and never commits it. Your code still goes to whichever model providers your harness uses, under your own accounts, as it would without Ystack.

**Where do skill changes go?** Usually into your fork. Fixes that help everyone are welcome upstream (see [Contributing](#contributing)).

## Credit

Ystack began from Superpowers, Matt Pocock's skills, and TStack, which overlap a lot. With two of them installed, I had two brainstorming skills, two versions of TDD, and two code reviews giving the agent conflicting instructions. Of the 50 Superpowers and Matt Pocock skills, Ystack keeps 8, folds 15 into a stronger sibling, and drops 27. TStack's 9 became 5. Those were judgment calls, and you may disagree with some of them. That's why each one is written down in [the curation record](docs/curation.md), with each collection pinned to the commit it was compared against, so you can compare any skill with its original.

- **[Jesse Vincent](https://github.com/obra)** for [Superpowers](https://github.com/obra/superpowers). Ystack's debugging, TDD, planning, worktree, and verification discipline starts with his.
- **[Matt Pocock](https://github.com/mattpocock)** for [his skills](https://github.com/mattpocock/skills). Ystack's design interviews, debugging feedback loop, and plan handoffs come from his.
- **[Theo Browne](https://github.com/t3dotgg)** for [TStack](https://github.com/t3dotgg/tstack) and [T3 Code](https://github.com/pingdotgg/t3code). `council`, `full-send`, `full-stop`, `takeover`, and `babysit` began as TStack's.
- **[Lauren Tan](https://github.com/poteto)** for [pstack](https://github.com/cursor/plugins/tree/main/pstack). Every skill here was rewritten in its format: one job per skill, concrete steps, and a line that defines when the work is done. Its README showed me how to write about a personal setup.
- **The StoryScope authors** (Russell, Rajendhran, Pham, Iyyer, and Wieting) for showing that machine writing gives itself away in its structure, not its word choice. `human` is built on that finding.

Ystack is MIT licensed, as are all three collections it draws on. Their licenses are in [`licenses/`](licenses/). [Curation](docs/curation.md) shows which upstream skill became which Ystack skill.

## Contributing

If a skill worked well for you, I'd like to hear what you used it for. If an instruction keeps sending the agent the wrong way, open a PR with the prompt, what happened, and what you changed. The [contribution guide](CONTRIBUTING.md) has the local checks.
