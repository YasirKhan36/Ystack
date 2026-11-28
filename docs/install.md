# Installing and checks

Ystack needs Git and Python 3.11 or later. See [how each harness finds the skills](architecture.md#how-each-harness-finds-the-skills) for paths and configuration details.

## Installer options

```sh
python3 tools/install.py [--profile lean|full] [--apply] [--disable-overlapping-plugins]
python3 tools/install.py --rollback <record>
python3 tools/install.py --help
```

- **Preview first.** Without `--apply`, the installer prints every link and config file it would change and touches nothing.
- **Apply.** `--apply` links each selected skill folder into the skills folder of every harness it finds. It also adds a short, clearly marked pointer to `POLICY.md` in their global instructions. Every changed file is backed up under `backups/<time>/`.
- **Roll back.** `--rollback <record>` restores the state from before that install. It stops without changing anything if an installed file was edited since.
- **Switch profiles** by running again with the other profile. Links for skills outside the new profile are removed. `full` is the default. The lean set is listed in [profiles.json](../profiles.json).
- **Using other plugins?** If Superpowers or Matt Pocock's plugins are installed too, you'll load two copies of the same skill. Preview `--disable-overlapping-plugins` and apply it to turn their entries off in Codex and Claude Code.

## Copy one skill

Use `cp -RL` so the shared runtime link comes along.

```sh
cp -RL skills/receipts ~/.agents/skills/   # ~/.claude/skills/ for Claude Code
```

Workflows that link to other skills, such as `full-stop`, need the whole checkout.

## Checks

| Command | What it proves |
|---|---|
| `python3 tools/validate.py` | Frontmatter, Codex metadata, links, symlinks, script syntax, and profiles are all consistent, and the README mentions every skill. Add `--installed` to check a full install, or `--installed --profile lean` for a lean install. |
| `python3 tools/test_install.py` | Repeat installs, profile switches, rollback, and plugin changes behave correctly in a throwaway home folder. Companion setup and the pre-push check run in temporary Git repositories. |
| `python3 tools/eval_routing.py claude --single` | A model that sees only the skill descriptions picks the expected skill, or none, for each case in `tools/routing-cases.json`. Use `codex <binary>` to test GPT. This one makes model calls. |

[CI](../.github/workflows/checks.yml) runs the first two checks on Linux and macOS for every PR and push to `main`. It makes no model calls.
