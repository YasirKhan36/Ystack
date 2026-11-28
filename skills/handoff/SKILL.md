---
name: handoff
description: "Use when the user asks for a handoff: a continuation brief for another agent or session, or handing work to a background agent, in a project without an enabled companion board."
---

# Handoff

Write a continuation brief a fresh agent can resume from without this conversation, and launch it only when the user asks for a live handoff. Done when the brief exists, every path in it resolves, and the next action is clear.

**Always:** every path in the brief resolves, verified work carries the check that proved it, and secrets and personal data are redacted.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

In a project with an enabled `companion` board, the board is the handoff. Update it and the timeline instead, unless the user asks for a separate brief.

## Write the brief

Save it in the OS temp directory (`$TMPDIR`), not the workspace, unless the user names a path. If the user gave a focus, tailor the brief to it.

```markdown
# Handoff: <task>

Objective:
Workspace: <absolute path>, branch <name> at <sha>
Constraints: <user rules still in force>
Done and verified: <what, and the check that proved it>
Decisions: <choice — reason>
Current state: <what is half-done right now>
Next action: <the single next step>
Remaining: <unfinished work and blockers>
Artifacts: <spec, plan, issue, PR, commit, diff paths or URLs>
Suggested skills: <skills the next agent should use>
```

Point to specs, plans, ADRs, issues, commits, and diffs instead of copying them. Redact keys, passwords, and personal data.

## Live handoff

Only on an explicit request. Start the background agent through the runtime rules' delegation route, passing the saved brief. Create a new top-level thread only when the user asked for one. Without a delegation route, use the [CLI launch notes](references/cli-launch.md). Pass the brief from its file rather than quoting a long prompt, and give the job a descriptive name.

If no launch route works, say so and hand over the brief.

**Reply:** the brief path and its next action; for a live handoff, the returned task or session ID and how to follow it.
