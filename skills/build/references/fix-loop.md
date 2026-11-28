# Fix loop

1. Check each finding against the task's requirements and the code before fixing. Accept a real in-scope defect, reject a false positive with evidence, or log an optional improvement as a follow-up. Correct a severity label when the evidence says otherwise.
2. Fix inline directly, or send the fix back to the original worker. Keep the task's BASE and note the fix range.
3. Rerun the covering checks and read the output.
4. When a re-review is required, start a new review run with the task brief, open findings, your objections, the current revision, the fix range, and the check output.
5. Log each round's findings, decisions, and checks in the ledger if you keep one.

A round cap is the point to change approach or escalate, not to stop with a defect open. A material defect stays open until fixed or the user accepts it. A missing review response is not an approval. While a user decision is pending, continue the work it does not affect.
