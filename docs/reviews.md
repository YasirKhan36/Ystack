# Reviews from outside the author's context

How `council` gets work reviewed by models that didn't write it, and why that isn't the same as asking a subagent.

[`council`](../skills/council/SKILL.md) first freezes what's being reviewed: a commit SHA, or the exact list of changed files. Then it starts one reviewer per row of your roster, all with the same self-contained brief. The brief gives the goal, what's out of scope, and which checks ran, and it says the reviewer may only read. Each reviewer replies in a fixed format: a verdict, and numbered findings with a file location, each marked blocker, should, or nit. The author's thread then checks every finding against the files itself, and keeps a ledger of what it fixed, disputed, or declined, with reasons. If the fixes changed anything that matters, each reviewer gets a fresh review of the new revision. A finding still disputed after two replies goes to you, with both sides in a few lines.

In loop mode it's the same idea with one reviewer, run in rounds. The first round reviews everything, and later rounds look only at changed code and open findings. It stops after three rounds, five for security, data, or concurrency problems, or as soon as the final diff is approved.

**Why not just a subagent?** Subagents are good, and Ystack uses them for bulk and parallel work. I just don't rely on them for a second opinion, or as memory for a project that runs longer than one session.

| | A typical subagent | Ystack |
|---|---|---|
| **Who reviews** | Usually the same model as the author, so it's likely to share the author's blind spots. | The reviewers on your roster, by default from another model family. |
| **What it's told** | The parent writes the brief, so the reviewer starts from the author's framing of the problem. | `council` gives every reviewer the same fixed brief and revision. It names the goal and the checks that ran, but not the answer, and reviewers don't see each other's work. |
| **How long it lasts** | It ends with its task and reports back once. | `companion` keeps roles, contracts, decisions, and messages across threads and days. |
| **What counts as done** | Whatever it reports, unless the parent checks. | Helpers return evidence, and the thread that asked checks it against the code before acting on it. |

You can get much of this from subagents if you write careful briefs and check their work yourself. Ystack writes those habits down so you don't have to rebuild them every session. For a quick, low-stakes review, a same-model subagent is often fine.
