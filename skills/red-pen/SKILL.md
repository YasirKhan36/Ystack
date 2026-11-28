---
name: red-pen
description: "Use when reviewing code, a branch, a PR, uncommitted work, or receiving actionable code review feedback."
---

# Red Pen

Review a change, or act on review feedback someone gave you. A review is done when every finding is in the findings contract below with a verdict; feedback is done when each item is fixed and tested or answered with evidence.

Follow [Ystack runtime rules](references/ystack-runtime.md) for delegation, pull requests, and harness tools.

Use `council` when the user asks for reviewers other than you, or for a review loop.

## Review a change

1. Pin the scope to an exact range or state and record it. `git diff BASE...HEAD` omits working-tree edits; when the request covers uncommitted work, add staged, unstaged, and untracked changes.
2. Find the requirements: the request, the linked spec or ticket, commit messages, or the existing contract. Read the repo's coding standards and the domain docs or ADRs for the area. A missing tracker does not block review.
3. Review two axes in separate passes and keep them separate in the report. **Spec:** missing, wrong, or extra behavior against the requirements. **Standards:** the repo's documented rules and real maintainability defects; [standards heuristics](references/standards.md) help when the repo is silent. A smell is a hypothesis until you show its consequence.
4. Trace each candidate through real callers and inputs before reporting it. Where the change touches them, check retries, partial failure, concurrency, compatibility, and migrations.
5. For a large or risky change, or when the user wants reviewers other than you, hand it to `council` with the pinned range and requirements.

## Findings contract

One block per finding, ordered by severity:

```
[Critical|Important|Minor] path/to/file.ts:42 (Spec|Standards)
Claim: what is wrong, in one sentence.
Evidence: the input, caller, or command output that shows it.
Fix: the smallest change that resolves it.
```

- **Critical:** security, data loss, or broken core behavior.
- **Important:** breaks requested behavior or a supported contract.
- **Minor:** a lower-impact improvement.

BAD: `Important: error handling could be improved.` GOOD:

```
Important src/search.ts:25 (Spec)
Claim: an invalid date silently returns no results.
Evidence: search("2024-13-01") returns [] with no error.
Fix: validate ISO format and throw with an example of the expected form.
```

End with a verdict: **Ready**, **Ready with fixes**, or **Not ready**, plus one sentence of reasoning and any part you could not check.

## Act on feedback

Follow [responding to feedback](references/responding-to-feedback.md): verify each item against the code, fix valid ones most severe first with a test, and push back on the rest with evidence.

**Reply:** for a review, the pinned scope, the findings in the contract, and the verdict. For feedback, each item with fixed (and the check that shows it) or declined (and why).
