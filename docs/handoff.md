# Handing off with `handoff`

How `handoff` writes a brief a fresh agent can pick up from, so a session can end without the work losing its place.

Context windows fill up, sessions end, and sometimes you want another agent to carry on in the background. [`handoff`](../skills/handoff/SKILL.md) writes down everything the next agent needs and nothing it doesn't:

```markdown
# Handoff: <task>

Objective:
Workspace: <absolute path>, branch <name> at <sha>
Constraints: <user rules still in force>
Done and verified: <what, and the check that proved it>
Decisions: <choice and reason>
Current state: <what is half-done right now>
Next action: <the single next step>
Remaining: <unfinished work and blockers>
Artifacts: <spec, plan, issue, PR, commit, diff paths or URLs>
Suggested skills: <skills the next agent should use>
```

It's done when every path in the brief resolves and the next action is clear. "Done and verified" carries the check that proved each item, so the next agent inherits evidence, not claims. It points to specs, plans, commits, and diffs instead of copying them, and it redacts keys and personal data. The brief goes in your temp folder unless you name a path, so it never clutters the repo.

Ask for a live handoff and it also starts the next agent: through your harness's delegation, or as a Claude Code background session that you can follow with `claude agents`. You get the session ID back.

In a project where `companion` is on, the board already is the handoff, so `handoff` updates the board and the timeline instead of writing a separate brief. Use `handoff` for one-off continuations, and [`companion`](companion.md) when the work will keep changing hands.
