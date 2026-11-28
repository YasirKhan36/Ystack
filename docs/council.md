# Independent review with `council`

How `council` gets work reviewed by models that didn't write it, and why that isn't the same as asking a subagent.

An agent that reviews its own work in the same session is mostly rereading its own reasoning. It already decided what the code was supposed to do, so it checks whether the code does that, not whether that was right. [`council`](../skills/council/SKILL.md) hands the work to reviewers who didn't write it, always on a different model from the author when your roster has one, and then makes the author answer every finding.

It runs in two modes:

- **Panel.** Every reviewer on your roster gets the same work at the same time, and none of them sees the others' reviews before giving its own. I use it before anything hard to reverse, such as a migration, auth, or a delete, where two independent reads are worth the wait.
- **Loop.** One reviewer works in rounds: it reviews, the author fixes, and it rechecks until it approves the final diff. This is the default delivery review for `full-stop` and `full-send`, so a PR never reaches you with only its author's approval.

What makes it more than "ask another model":

- **The work is frozen.** Reviewers get the same captured source tree and patch, and read only that. The GPT command-line route enforces it with a read-only sandbox, and the Claude route runs in the snapshot folder with read-only tools. For a named PR, the snapshot is pinned to that PR's actual head and base. The snapshot helper can include uncommitted work you select, and it always leaves out the private companion board. An approval counts only if the code still matches the snapshot it was given.
- **The brief is the same for everyone, and it isn't the author's opinion.** It gives the goal, what's out of scope, and the checks that ran. It doesn't say what the author thinks is fine. For a UI change, it includes before-and-after screenshots, so reviewers judge what users will see.
- **Findings come in one format.** Each one is graded blocker, should, or nit, with the claim, the evidence, and the fix. The verdict is approve or changes. `red-pen` and `companion` use the same format, so a finding means the same thing wherever it came from.
- **The author can't wave findings away.** It checks every finding against the code itself, and keeps a ledger of what it fixed, disputed, or declined, with a reason for each. If the fixes change behavior, the reviewers look again.
- **Disagreements come to you.** A finding still disputed after two replies goes to you, with each side in a couple of lines. A reviewer that can't run is reported as missing, never quietly swapped for another model.

<details>
<summary><b>Why not just ask the same model to double-check?</b></summary>

A second pass by the same model, or a subagent the author briefed, starts from the author's framing. It's told what the change is for and, usually, what the author already believes about it. So it tends to look in the same places and accept the same assumptions. Models in one study tended to rate their own output higher ([Panickssery et al., 2024](sources.md#panickssery-et-al-2024)), and models in another struggled to correct reasoning errors without outside feedback ([Huang et al., 2023](sources.md#huang-et-al-2023)). A different model family makes different mistakes, and a brief that leaves out the author's opinion lets the reviewer form its own. That matches my experience.

A same-model check is still fine for small, low-stakes changes. `red-pen` does that, and it suggests `council` for anything large or risky.

</details>

Reviews cost time and tokens, and a loop can run for several rounds. For a one-line change, skip it.
