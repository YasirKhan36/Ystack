# Enabling the companion workflow

1. Resolve the models in the Reviewers table of `POLICY.md`, or the ones the user names, through the routes in the runtime rules (`references/ystack-runtime.md` in the skill folder).
2. Record each model's ID and effort on the board. Report a model that is unavailable. Do not substitute another one.
3. Mid-project, record the current state first: branches, every worktree and its uncommitted or unpushed work, open PRs, and work in progress.
4. Run [`scripts/companion-board.py --setup`](../scripts/companion-board.py) from the repository. Use the files in the directory it prints. Fill in the board with the user's goals, the roles the user names or the obvious first division, yourself as a holder, existing interfaces as contracts, and any standing permission the user gives in this thread. Start the timeline with the enabling entry and the recorded state.
5. Tell the user the workflow is on, which roles exist, and where the files live.
