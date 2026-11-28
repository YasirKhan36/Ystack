---
name: receipts
description: "Use before claiming a task is complete, a bug is fixed, checks pass, or a requested result is ready."
---

# Receipts

Back every completion claim with evidence you observed in this session, on the current code. The decisive check is the original symptom or request, run through the normal entry point the user would use.

1. Name the check that proves the claim (table below).
2. Run it fresh and in full on the current state. Earlier output counts only if nothing it covers has changed since.
3. Read the whole output and the exit code. Count failures and skips.
4. Compare the result with what the user asked for, in the form they asked for it.
5. State the claim with its evidence, or state what is still failing or unchecked.

| Claim | Requires | Not enough |
|---|---|---|
| Tests pass | Test command output: 0 failures | An earlier run, "should pass" |
| Lint or build is clean | That tool's output: 0 errors, exit 0 | A different tool passing |
| Bug fixed | The original symptom, reproduced the original way, now gone | Code changed, a narrower test passing |
| Regression test works | Seen failing without the fix and passing with it | Passing once |
| Feature or artifact done | Used through its normal entry point; content matches the request | Tests passing, the file exists |
| UI looks and works right | Seen in the running app: before-and-after screenshots or a recording of the changed screen and interaction, at the sizes and themes that matter | Tests or a build passing, reading the code |
| Agent finished | Its diff and a check you ran | Its "done" report |

If you catch yourself writing "should", "probably", or "seems to" about a result, run the check instead. Report failures that existed before your change as baseline, with the evidence, and do not call the task complete while a material defect is open.

**Reply:** the claim, the command or action that proves it, and the observed result; anything unverified is named as unverified.
