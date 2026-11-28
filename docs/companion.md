# Long projects with `companion`

What the board holds, the kinds of work it supports, and when to use it instead of `build`.

Every agent thread works inside a fixed context window. In a long session, the harness eventually compacts the earlier conversation into a summary, and details drop out: why a decision was made, which approach already failed, what another file expects. A subagent has the opposite problem. It starts clean, but it only knows what its brief tells it, and it's gone after one report.

For a whole project, there's [`companion`](../skills/companion/SKILL.md). It keeps the state of the project outside any single context. The board holds the goals, roles, contracts, open messages, and current decisions. The timeline records how things got there. Any thread can read both at the start of a session, so nothing important depends on one context surviving. This turns on only when you ask for `companion` in a project. Once it's on, it supports two kinds of work:

- **Long tasks across many threads.** Split the work into roles, each with its own thread and its own paths. Every context stays small and focused on one area, rather than one thread holding the whole project until it overflows. When a thread fills up or you close it, a new thread takes over the role from the board and picks up where the last one stopped.
- **Work that spans days.** Threads aren't running most of the time. Messages wait on the board for a role, and the next thread in that role handles them when it checks in.

## `companion` or `build`?

There are two ways to split work, and they don't overlap. Inside one thread, `build` fans tasks out to helpers that report back and then finish. It runs them in parallel only when their writes don't overlap, each in its own worktree. Across threads that keep going on their own, `companion` gives each role the paths it owns and the contracts others rely on. Use `build` for one plan you want done now, and `companion` for a project with several lines of work.
