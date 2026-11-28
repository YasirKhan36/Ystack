# Contributing to Ystack

Ystack is meant to be copied, forked, and changed. Most changes belong in your own fork. Open a pull request here when the change would help other people using Ystack as well.

## Fork or pull request?

| Change | Where it belongs |
|---|---|
| Your model choices, harness paths, branch or attribution rules, personal skills | Your fork (see [Make it yours](README.md#make-it-yours)) |
| A skill that misfires, gives a wrong instruction, or wastes steps | A pull request, or an issue if you are unsure of the fix |
| Broken links, installer bugs, missing harness support | A pull request |
| A new skill | An issue first, so we can agree it fills a gap no existing skill covers |

## Making a change

1. Read the [skill-writing guide](skills/write/references/writing-for-agents.md). It is the standard every skill is held to, with the checklist for a change.
2. Keep one skill or one concern per pull request. Small PRs get reviewed sooner.
3. Run the checks. They run without model calls and also run in CI on Linux and macOS:

   ```sh
   python3 tools/validate.py
   python3 tools/test_install.py
   python3 tools/test_workflow_scripts.py
   ```

4. If you changed a skill's `description`, run `python3 tools/eval_routing.py claude --single` (it uses model calls) and add a representative request to [tools/routing-cases.json](tools/routing-cases.json).
5. If you changed what a workflow does, try it on a small real task and paste what happened in the PR. A routing check shows a skill is picked; it does not show the skill works.
6. Push your topic branch to your fork and open the PR against `YasirKhan36/Ystack:main`. Fill in the evidence section so I can repeat your checks.

## What gets merged

I read every pull request and merge the ones that make Ystack better for the people using it. A PR is more likely to land when it:

- fixes a problem you can show: the request, what the agent did, and what it should have done;
- keeps the skill short and makes every added line change what the agent does;
- states a shared rule once, in `POLICY.md` or `shared/runtime.md`, instead of repeating it in each skill;
- keeps personal preferences in Your rules, not in a skill.

Changes that only suit one setup, or that add process without a clear gain, usually belong in your fork, and I'll say so.

## Reporting a problem

Use the [issue forms](https://github.com/YasirKhan36/Ystack/issues/new/choose). For a skill that misbehaved, include the harness, the request you gave, and what happened. Remove secrets, tokens, and private paths from anything you paste.

## Conduct and security

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). To report a security problem, see [SECURITY.md](SECURITY.md) rather than opening a public issue.
