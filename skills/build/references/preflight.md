# Pre-flight scan

Run once, before Task 1. Look for tasks that contradict each other or the plan's global constraints, and for anything the plan mandates that review would flag as a defect (a test that asserts nothing, a copied logic block).

The output is a table, not a verdict:

- one row for every pair of tasks that share a file or interface: the two tasks, what one produces against what the other consumes, and what you found;
- one row for every task: whether its own text agrees with itself (the tests it specifies against the code it specifies, the files it creates against the files it later edits).

"The scan is clean" without those rows is not a scan. Write the table to the ledger, or into your reply if you keep no ledger. Rule on each conflict before starting (the spec is binding; the plan is its argument) and record the ruling beside its row. Review catches conflicts that only show up during implementation.
