# Final review

1. Compare the whole result with the user's request, the spec, and the binding constraints.
2. Run the full suite and exercise the change through its normal entry point. Record each command, its result, the revision checked, and any failure that existed before the work began.
3. When an independent review is required, give the reviewer the requirements, the full diff (all task commits plus working-tree changes), ledger decisions, check output, and open findings, using the shared findings format from the runtime rules. A completed `council` review of the same scope counts.
4. Fix verified findings with the [fix loop](fix-loop.md) and recheck the affected behavior.
5. Keep the ledger until its decisions and findings are in the final report. Delete only scratch files this work created.
