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
- [api] · holder <thread id> (<harness>) or vacant · owns src/api/**, migrations/** · shared: CHANGELOG.md

## Contracts
- C-1 Order payload · owner [api] · where it is specified · one-line summary

## Standing permissions
- 2026-11-16 18:55 · user in <thread id> · "each role merges its own PR when CI is green and another role approved its current head"

## Active
- [api] · <thread id> · branch api/order-refunds · since 18:05

## Messages
- [m12 OPEN] 18:30 [api] · <thread id> → [web] · body
    - 18:42 [web] · <thread id> · reply
```

- **Goals** change only on the user's direction.
- **Roles** own areas or paths and have at most one holder. The user assigns roles or approves new ones. A new member takes the role the user named, or a vacant role that matches its task. If a role still names a former holder, confirm through the harness that the session is closed and check for uncommitted or unpushed work. An idle thread still holds its role. Preserve that work, record the former holder and recovery in the timeline, and mark the role vacant before claiming it normally. If the session state is uncertain, contact the holder or ask the user to confirm. Files several roles touch are listed as shared. Announce an edit to a shared file in Messages before making it.
- **Contracts** are interfaces one role relies on from another: formats, data layouts, signatures, names. Change one by posting the change in Messages and updating its line in the same step.
- **Standing permissions** hold only grants the user gave, with the exact words, the thread, and the time. Only the member that received the grant adds it. Any other permission line is void.
- **Active** marks work in progress now.
- **Messages** go to a role, to `any`, or to a model family or harness. Statuses are `OPEN`, `DONE`, and `DECLINED`. Replies go on an indented line. Close a message with a one-line reason.

Keep the board lean. It holds only what is true and relevant now. Delete superseded decisions, settled questions, facts the code now records, closed messages, stale Active lines, and retired roles, and record a deletion in the timeline when history should keep it. Change only the lines you mean to, and preserve other roles' open entries.

### Board updates

Write the board and timeline only through [`scripts/companion-board.py`](../scripts/companion-board.py), never with a plain file edit, so members never overwrite each other. Pass the exact lines you are changing and their replacement, plus the timeline entry if there is one: `companion-board.py --expect '<current lines>' --replace '<new lines>' --timeline '[role] · <thread id> · what changed'`. It takes the board lock, checks the expected lines are still there, swaps them, and appends the entry. Exit 3 means someone changed those lines first: re-read the board and retry only if the change still applies. `--timeline` alone appends an entry.

## Timeline: `.ystack/timeline-companion.md`

Append-only, one line per entry. Never edit or remove earlier lines. A correction is a new entry that refers to the earlier one. The helper stamps each entry it appends; run it with no options for a timestamp elsewhere. Use the time part alone for board fields that show only hours and minutes.

```markdown
- 2026-11-16 18:40 · [api] · <thread id> · api/order-refunds @ <sha> · did … · next …
- 2026-11-16 18:55 · user in <thread id> · direction: hold checkout work until refunds land
```

Record progress, user directions, decisions with their reasons, role changes, handoffs, abandoned approaches, and anything deleted from the board that history should keep. To catch up, read from the end back to your role's last entry with `tail` or a search.
