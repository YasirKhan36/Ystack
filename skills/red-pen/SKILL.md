---
name: red-pen
description: "Use when reviewing code, a branch, a PR, uncommitted work, or receiving actionable code review feedback."
---

# Red Pen

Review a change, or act on review feedback someone gave you. A review is done when every finding is written in the shared format with a verdict; feedback is done when each item is fixed and tested or answered with evidence.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

Use `council` when the user asks for reviewers other than you, or for a review loop.

## Review a change

1. Pin the scope to an exact range or state and record it. `git diff BASE...HEAD` omits working-tree edits; when the request covers uncommitted work, add staged, unstaged, and untracked changes.
2. Find the requirements: the request, the linked spec or ticket, commit messages, or the existing contract. Read the repo's coding standards and the domain docs or ADRs for the area. A missing tracker does not block review.
3. Review two axes in separate passes and keep them separate in the report. **Spec:** missing, wrong, or extra behavior against the requirements. **Standards:** the repo's documented rules and real maintainability defects; [standards heuristics](references/standards.md) help when the repo is silent, and so do the [UI defaults](references/ui-defaults.md) when the diff touches web UI. A smell is a hypothesis until you show its consequence.
4. Trace each candidate through real callers and inputs before reporting it. Where the change touches them, check retries, partial failure, concurrency, compatibility, and migrations.
5. For a large or risky change, suggest `council`. Run it with the pinned range and requirements when the user or the project already asks for independent review.

## Findings

Report every finding, most severe first, in the [findings format](references/ystack-runtime.md#review-findings-and-verdicts), and end with its verdict.

BAD: `should: error handling could be improved.` GOOD:

```
F1 [should] src/search.ts:25 (spec)
Claim: an invalid date silently returns no results.
Evidence: search("2024-13-01") returns [] with no error.
Fix: validate ISO format and throw with an example of the expected form.
```

## Act on feedback

Follow [responding to feedback](references/responding-to-feedback.md): verify each item against the code, fix valid ones most severe first with a test, and push back on the rest with evidence.

**Reply:** for a review, the pinned scope, the findings, and the verdict. For feedback, each item with fixed (and the check that shows it) or declined (and why).
