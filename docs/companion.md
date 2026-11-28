# Long projects with `companion`

What the board holds, the kinds of work it supports, and when to use it instead of `build`.

Every agent thread works inside a fixed context window. In a long session, the harness eventually compacts the earlier conversation into a summary, and details drop out: why a decision was made, which approach already failed, what another file expects. A subagent has the opposite problem. It starts clean, but it only knows what its brief tells it, and it's gone after one report.

For a whole project, there's [`companion`](../skills/companion/SKILL.md). It keeps the state of the project outside any single context. The board holds the goals, roles, contracts, open messages, and current decisions. The timeline records how things got there. Any thread can read both at the start of a session, so nothing important depends on one context surviving. This turns on only when you ask for `companion` in a project. Once it's on, it supports two kinds of work:

- **Long tasks across many threads.** Split the work into roles, each with its own thread and its own paths. Every context stays small and focused on one area, rather than one thread holding the whole project until it overflows. When a thread fills up or you close it, a new thread takes over the role from the board and picks up where the last one stopped.
- **Work that spans days.** Threads aren't running most of the time. Messages wait on the board for a role, and the next thread in that role handles them when it checks in.

## `companion` or `build`?

There are two ways to split work, and they don't overlap. Inside one thread, `build` fans tasks out to helpers that report back and then finish. It runs them in parallel only when their writes don't overlap, each in its own worktree. Across threads that keep going on their own, `companion` gives each role the paths it owns and the contracts others rely on. Use `build` for one plan you want done now, and `companion` for a project with several lines of work.

## How I use it

The name `companion` only tells half the story. It sounds like one partner, but it scales to however many threads the work needs. Every thread you start in the project joins one group, holds a role, and works from a shared board of goals, contracts, and messages. 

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


## Try a handoff across sessions

Use a throwaway Git project to see what a replacement thread can recover. Give the first thread a role, have it record one decision with its reason and one unfinished task on the board, then close the session. Open a new thread in the same project and ask it to pick up the role. A successful handoff names the decision, preserves its reason, and continues the unfinished task without asking you to reconstruct the first conversation.

The setup tests exercise the shared board from both the main checkout and a linked worktree. They verify that a second setup preserves the entries, keeps the board private, and refuses files already in Git's index. The exercise above checks the separate question of whether your model and harness actually use those entries.
