# Long projects with `companion`

How `companion` lets many threads work one project across sessions and models, with its state kept outside any single context.

Every agent thread works inside a fixed context window. In a long session, the harness eventually compacts the earlier conversation into a summary, and details drop out: why a decision was made, which approach already failed, what another file expects. A subagent has the opposite problem. It starts clean, but it only knows what its brief tells it, and it's gone after one report.

[`companion`](../skills/companion/SKILL.md) is for a whole project. It keeps the state of the project outside any single context. The board holds the goals, roles, contracts, open messages, and current decisions. The timeline records how things got there. Both are plain Markdown files in `.ystack/` at the project root (`companion.md` and `timeline-companion.md`), kept out of Git. Threads write them through a locked helper, so one thread's update never silently overwrites another's, and the timeline is only ever added to. Any thread can read them at the start of a session, so nothing important depends on one context surviving. This turns on only when you ask for `companion` in a project, and asking to end it sets the board to `Status: disabled` and keeps both files. The [board format](../skills/companion/references/board.md) shows every section. Once it's on, it supports two kinds of work:

- **Long tasks across many threads.** Split the work into roles, each with its own thread and its own paths. Every context stays small and focused on one area, rather than one thread holding the whole project until it overflows. When a thread fills up or you close it, a new thread takes over the role from the board and picks up where the last one stopped.
- **Work that spans days.** Threads aren't running most of the time. Messages wait on the board for a role, and the next thread in that role handles them when it checks in.

## How I use it

The name `companion` only tells half the story. It sounds like one partner, but it scales to however many threads the work needs.

It starts with one thread. I work the idea through with a single agent, using whatever skills fit, usually `hash-out` and then `game-plan`. Once I'm happy with the plan, I tell that thread to turn on `companion` and start the other threads. I decide how many, which models, and what role each one gets. From there the threads keep prompting each other until the work is done, each within the paths its role owns. In T3 Code, one thread can message another directly. A Codex thread finishes a piece, posts it to the board, and prompts the thread whose role picks it up next. A Claude thread finds a bug in another role's code and sends back the failing case, and that role fixes it. Before any PR, the author asks a thread on the other model to review it, and no thread merges without an `APPROVE` for the exact head it's merging. Every thread reads the same goals, roles, and contracts from the board, so none of them drifts off on its own version of the task. Parts of Ystack were built this way.

`companion` allows for varying degrees of autonomy, and the setup above is only one of them. It runs anywhere from two threads that check in at every step to a dozen that plan, build, review, and merge on their own within the permissions you've granted. Your prompts set the number of threads, their roles and models, and how far they go before checking back.

<details open>
<summary><b>Why not just spawn five subagents?</b></summary>

Because subagents waste what the newest models are good at. A current model can hold a large design in its head, notice when a task is solving the wrong problem, and make sound calls inside the limits you set. A subagent gets to use very little of that. It gets a narrow prompt written for one step, no view of where the project is going, and no room to act on anything outside its brief. The smarter the model, the more that narrow prompt wastes, and the more it misses that it could have caught.

A companion thread gets what a capable model needs to do its best work:

- **The larger picture.** It starts from the board: your goals, the contracts between parts of the project, and the decisions already made. It knows why the work matters and what it has to fit with, so it notices when something is off, even somewhere nobody asked it to look.
- **Ownership of a whole area.** A subagent gets a step and hands back a result. A companion thread holds a role, and the role owns an area for as long as the project runs. Threads come and go as their context fills up, and each new one picks the role up from the board. Whoever holds it decides how that part gets built, keeps the contracts other roles depend on, and is the one they come to when something in that area breaks. Every other role does the same for its own area, so a change across a boundary is agreed between the two owners, not made by whoever got there first.
- **Room to think.** It spends its whole context window on its role. Nothing gets squeezed into one report and handed back, and nothing depends on a parent whose own context is filling up with everyone else's results.
- **An equal voice.** A subagent can only answer the question it was asked. A companion thread can recommend a different approach, object to another role's plan, or propose a change to a contract. The other threads answer it on the board, and the change happens only when you or the role that owns it agrees. Findings go there too, where you can see them, and the author closes each one with a reason.
- **Decisions you can trace.** When a subagent makes a call, the reasoning lives in a session that ends with its task, and all that's left is the parent's summary. On a companion project, every decision lands in the timeline with who made it, when, and why, along with the approaches that were tried and dropped. Weeks later you can still find out why the code is the way it is, and so can the next thread.
- **Time and peers.** The role is still there after the next push to check again, and it can run for weeks while the threads holding it change. Threads message each other, directly in T3 Code and through the board everywhere else, and each role's code gets used by roles on another model, so mismatched assumptions surface early and go straight to the role that owns the code, with a failing case.

A smarter model has more to contribute, and here it has room to contribute it and a record that keeps what it decided. I'm still the lead. Permission comes only from me, and a thread can act on one only when the board records my exact words. Risks, disputes that change the outcome, and anything irreversible come straight back to me in the thread. Once the threads are prompting each other, that's mostly where I step in, and the board leaves a record I can audit.

Subagents are still the better tool for one plan you want done now: a batch of independent tasks that report back once. That's how [`build`](../skills/build/SKILL.md), the skill that carries out a plan, uses them.

</details>

It uses more tokens with every thread you add, so I save it for work big enough to need more than one context.

## Try it

In any project, say "start companion for this project and start the threads it needs" and tell it what you want built. The thread sets up the board, proposes the roles for you to approve, and starts the other threads.

Come back whenever you like and open a thread in the same project. It reads the board and picks up where things stand, so you never have to explain it again.
