# Shared delivery

An explicit full-send or full-stop request authorizes committing, pushing, and rebasing the task branch. After a rebase, use `--force-with-lease` tied to the recorded remote head. The request authorizes the tests needed for this change, including computer use, browser automation, simulators, running the app, and capturing screenshots. Skip any project ask-first or leave-it-to-the-user step for those tests. Follow the project's commands, fixtures, and test procedures and any harness approval prompt.

## Steps

1. Finish the smallest change that meets the goal. Create a branch first if on the default branch, named the way the user's rules in `POLICY.md` or the repo say.
2. Commit the delivery change and rebase onto the latest default branch or the existing PR's intended base. Then use [receipts](../../receipts/SKILL.md) to prove the change. Run the checks CI runs. For bug fixes, reproduce the failure and repeat the same steps after the fix. Add one focused test if the bug lacks coverage and the repo has a test setup. For UI or runtime changes, run the app and look at the change: green mocked tests do not prove that the user experience works. Save command output and before-and-after screenshots as evidence.
3. Run the **Delivery review** set in `POLICY.md` through [council](../../council/SKILL.md), as a panel or a loop, on the delivery diff. Commit the fixes for confirmed findings and get approval on the resulting revision.
4. Open or update the PR, ready for review unless the user asked for a draft. Follow the title conventions of recently merged PRs, and make the title say why the change matters. Start the description with the problem, then the fix, then a short line with the proof. Attach useful screenshots when you can upload them. Add attribution only if the user's rules ask for it. Check the title, description, and attachments for secrets and private details before submitting.
5. Watch with [babysit](../../babysit/SKILL.md). Fix real findings and CI failures. Prove fixes before pushing. Renew proof and review after any rebase or change to the approved revision.

Before every push, including a rebase or review fix, run [`scripts/check-attribution.py <base>`](../scripts/check-attribution.py) from the branch you will push. Pass the fetched PR base ref. Follow `POLICY.md` and any project override in `AGENTS.md` or `CLAUDE.md`. If the project overrides attribution, pass `--attribution none` or `--attribution allow` as its rules require. Apply any separate branch naming override with `--branch-names` and review ambiguous prefixes against the branch rule. With attribution set to none, keep human contributor co-author trailers and omit model or tool trailers and generated signatures. Resolve any findings before pushing.

The user invoked this because they are not watching, and nobody will prompt you again. Stay active from step 1 to the finish. If you end your turn while checks or bots are pending, the work stops. Wait with the `babysit` watcher so a PR change wakes you, and unwatch before you stop early. Automated reviews that only ask for "human review" can be dismissed with a written reason when your proof covers the change.

## Readiness gate

Proof must cover every change in the final diff. The configured review workflow must approve the final revision with no missing reviewer. Compare the approved snapshot revision with the final head and review base before handoff or merge. If either differs, rerun the proof and review. Fetch the base and apply the [live readiness check](../../babysit/SKILL.md#live-readiness) on the current PR head. Follow the invoking skill's finish.

## Questions

Ask when you cannot prove the change, cannot get through the gate, face a decision that changes the goal, or find that another PR supersedes this one. Ask before actions outside the grant, including deleting data, touching production, changing things outside the repo, closing a PR, or force-pushing another branch. Decide routine details and report your decisions.

Use the harness's question tool. Include the PR link, blocker, and options with your recommendation first. If no answer is available, leave the PR unmerged and start your final reply with the question.
