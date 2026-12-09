# Where the skills came from

Ystack started from three public collections, all MIT licensed, and adds skills of its own. Each collection is pinned to the commit it was compared against:

- **[Superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7)** 7.0.1 by Jesse Vincent: disciplined engineering workflows for debugging, TDD, plans, and review.
- **[Matt Pocock's skills](https://github.com/mattpocock/skills/tree/5863806dd4e15c63174bee4e7515a4256792ecfa)** 1.2.3: interviews, planning, debugging, and writing workflows.
- **[TStack](https://github.com/t3dotgg/tstack/tree/11e37a74d0a6868c121cd0910ab2b3bd9873b92a)** by Theo Browne: pull-request workflows for T3 Code.
- **Written here:** `companion`, `step-back`, and `write`, which absorbed the former `human` and `cold-read` skills.

`pixel-peep` was added later from five design collections, four MIT licensed and one (Impeccable) under the Apache License 2.0. They are listed in [UI collections](#ui-collections).

## How the cuts were made

Where two collections covered the same job, the stronger workflow became the base, and the other's useful parts were merged into it, so each job has one skill. A skill was dropped when it did one of these things:

- It served one author's own projects.
- It taught something a capable model already does well from a plain request.
- It encoded a preference that belongs in the user's own rules.
- It opened a debate rather than giving steps that are right every time.

Personal preferences such as attribution, branch names, and which models review live in the Your rules section of [`POLICY.md`](../POLICY.md), not in any skill. The skills were rewritten in the shape used by [pstack](https://github.com/cursor/plugins/tree/main/pstack) and Anthropic's [skill-authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): one job per skill, concrete steps, shared rules stated once, and a `**Reply:**` line that defines done. See the [skill-writing guide](../skills/write/references/writing-for-agents.md).

## Superpowers

| Upstream skill | Outcome |
|---|---|
| `brainstorming` | Kept as `hash-out` |
| `diagnosing-superpowers` | Dropped: Useful mainly to whoever maintains the stack itself. |
| `dispatching-parallel-agents` | Merged into `build` |
| `executing-plans` | Merged into `build` |
| `finishing-a-development-branch` | Merged into `clean-room`, which now owns cleanup. Landing work is `full-stop` and `full-send`. |
| `receiving-code-review` | Merged into `red-pen` |
| `requesting-code-review` | Merged into `red-pen` |
| `subagent-driven-development` | Merged into `build` |
| `systematic-debugging` | Merged into `repro` |
| `test-driven-development` | Merged into `build` as its test-first mode |
| `using-git-worktrees` | Kept as `clean-room` |
| `using-superpowers` | Dropped: Harnesses already choose skills by their descriptions, so a router skill only repeats them. |
| `verification-before-completion` | Kept as `receipts` |
| `writing-plans` | Kept as `game-plan` |
| `writing-skills` | Adapted: Maintainer guidance in the `write` skill. |

## Matt Pocock's skills

| Upstream skill | Outcome |
|---|---|
| `ask-matt` | Dropped: Harnesses already choose skills by their descriptions, so a router skill only repeats them. |
| `claude-handoff` | Merged into `handoff` |
| `code-review` | Kept as `red-pen` |
| `codebase-design` | Dropped: An opinionated design philosophy that invites debate rather than repeating reliably. A prompt does the job. |
| `diagnosing-bugs` | Kept as `repro` |
| `domain-modeling` | Dropped: Glossaries and decision records are project conventions, better kept in the project. |
| `git-guardrails-claude-code` | Dropped: Specific to one harness. |
| `grill-me` | Merged into `hash-out` |
| `grill-with-docs` | Merged into `hash-out` |
| `grilling` | Merged into `hash-out` |
| `handoff` | Kept as `handoff` |
| `implement` | Kept as `build` |
| `improve-codebase-architecture` | Dropped: An opinionated design philosophy that invites debate rather than repeating reliably. A prompt does the job. |
| `loop-me` | Dropped: An unfinished upstream skill with no use here. |
| `migrate-to-shoehorn` | Dropped: Specific to one TypeScript library. |
| `prototype` | Dropped: A capable model builds a throwaway prototype from a plain request. |
| `research` | Dropped: A capable model researches with citations from a plain request. |
| `resolving-merge-conflicts` | Dropped: A capable model resolves conflicts from a plain request. takeover covers rebasing inherited work. |
| `scaffold-exercises` | Dropped: Specific to one course's exercise layout. |
| `setup-matt-pocock-skills` | Dropped: Tracker conventions are the user's to define. |
| `setup-pre-commit` | Dropped: Hook setup a capable model already does well. |
| `setup-ts-deep-modules` | Dropped: Specific to one dependency-cruiser setup. |
| `tdd` | Merged into `build` as its test-first mode |
| `teach` | Dropped: A learning workspace, outside the engineering jobs this stack covers. |
| `to-questionnaire` | Dropped: Too narrow a job for a general stack. |
| `to-spec` | Merged into `game-plan`: A plan header carries the decisions a spec would. |
| `to-tickets` | Merged into `game-plan`: Plans can be published as one issue per task. |
| `triage` | Dropped: Issue triage is a maintainer workflow that depends on the user's tracker conventions. |
| `wait-what` | Dropped: Re-explaining a point is something a capable model already does when asked. |
| `wayfinder` | Dropped: A heavy tracker workflow for rare multi-session efforts. |
| `wizard` | Dropped: Too narrow a job for a general stack. |
| `writing-beats` | Dropped: A personal writing workflow, not engineering work. |
| `writing-for-agents` | Adapted: Maintainer guidance in the `write` skill. |
| `writing-fragments` | Dropped: A personal writing workflow, not engineering work. |
| `writing-shape` | Dropped: A personal writing workflow, not engineering work. |

## TStack

| Upstream skill | Outcome |
|---|---|
| `full-send` | Kept as `full-send` |
| `full-stop` | Kept as `full-stop` |
| `takeover` | Kept as `takeover`, with `modernize`'s rebase-and-reassess step folded in |
| `council` | Kept as `council` |
| `babysit-pr` | Kept as `babysit` |
| `sol-loop` | Merged into `council` as its loop mode, with the reviewer model set in `POLICY.md` |
| `file-pr` | Merged into the delivery steps of `full-stop` and `full-send` |
| `leaving-pr-comments` | Merged into `babysit`, with attribution left to the user's rules |
| `modernize` | Merged into `takeover` |

## UI collections

`pixel-peep` is a Ystack skill built from five collections, each pinned to the commit it was compared against. Its defaults live in [`shared/ui-defaults.md`](../shared/ui-defaults.md), which `red-pen` also reads. Agents load that file while they work, so it carries no source labels; this section records where each part came from. Where the sources disagree on a value, the defaults give a range and defer to the project's own design rules: press scale 0.95–0.98 (Make Interfaces Feel Better 0.96, Emil 0.97), stagger 30–100ms (Emil 30–80ms, Make Interfaces Feel Better about 100ms), dense desktop hit areas 24–40px (Vercel 24px, Make Interfaces Feel Better 40px), reduced motion (Vercel allows turning it off, Emil prefers gentler motion), and page overscroll by surface type (Vercel and Emil differ).

- **[Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937)** by Vercel Labs
- **[Make Interfaces Feel Better](https://github.com/jakubkrehel/make-interfaces-feel-better/tree/7e2fab591128e6d41fa03e04f4a4926136c0b3cf)** by Jakub Krehel
- **[Emil Kowalski's skills](https://github.com/emilkowalski/skills/tree/fba220cc17cf5699e925e6b7eac006c36eed0d00)**
- **[Impeccable](https://github.com/pbakaus/impeccable/tree/762a23464536476382ff4353312f3b1b2f94ecc5)** by Paul Bakaus (Apache License 2.0)
- **[Taste Skill](https://github.com/Leonxlnx/taste-skill/tree/952435f63acece7d2fcb4b4d3c1786c1c43603e0)** by Leonxlnx

| Upstream | Outcome |
|---|---|
| Web Interface Guidelines (`command.md` and README) | Adapted into the defaults: accessibility, forms, content, typography, performance, theming. Dropped: the section Vercel labels Vercel-specific (Title Case, `&`, house copy style). |
| Vercel's `web-design-guidelines` skill | Dropped: a review wrapper around the same list. `red-pen` reviews with the defaults instead. |
| `make-interfaces-feel-better` | Adapted into the defaults: surfaces, icons, typography, motion restraint. Fixed values stated as "always" (press scale 0.96, icon swap values, outline colors) became ranges or were left out. Its "not verified" discipline shaped the skill's reporting. |
| `emil-design-eng`, `review-animations` | Adapted into the motion defaults: whether to animate, purpose, easing, duration, origin, interruptibility. Dropped: the persona opener and "default to flagging", which conflicts with `red-pen`. |
| `break-ui` | Adapted as the worst-case data check and its catalog. The persistent "Demo / Worst case" toggle was dropped; worst-case data is temporary. |
| `fix-layout-shift` | Adapted as the layout-shift check. Its Playwright recording script was left out for now. |
| `interrupt-ui` | Adapted as the interruption check, run as one script in the page. |
| `mobile-native` | Adapted into the mobile defaults and the real-device caveat. |
| `remove-animations`, `find-animation-opportunities`, `improve-animations` | Folded into the motion defaults' frequency rule. A capable model audits motion from a plain request. |
| `learn-taste` | Dropped for now: recording a user's design corrections is a separate job the user starts, not a reflex. |
| `animate`, `animate-expo`, `choreograph`, `gestures`, `apple-design`, `animation-vocabulary`, `prototype`, `pick-ui-library`, `ask-sonner`, `ask-emil`, `write-swift` | Dropped: motion-building recipes, one author's library choices, React Native or Swift, or routers. `gestures` contributed its 44px hit-target rule. |
| Impeccable `craft-floor`, `layout`, `typeset`, `colorize` | Adapted into the visual-design rules, the AI-slop tells, and the tab-order rule, with changes. Dropped: its commands, modes, visual "worlds", detector CLI, live mode, and its taste calls (card radius ranges, banned eyebrow labels stated as absolute). |
| Taste Skill (`SKILL.md` Never list, `copy-tells`) | Adapted into the AI-slop tells: scroll fades, invented proof, stat strips, filler words. Dropped: its landing-page generator, asset kit, dealt layouts, and its outright ban on violet, which became "a violet accent nobody chose". |
