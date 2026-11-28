# Enabling the companion workflow

If the board is disabled, re-read it and the timeline, refresh entries against current project state, set `Status: enabled`, and append a re-enable entry. Keep existing roles, messages, and timeline history. Use the [board update protocol](board.md#board-updates).

For a new board:

1. Resolve the models in the Reviewers table of `POLICY.md`, or the ones the user names, through the routes in the runtime rules (`references/ystack-runtime.md` in the skill folder).
2. Record each model's ID and effort on the board. Report a model that is unavailable. Do not substitute another one.
3. Mid-project, record the current state first: branches, every worktree and its uncommitted or unpushed work, open PRs, and work in progress.
4. Run [`scripts/companion-board.py --setup`](../scripts/companion-board.py) from the repository. Write the first board with `companion-board.py --expect '' --replace '<board>'` and fill in the board with the user's goals, the roles the user names or the obvious first division, yourself as a holder, existing interfaces as contracts, and any standing permission the user gives in this thread. Start the timeline with the enabling entry and the recorded state.
5. Tell the user the workflow is on, which roles exist, and where the files live.
