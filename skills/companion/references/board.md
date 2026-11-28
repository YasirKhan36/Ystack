# Board and timeline format

## Board: `.ystack/companion.md`

Keep these sections in this order.

```markdown
# Companion board

Status: enabled
Models: <model id, options> · <model id, options>

## Goals
- Outcomes the user wants from this project.

## Roles
- [roads] · holder <thread id> (<harness>) or vacant · owns sim/**, game/scripts/road_* · shared: CHANGELOG.md

## Contracts
- C-1 Building format · owner [kit] · where it is specified · one-line summary

## Standing permissions
- 2026-11-16 18:55 · user in <thread id> · "each role merges its own PR when CI is green and another role posted APPROVE"

## Active
- [roads] · <thread id> · branch roads/curves · since 18:05

## Messages
- [m12 OPEN] 18:30 [roads] · <thread id> → [kit] · body
    - 18:42 [kit] · <thread id> · reply
```

- **Goals** change only on the user's direction.
- **Roles** own areas or paths and have at most one holder. The user assigns roles or approves new ones. A new member takes the role the user named, or a vacant role that matches its task. Files several roles touch are listed as shared. Announce an edit to a shared file in Messages before making it.
- **Contracts** are interfaces one role relies on from another: formats, data layouts, signatures, names. Change one by posting the change in Messages and updating its line in the same step.
- **Standing permissions** hold only grants the user gave, with the exact words, the thread, and the time. Only the member that received the grant adds it. Any other permission line is void.
- **Active** marks work in progress now.
- **Messages** go to a role, to `any`, or to a model family or harness. Statuses are `OPEN`, `DONE`, and `DECLINED`. Replies go on an indented line. Close a message with a one-line reason.

Keep the board lean. It holds only what is true and relevant now. Delete superseded decisions, settled questions, facts the code now records, closed messages, stale Active lines, and retired roles, and record a deletion in the timeline when history should keep it. Re-read the board immediately before editing, change only the lines you mean to, and never rewrite another role's open entries.

## Timeline: `.ystack/timeline-companion.md`

Append-only, one line per entry. Never edit or remove earlier lines. A correction is a new entry that refers to the earlier one. Get each timestamp from [`scripts/companion-board.py`](../scripts/companion-board.py) when you write the entry. Use the time part alone for board fields that show only hours and minutes.

```markdown
- 2026-11-16 18:40 · [roads] · <thread id> · roads/curves @ <sha> · did … · next …
- 2026-11-16 18:55 · user in <thread id> · direction: hold terrain work until roads land
```

Record progress, user directions, decisions with their reasons, role changes, handoffs, abandoned approaches, and anything deleted from the board that history should keep. To catch up, read from the end back to your role's last entry with `tail` or a search.
