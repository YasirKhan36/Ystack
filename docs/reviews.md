# Council

How `council` gets work reviewed by models that didn't write it, and why that isn't the same as asking a subagent.

An agent that reviews its own work in the same session is mostly rereading its own reasoning. It already decided what the code was supposed to do, so it checks whether the code does that, not whether that was right. [`council`](../skills/council/SKILL.md) hands the work to reviewers who didn't write it, by default on a different model family, and then makes the author answer every finding.

It runs in two modes:

- **Panel.** Every reviewer on your roster gets the same work at the same time, and none of them sees the others' reviews. I use it before anything hard to reverse, such as a migration, auth, or a delete, where two independent reads are worth the wait.
- **Loop.** One reviewer works in rounds: it reviews, the author fixes, and it rechecks until it approves the final diff. This is the default delivery review for `full-stop` and `full-send`, so a PR never reaches you with only its author's approval.

What makes it more than "ask another model":

- **The work is frozen.** Reviewers get the same captured source tree and patch. The snapshot helper overlays explicitly selected uncommitted paths, including relevant untracked files, on HEAD. It checks the snapshot revision again before approval.
- **The brief is the same for everyone, and it isn't the author's opinion.** It gives the goal, what's out of scope, and the checks that ran. It doesn't say what the author thinks is fine. For a UI change, it includes before-and-after screenshots, so reviewers judge what users will see.
- **Findings come in one format.** Each one is graded blocker, should, or nit, with the claim, the evidence, and the fix. The verdict is approve or changes. `red-pen` and `companion` use the same format, so a finding means the same thing wherever it came from.
- **The author can't wave findings away.** It checks every finding against the code itself, and keeps a ledger of what it fixed, disputed, or declined, with a reason for each. If the fixes change behavior, the reviewers look again.
- **Disagreements come to you.** A finding still disputed after two replies goes to you, with each side in a couple of lines. A reviewer that can't run is reported as missing, never quietly swapped for another model.

<details>
<summary><b>Why not just ask the same model to double-check?</b></summary>

A second pass by the same model, or a subagent the author briefed, starts from the author's framing. It's told what the change is for and, usually, what the author already believes about it. So it tends to look in the same places and accept the same assumptions. Models in one study tended to rate their own output higher ([Panickssery et al., 2024](sources.md#panickssery-et-al-2024)), and models in another struggled to correct reasoning errors without outside feedback ([Huang et al., 2023](sources.md#huang-et-al-2023)). A different model family makes different mistakes, and a brief that leaves out the author's opinion lets the reviewer form its own. That matches my experience. I haven't yet measured how much more Ystack's own setup catches.

A same-model check is still fine for small, low-stakes changes. `red-pen` does that, and it hands anything large or risky to `council`.

</details>

Reviews cost time and tokens, and a loop can run for several rounds. For a one-line change, skip it.


## A review ledger from Ystack

An independent GPT-6.2 Sol pass in T3 Code reviewed the 15-skill draft from a frozen copy based on commit `91af8b6`. The initial pass returned findings against that draft. The table records the author-side follow-up. The fixes are covered by local tests and have yet to receive a fresh review verdict.

| Finding | What the reviewer observed | Disposition and evidence |
|---|---|---|
| F1 · Personal skill collision | An install replaced a matching personal skill directory. Rollback restored it. | Fixed. The regression test verifies that a default install preserves the directory and an unrelated symlink. It also verifies explicit replacement and rollback. |
| F2 · Codex plugin configuration | A TOML table header with a trailing comment was accepted before install. Migration appended a duplicate table. | Fixed. The regression tests preserve the comment, parse the result, and inject a config write failure to verify rollback. |
| F3 · Companion board in Git's index | Setup returned success when an existing board file was staged. | Fixed. The regression test verifies setup refuses, preserves the index byte for byte, and leaves the board file alone. |

Run `python3 tools/test_install.py` to check those dispositions.
