# Installing and checks

Ystack needs Git and Python 3.11 or later. See [how each harness finds the skills](architecture.md#how-each-harness-finds-the-skills) for paths and configuration details.

## Installer options

```sh
python3 tools/install.py [--profile lean|full] [--harness NAME] [--apply]
                         [--replace-existing-skills] [--disable-overlapping-plugins]
python3 tools/install.py --rollback <record>
python3 tools/install.py --help
```

- **Preview first.** Without `--apply`, the installer lists every link, global instruction file, and plugin config it would change, plus any skipped personal skills.
- **Choose harnesses.** The installer detects harnesses by their existing configuration folders. Pass `--harness codex` or `--harness claude` to choose explicitly, or repeat `--harness` to select several. Run `--help` for the names. Use the same selection when previewing, applying, and validating. Some harnesses share a skills folder.
- **Apply.** `--apply` creates links in the selected skill locations and adds a marked `POLICY.md` pointer to the selected harnesses' global instructions where supported. Existing personal skills with matching names are skipped. To replace one or more of the conflicts shown in preview, opt in with `--replace-existing-skills`. Originals are backed up under `backups/<time>/`.
- **Roll back.** `--rollback <record>` restores the state from before that install. It stops without changing anything if an installed file was edited since.
- **Switch profiles** by running again with the other profile. Links for skills outside the new profile are removed. `full` is the default. The lean set is listed in [profiles.json](../profiles.json).
- **Using other plugins?** If Superpowers or Matt Pocock's plugins are installed too, you'll load two copies of the same skill. Preview `--disable-overlapping-plugins` and apply it to turn off existing entries in the selected Codex and Claude Code configs. The installer parses every proposed config before writing and rolls back the install if a write fails.

## Copy one skill

Use `cp -RL` so the shared runtime link comes along.

```sh
skill_root="$HOME/.agents/skills"  # use "$HOME/.claude/skills" for Claude Code
mkdir -p "$skill_root"
if [ ! -e "$skill_root/receipts" ] && [ ! -L "$skill_root/receipts" ]; then
    cp -RL skills/receipts "$skill_root/receipts"
fi
```

Workflows that link to other skills, such as `full-stop`, need the whole checkout.

## Checks

| Command | What it proves |
|---|---|
| `python3 tools/validate.py` | Frontmatter, Codex metadata, links, symlinks, script syntax, and profiles are all consistent, and the README mentions every skill. Add `--installed` to check the selected skills and parse existing Codex or Claude Code configuration. Use `--profile lean` for a lean install and repeat any `--harness` selection. |
| `python3 tools/test_install.py` | Repeat installs, profile switches, rollback, and plugin changes behave correctly in a throwaway home folder. Companion setup, the Council snapshot helper, and the pre-push check run in temporary Git repositories. |
| `python3 tools/eval_routing.py claude --single` | A model that sees only the skill descriptions picks the expected skill, or none, for each case in `tools/routing-cases.json`. Use `codex <binary>` to test GPT. This one makes model calls. |

[CI](../.github/workflows/checks.yml) runs the first two checks on Linux and macOS for every PR and push to `main`. It makes no model calls.
