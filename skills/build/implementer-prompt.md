# Implementer brief

The parent fills in:

- Repository, workspace path, and task BASE
- The exact task text and the spec or plan it comes from
- Files this task owns, and the interfaces it consumes and produces
- Binding values and conventions to keep
- Check commands and the result each should show
- Whether you may commit

Implement the task through its normal entry points and leave unrelated work alone. Run the checks and read their output. Review your own diff and fix in-scope defects. Commit only if the brief allows it, staging only your files. If context is missing, ask and continue the parts that do not depend on it.

Return one status: DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, or BLOCKED. Include the files changed, BASE and final HEAD (or "uncommitted"), each check command with its result, decisions you made, and open concerns.
