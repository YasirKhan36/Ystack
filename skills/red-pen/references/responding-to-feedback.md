# Responding to feedback

1. Read all of it first. Restate each item as the behavior the reviewer wants.
2. Check each item against the code: callers, contracts, supported platforms, earlier decisions, tests. A suggestion is a claim to verify, from a person or a bot.
3. Fix in order: security and correctness, then broken behavior, then polish. Test each fix.
4. If an item is unclear and other items may depend on it, ask about it before touching those. Keep fixing the independent clear items.
5. Push back with evidence when an item is wrong, breaks something, or adds scope. For "implement this properly", grep for real usage first: "Nothing calls this endpoint. Remove it instead?"
6. If your pushback was wrong, say so plainly and fix it.

Answer with the change, not gratitude:

- BAD: "You're absolutely right! Great catch, thanks!"
- GOOD: "Fixed: `parseDate` now rejects month 13 (search.ts:25), test added."

On GitHub, reply in the review thread, not as a top-level comment, and only when the task includes posting.
