# Inline execution

You implement every task yourself, in plan order.

1. Check the interfaces each task consumes and produces once, before dependent tasks start.
2. For each task, read its exact text, record BASE, implement, run its focused checks, and record the result in the ledger if you keep one.
3. Run the typechecker and focused tests as you go, then the full suite and the normal entry point at the end.
4. When an independent review is requested but no reviewer can run, do a separate self-review pass over the full diff and say that it was a self-review. The requested independent review stays incomplete.
