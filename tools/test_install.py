"""Check installation, rollback, and workflow scripts in temporary directories."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("ystack_install", Path(__file__).with_name("install.py"))
INSTALLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALLER)


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root = self.base / "Ystack"
        self.user_home = self.base / "user"
        for name in ["write", "build"]:
            path = self.root / "skills" / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text("---\nname: " + name + "\ndescription: Example skill\n---\n")
        (self.root / "profiles.json").write_text('{"lean": ["write"]}')
        codex = self.user_home / ".codex"
        (codex / "skills").mkdir(parents=True)
        self.config = codex / "config.toml"
        self.original_config = (
            'model = "gpt-6.1-sol"\n'
            '[ plugins . "superpowers@openai-curated-remote" ] # installed plugin\n'
            'enabled = true # keep this comment\n'
            '[features]\nexample = true\n'
        )
        self.config.write_text(self.original_config)
        claude = self.user_home / ".claude"
        claude.mkdir()
        self.claude_settings = claude / "settings.json"
        self.original_claude_settings = '{"theme":"dark","enabledPlugins":{"superpowers@market":true,"other@market":true}}'
        self.claude_settings.write_text(self.original_claude_settings)
        self.scope = patch.multiple(INSTALLER, ROOT=self.root, USER_HOME=self.user_home)
        self.scope.start()
        self.quiet = contextlib.redirect_stdout(io.StringIO())
        self.quiet.__enter__()

    def tearDown(self):
        self.quiet.__exit__(None, None, None)
        self.scope.stop()
        self.temporary.cleanup()

    def test_writing_upgrade_removes_retired_links_and_preserves_personal_skill(self):
        for folder, name in [(".agents", "human"), (".claude", "cold-read"), (".codex", "human")]:
            directory = self.user_home / folder / "skills"
            directory.mkdir(parents=True, exist_ok=True)
            (directory / name).symlink_to(self.root / "skills" / name)
        personal = self.user_home / ".agents/skills/cold-read"
        personal.mkdir()
        (personal / "SKILL.md").write_text("Personal skill")

        INSTALLER.install(True, profile="lean")

        self.assertEqual((personal / "SKILL.md").read_text(), "Personal skill")
        self.assertFalse((self.user_home / ".claude/skills/cold-read").is_symlink())
        for folder in [".agents", ".codex"]:
            self.assertFalse((self.user_home / folder / "skills/human").is_symlink())
        for folder in [".agents", ".claude"]:
            self.assertEqual(
                (self.user_home / folder / "skills/write").resolve(),
                (self.root / "skills/write").resolve(),
            )
        self.assertFalse((self.user_home / ".codex/skills/write").is_symlink())

    def test_install_is_idempotent_and_rollback_restores_originals(self):
        INSTALLER.install(True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        for folder in [".agents", ".claude"]:
            for name in ["write", "build"]:
                self.assertEqual((self.user_home / folder / "skills" / name).resolve(), (self.root / "skills" / name).resolve())
        policy = self.root / "POLICY.md"
        self.assertIn(f"Read {policy}", (self.user_home / ".codex/AGENTS.md").read_text())
        self.assertIn(f"@{policy}", (self.user_home / ".claude/CLAUDE.md").read_text())
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), self.original_claude_settings)
        INSTALLER.install(True)
        self.assertEqual(json.loads((self.root / "installation.json").read_text())["record"], str(record))
        INSTALLER.rollback(record)
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertFalse((self.user_home / ".agents/skills/write").exists())
        self.assertFalse((self.user_home / ".codex/AGENTS.md").exists())
        self.assertFalse((self.user_home / ".claude/CLAUDE.md").exists())

    def test_personal_skill_collisions_are_skipped_unless_explicitly_replaced(self):
        path = self.user_home / ".agents/skills/write"
        path.mkdir(parents=True)
        (path / "SKILL.md").write_bytes(b"Personal skill\r\n")
        other = self.user_home / ".agents/skills/build"
        other.symlink_to(self.base / "unrelated")
        with contextlib.redirect_stdout(io.StringIO()) as preview:
            INSTALLER.install(False)
        self.assertIn(f"skipped: existing personal skill {path}", preview.getvalue())
        self.assertIn(f"skipped: existing personal skill {other}", preview.getvalue())
        INSTALLER.install(True)
        self.assertEqual((path / "SKILL.md").read_bytes(), b"Personal skill\r\n")
        self.assertEqual(other.readlink(), self.base / "unrelated")
        with contextlib.redirect_stdout(io.StringIO()) as preview:
            INSTALLER.install(False, replace_existing_skills=True)
        self.assertIn(f"replace existing skill with link {path}", preview.getvalue())
        INSTALLER.install(True, replace_existing_skills=True)
        self.assertTrue(path.is_symlink())
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        INSTALLER.rollback(record)
        self.assertEqual((path / "SKILL.md").read_bytes(), b"Personal skill\r\n")
        self.assertEqual(other.readlink(), self.base / "unrelated")

    def test_opt_in_plugin_changes_are_previewed_and_reversible(self):
        with contextlib.redirect_stdout(io.StringIO()) as default_preview:
            INSTALLER.install(False)
        self.assertNotIn(str(self.config), default_preview.getvalue())
        self.assertNotIn(str(self.claude_settings), default_preview.getvalue())

        with contextlib.redirect_stdout(io.StringIO()) as preview:
            INSTALLER.install(False, disable_overlapping_plugins=True)
        for path in (self.config, self.claude_settings):
            self.assertIn(f"disable overlapping Superpowers and Matt Pocock plugins in {path}", preview.getvalue())
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), self.original_claude_settings)

        INSTALLER.install(True, disable_overlapping_plugins=True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        data = tomllib.loads(self.config.read_text())
        self.assertFalse(data["plugins"]["superpowers@openai-curated-remote"]["enabled"])
        self.assertNotIn("mattpocock-skills@openai-curated-remote", data["plugins"])
        self.assertIn("enabled = false # keep this comment", self.config.read_text())
        self.assertTrue(data["features"]["example"])
        settings = json.loads(self.claude_settings.read_text())
        self.assertFalse(settings["enabledPlugins"]["superpowers@market"])
        self.assertTrue(settings["enabledPlugins"]["other@market"])
        INSTALLER.install(True, disable_overlapping_plugins=True)
        self.assertEqual(json.loads((self.root / "installation.json").read_text())["record"], str(record))
        INSTALLER.rollback(record)
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), self.original_claude_settings)

    def test_invalid_plugin_configuration_leaves_both_harnesses_untouched(self):
        self.claude_settings.write_text("{invalid")
        with self.assertRaisesRegex(SystemExit, "settings.json"):
            INSTALLER.install(True, disable_overlapping_plugins=True)
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), "{invalid")
        self.assertFalse((self.user_home / ".agents").exists())

    def test_config_write_failure_rolls_back_both_harnesses_and_skill_links(self):
        original_replace = Path.replace

        def fail_on_codex(path, target):
            if target == self.config:
                raise OSError("Injected Codex config write failure")
            return original_replace(path, target)

        with patch.object(Path, "replace", fail_on_codex):
            with self.assertRaisesRegex(OSError, "Injected Codex config write failure"):
                INSTALLER.install(True, disable_overlapping_plugins=True)
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), self.original_claude_settings)
        self.assertFalse((self.user_home / ".agents/skills/write").exists())
        self.assertFalse((self.user_home / ".codex/AGENTS.md").exists())

    def test_explicit_harness_limits_install_and_handles_fresh_home(self):
        self.user_home = self.base / "fresh"
        with patch.object(INSTALLER, "USER_HOME", self.user_home):
            with self.assertRaisesRegex(SystemExit, "No harness"):
                INSTALLER.install(True)
            INSTALLER.install(True, harnesses=["gemini"])
        self.assertTrue((self.user_home / ".agents/skills/write").is_symlink())
        self.assertIn("POLICY.md", (self.user_home / ".gemini/GEMINI.md").read_text())
        self.assertFalse((self.user_home / ".codex").exists())
        self.assertFalse((self.user_home / ".claude").exists())

    def test_pointer_written_only_for_present_harnesses(self):
        (self.user_home / ".gemini").mkdir()
        INSTALLER.install(True)
        self.assertIn("POLICY.md", (self.user_home / ".gemini/GEMINI.md").read_text())
        self.assertFalse((self.user_home / ".config/opencode/AGENTS.md").exists())
        self.assertFalse((self.user_home / ".pi").exists())
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        INSTALLER.rollback(record)
        self.assertFalse((self.user_home / ".gemini/GEMINI.md").exists())

    def test_removed_skill_links_are_pruned_and_restored(self):
        stale = self.user_home / ".claude/skills/retired"
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.symlink_to(self.root / "skills" / "retired")
        relative = self.user_home / ".agents/skills/retired-too"
        relative.parent.mkdir(parents=True, exist_ok=True)
        relative.symlink_to(os.path.relpath(self.root / "skills" / "retired-too", relative.parent))
        moved = self.user_home / ".agents/skills/write"
        moved.symlink_to(self.root / "skills" / "retired")
        unrelated = self.user_home / ".claude/skills/elsewhere"
        unrelated.symlink_to(self.base / "other" / "elsewhere")
        retired_legacy = self.user_home / ".codex/skills/make-notes"
        retired_legacy.symlink_to(self.root / "skills/make-notes")
        INSTALLER.install(True)
        self.assertFalse(stale.is_symlink())
        self.assertFalse(relative.is_symlink())
        self.assertEqual(moved.resolve(), (self.root / "skills" / "write").resolve())
        self.assertTrue(unrelated.is_symlink())
        self.assertFalse(retired_legacy.is_symlink())
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        INSTALLER.rollback(record)
        self.assertTrue(stale.is_symlink())
        self.assertTrue(retired_legacy.is_symlink())

    def test_lean_profile_prunes_only_this_checkouts_standard_links(self):
        INSTALLER.install(True)
        agents = self.user_home / ".agents/skills"
        claude = self.user_home / ".claude/skills"
        (agents / "my-alias").symlink_to(self.root / "skills/build")
        (claude / "other").symlink_to(self.base / "other-checkout/skills/other")

        with contextlib.redirect_stdout(io.StringIO()) as preview:
            INSTALLER.install(False, profile="lean")
        self.assertIn(f"unlink {agents / 'build'}", preview.getvalue())
        self.assertTrue((agents / "build").is_symlink())

        INSTALLER.install(True, profile="lean")
        for folder in (agents, claude):
            self.assertTrue((folder / "write").is_symlink())
            self.assertFalse((folder / "build").is_symlink())
        self.assertTrue((agents / "my-alias").is_symlink())
        self.assertTrue((claude / "other").is_symlink())
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        INSTALLER.install(True, profile="lean")
        self.assertEqual(json.loads((self.root / "installation.json").read_text())["record"], str(record))
        INSTALLER.rollback(record)
        for folder in (agents, claude):
            self.assertTrue((folder / "build").is_symlink())

    def test_rollback_refuses_later_user_edits_before_restoring_anything(self):
        INSTALLER.install(True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        instructions = self.user_home / ".codex/AGENTS.md"
        instructions.write_text(instructions.read_text() + "\n# User changed this later\n")
        with self.assertRaises(SystemExit):
            INSTALLER.rollback(record)
        self.assertTrue((self.user_home / ".claude/skills/write").is_symlink())
        self.assertIn("User changed this later", instructions.read_text())

    def test_rollback_refuses_missing_backup_before_restoring_anything(self):
        INSTALLER.install(True, disable_overlapping_plugins=True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        changes = json.loads(record.read_text())["changes"]
        backup = Path(next(entry["backup"] for entry in changes if entry["path"] == str(self.config)))
        installed_config = self.config.read_bytes()
        installed_settings = self.claude_settings.read_bytes()
        installed_skill = self.user_home / ".agents/skills/write"
        installed_target = installed_skill.readlink()
        backup.unlink()

        with self.assertRaisesRegex(SystemExit, r"Missing rollback backup") as raised:
            INSTALLER.rollback(record)

        self.assertIn(str(backup), str(raised.exception))
        self.assertEqual(self.config.read_bytes(), installed_config)
        self.assertEqual(self.claude_settings.read_bytes(), installed_settings)
        self.assertEqual(installed_skill.readlink(), installed_target)

    def test_rollback_copy_failure_preserves_live_files(self):
        INSTALLER.install(True, disable_overlapping_plugins=True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        installed_config = self.config.read_bytes()
        installed_settings = self.claude_settings.read_bytes()

        def fail_copy(source, destination):
            destination.write_bytes(b"partial copy")
            raise OSError("Injected backup copy failure")

        with patch.object(shutil, "copy2", fail_copy):
            with self.assertRaisesRegex(OSError, "Injected backup copy failure"):
                INSTALLER.rollback(record)

        self.assertEqual(self.config.read_bytes(), installed_config)
        self.assertEqual(self.claude_settings.read_bytes(), installed_settings)

    def test_partial_failure_restores_existing_personal_files(self):
        personal = self.user_home / ".agents/skills/write"
        personal.mkdir(parents=True)
        (personal / "SKILL.md").write_text("Original personal content")
        real_symlink = Path.symlink_to

        def failing_symlink(path, target, *arguments, **keywords):
            if path == self.user_home / ".claude/skills/build":
                raise OSError("Injected failure")
            return real_symlink(path, target, *arguments, **keywords)

        with patch.object(Path, "symlink_to", failing_symlink):
            with self.assertRaises(OSError):
                INSTALLER.install(True, replace_existing_skills=True)
        self.assertEqual((personal / "SKILL.md").read_text(), "Original personal content")
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertFalse((self.user_home / ".claude/skills/write").exists())

    def test_pointer_write_failure_rolls_back_and_preserves_old_pointer(self):
        pointer = self.root / "installation.json"
        pointer.write_text('{"record":"previous"}\n')
        original_replace = Path.replace

        def fail_on_pointer(path, target):
            if target == pointer:
                raise OSError("Injected installation pointer write failure")
            return original_replace(path, target)

        original_write = Path.write_text

        def fail_on_direct_write(path, *args, **kwargs):
            if path == pointer:
                raise OSError("Injected installation pointer write failure")
            return original_write(path, *args, **kwargs)

        with patch.object(Path, "replace", fail_on_pointer), patch.object(Path, "write_text", fail_on_direct_write):
            with self.assertRaisesRegex(OSError, "Injected installation pointer write failure"):
                INSTALLER.install(True, disable_overlapping_plugins=True)
        self.assertEqual(pointer.read_text(), '{"record":"previous"}\n')
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), self.original_claude_settings)
        self.assertFalse((self.user_home / ".agents/skills/write").exists())
        self.assertFalse((self.user_home / ".codex/AGENTS.md").exists())

    def test_install_and_rollback_preserve_config_symlinks(self):
        instructions = self.user_home / ".codex/AGENTS.md"
        originals = {
            self.config: self.original_config,
            self.claude_settings: self.original_claude_settings,
            instructions: "My own instructions\n",
        }
        targets = {}
        for config, original in originals.items():
            config.unlink(missing_ok=True)
            target = self.base / config.name
            target.write_text(original)
            link = Path(os.path.relpath(target, config.parent))
            config.symlink_to(link)
            targets[config] = (target, link)

        INSTALLER.install(True, disable_overlapping_plugins=True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        for config, (target, link) in targets.items():
            self.assertEqual(config.readlink(), link)
            self.assertNotEqual(target.read_text(), originals[config])
        INSTALLER.rollback(record)
        for config, (target, link) in targets.items():
            self.assertEqual(config.readlink(), link)
            self.assertEqual(target.read_text(), originals[config])

    def test_opt_in_edits_inline_and_dotted_toml_without_reformatting(self):
        superpowers = '"superpowers@openai-curated-remote"'
        writing = '"mattpocock-skills@openai-curated-remote"'
        for original, disabled in (
            (f'plugins = {{ {superpowers} = {{ enabled = true }}, {writing} = {{}} }} # keep\n',
             f'plugins = {{ {superpowers} = {{ enabled = false }}, {writing} = {{enabled = false}} }} # keep\n'),
            (f'plugins.{superpowers}.enabled = true # keep\nplugins.{writing}.label = "keep"\n',
             f'plugins.{superpowers}.enabled = false # keep\nplugins.{writing}.enabled = false\nplugins.{writing}.label = "keep"\n'),
            (f'[plugins]\n{superpowers}.enabled = true # keep\n',
             f'[plugins]\n{superpowers}.enabled = false # keep\n'),
        ):
            with self.subTest(original=original):
                self.config.write_text(original)
                INSTALLER.install(True, disable_overlapping_plugins=True)
                self.assertEqual(self.config.read_text(), disabled)
                record = Path(json.loads((self.root / "installation.json").read_text())["record"])
                INSTALLER.rollback(record)
                self.assertEqual(self.config.read_text(), original)

    def test_truncated_pointer_is_reported_before_install_writes(self):
        instructions = self.user_home / ".codex/AGENTS.md"
        original = "Keep personal content\n" + INSTALLER.MARKER_START + "\n"
        instructions.write_text(original)
        with self.assertRaisesRegex(SystemExit, r"AGENTS.md: invalid Ystack managed block"):
            INSTALLER.install(True, disable_overlapping_plugins=True)
        self.assertEqual(instructions.read_text(), original)
        self.assertFalse((self.user_home / ".agents").exists())
        self.assertEqual(self.config.read_text(), self.original_config)

    def test_shared_dotfile_symlink_coalesces_identical_writes_and_rejects_conflicts(self):
        shared = self.base / "shared-AGENTS.md"
        shared.write_text("# Personal rules\n")
        (self.user_home / ".pi/agent").mkdir(parents=True)
        (self.user_home / ".codex/AGENTS.md").symlink_to(shared)
        (self.user_home / ".pi/agent/AGENTS.md").symlink_to(shared)

        INSTALLER.install(True, harnesses=["codex", "pi"])
        self.assertEqual(shared.read_text().count(INSTALLER.MARKER_START), 1)

        # Conflicting payloads (Claude @policy vs Codex) targeting the same file must fail preflight.
        (self.user_home / ".claude/CLAUDE.md").symlink_to(shared)
        with self.assertRaisesRegex(SystemExit, "conflicting content"):
            INSTALLER.install(True, harnesses=["codex", "claude"])

    def test_dangling_instruction_symlink_reports_clear_error(self):
        (self.user_home / ".codex/AGENTS.md").symlink_to(self.base / "missing.md")
        with self.assertRaisesRegex(SystemExit, "dangling symlink"):
            INSTALLER.install(True, harnesses=["codex"])

    def test_uninstall_preserves_user_edits_and_refuses_edited_managed_block(self):
        instructions = self.user_home / ".codex/AGENTS.md"
        instructions.write_text("# Keep my header\n")
        INSTALLER.install(True, harnesses=["codex"])
        instructions.write_text(instructions.read_text() + "\n# Added after install\n")

        # Preview leaves everything untouched.
        with contextlib.redirect_stdout(io.StringIO()) as preview:
            INSTALLER.uninstall(False, harnesses=["codex"])
        self.assertIn("remove managed pointer", preview.getvalue())
        self.assertTrue((self.user_home / ".agents/skills/write").is_symlink())

        # Apply strips only the managed block and checkout-owned links, keeping user edits.
        INSTALLER.uninstall(True, harnesses=["codex"])
        self.assertFalse((self.user_home / ".agents/skills/write").exists())
        self.assertEqual(instructions.read_text(), "# Keep my header\n\n# Added after install\n")
        self.assertEqual(self.config.read_text(), self.original_config)

        # If the user hand-edited inside the managed block, uninstall refuses cleanly.
        INSTALLER.install(True, harnesses=["codex"])
        instructions.write_text(instructions.read_text().replace("shared skill collection", "custom edited block"))
        with self.assertRaisesRegex(SystemExit, "managed block was edited"):
            INSTALLER.uninstall(True, harnesses=["codex"])
        self.assertTrue((self.user_home / ".agents/skills/write").is_symlink())

    def test_custom_profile_names_supported_from_profiles_json(self):
        (self.root / "profiles.json").write_text('{"lean": ["write"], "tiny": ["build"]}')
        self.assertEqual(INSTALLER.available_profiles(self.root), ("full", "lean", "tiny"))
        INSTALLER.install(True, profile="tiny", harnesses=["codex"])
        self.assertTrue((self.user_home / ".agents/skills/build").is_symlink())
        self.assertFalse((self.user_home / ".agents/skills/write").exists())


class WorkflowScriptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repo = self.root / "main worktree"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test Author")
        self.git("config", "user.email", "author@example.com")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", str(self.root / "no-hooks"))
        self.git("commit", "--allow-empty", "-m", "Base", "-m", "Generated with a tool")
        self.scripts = Path(__file__).resolve().parents[1] / "skills"
        self.companion = self.scripts / "companion/scripts/companion-board.py"
        self.attribution = self.scripts / "full-send/scripts/check-attribution.py"
        self.review = self.scripts / "council/scripts/review-snapshot.py"

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args], cwd=cwd or self.repo, capture_output=True, text=True, check=True,
        ).stdout.strip()

    def run_script(self, script, *args, cwd=None):
        return subprocess.run(
            [script, *args], cwd=cwd or self.repo, capture_output=True, text=True,
        )

    def test_companion_timestamp_matches_date(self):
        def date():
            return subprocess.check_output(["date", "+%Y-%m-%d %H:%M %z"], text=True)

        before = date()
        result = self.run_script(self.companion)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(result.stdout, (before, date()))
        self.assertFalse((self.repo / ".ystack").exists())

    def test_companion_update_swaps_exact_lines_and_appends_timeline(self):
        self.assertEqual(self.run_script(self.companion, "--setup").returncode, 0)
        board = self.repo / ".ystack/companion.md"
        timeline = self.repo / ".ystack/timeline-companion.md"
        result = self.run_script(self.companion, "--expect", "", "--replace", "## Roles\n- [api] · vacant\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_script(
            self.companion, "--expect", "- [api] · vacant", "--replace", "- [api] · holder t1",
            "--timeline", "[api] · t1 · took the role",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(board.read_text(), "## Roles\n- [api] · holder t1\n")
        self.assertEqual(board.stat().st_mode & 0o777, 0o600)
        self.assertRegex(timeline.read_text(), r"^- \d{4}-\d\d-\d\d \d\d:\d\d [+-]\d{4} · \[api\] · t1 · took the role\n$")
        stale = self.run_script(self.companion, "--expect", "- [api] · vacant", "--replace", "- [api] · holder t2")
        self.assertEqual(stale.returncode, 3)
        self.assertEqual(board.read_text(), "## Roles\n- [api] · holder t1\n")
        self.assertEqual(self.git("status", "--porcelain", "--ignored"), "!! .ystack/")

        # Multiline timeline entries must fail before mutating the board.
        multiline = self.run_script(
            self.companion, "--expect", "- [api] · holder t1", "--replace", "- [api] · holder t2",
            "--timeline", "line one\nline two",
        )
        self.assertEqual(multiline.returncode, 1)
        self.assertIn("single line", multiline.stderr)
        self.assertEqual(board.read_text(), "## Roles\n- [api] · holder t1\n")

    def test_companion_rejects_non_git_and_bare_repo_layouts(self):
        non_git = self.root / "plain"
        non_git.mkdir()
        result = self.run_script(self.companion, "--setup", cwd=non_git)
        self.assertEqual(result.returncode, 1)
        self.assertIn("requires a Git repository", result.stderr)

        bare = self.root / "bare.git"
        subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
        worktree = self.root / "bare-wt"
        subprocess.run(["git", "--git-dir", str(bare), "worktree", "add", "-q", "--orphan", "-b", "main", str(worktree)], check=True)
        result = self.run_script(self.companion, "--setup", cwd=worktree)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Bare-repository layouts", result.stderr)

    def test_companion_setup_is_private_and_idempotent_from_a_worktree(self):
        linked = self.root / "linked worktree"
        self.git("worktree", "add", "-qb", "topic", str(linked))
        exclude = self.repo / ".git/info/exclude"
        exclude.write_text("# Keep this comment")
        board = self.repo / ".ystack"
        for _ in range(2):
            result = self.run_script(self.companion, "--setup", cwd=linked)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), str(board))
            self.assertEqual(exclude.read_text(), "# Keep this comment\n.ystack/\n")
            self.assertFalse((linked / ".ystack").exists())
            for name in ("companion.md", "timeline-companion.md"):
                self.assertEqual((board / name).stat().st_mode & 0o777, 0o600)
                self.git("check-ignore", f".ystack/{name}")
                self.git("check-ignore", f".ystack/{name}", cwd=linked)
                (board / name).write_text("Keep this entry\n")
                (board / name).chmod(0o644)

        result = self.run_script(self.companion, "--setup")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("companion.md", "timeline-companion.md"):
            self.assertEqual((board / name).read_text(), "Keep this entry\n")
            self.assertEqual((board / name).stat().st_mode & 0o777, 0o600)

    def test_companion_refuses_existing_index_entries_without_touching_them(self):
        board = self.repo / ".ystack"
        board.mkdir()
        path = board / "companion.md"
        path.write_text("private")
        self.git("add", "-f", ".ystack/companion.md")
        index_before = (self.repo / ".git/index").read_bytes()
        result = self.run_script(self.companion, "--setup")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".ystack/companion.md", result.stderr)
        self.assertEqual((self.repo / ".git/index").read_bytes(), index_before)
        self.assertEqual(path.read_text(), "private")
        self.assertFalse((board / "timeline-companion.md").exists())

    def test_companion_refuses_ignore_negation_before_creating_board(self):
        (self.repo / ".gitignore").write_text("!.ystack/\n!.ystack/companion.md\n")
        exclude = self.repo / ".git/info/exclude"
        before = exclude.read_bytes()
        result = self.run_script(self.companion, "--setup")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Git does not ignore", result.stderr)
        self.assertFalse((self.repo / ".ystack").exists())
        self.assertEqual(exclude.read_bytes(), before)

    def test_council_snapshot_captures_scoped_work_and_detects_later_changes(self):
        primary = self.repo / "primary.txt"
        primary.write_text("base\n")
        self.git("add", "primary.txt")
        self.git("commit", "-m", "Seed review input")
        base = self.git("rev-parse", "HEAD")
        primary.write_text("staged\n")
        self.git("add", "primary.txt")
        index_before = (self.repo / ".git/index").read_bytes()
        primary.write_text("working copy\n")
        (self.repo / "new.txt").write_text("new file\n")
        (self.repo / "out-of-scope.txt").write_text("excluded\n")
        scope = ("--", "primary.txt", "new.txt")

        result = self.run_script(self.review, "--base", base, *scope)
        self.assertEqual(result.returncode, 0, result.stderr)
        info = json.loads(result.stdout)
        source = Path(info["source"])
        self.addCleanup(shutil.rmtree, source.parent)
        self.assertEqual((source / "primary.txt").read_text(), "working copy\n")
        self.assertEqual((source / "new.txt").read_text(), "new file\n")
        self.assertFalse((source / "out-of-scope.txt").exists())
        self.assertFalse((source / ".git").exists())
        self.assertIn("+new file", Path(info["diff"]).read_text())
        self.assertEqual((self.repo / ".git/index").read_bytes(), index_before)

        verify = ("--base", base, "--expect", info["revision"], *scope)
        self.assertEqual(self.run_script(self.review, *verify).returncode, 0)
        (self.repo / "new.txt").write_text("changed since review\n")
        changed = self.run_script(self.review, *verify)
        self.assertNotEqual(changed.returncode, 0)
        self.assertIn("Review input changed", changed.stderr)
        self.assertEqual((source / "new.txt").read_text(), "new file\n")

    def test_council_exports_committed_blob_without_smudge_filter(self):
        base = self.git("rev-parse", "HEAD")
        self.git("config", "core.filemode", "true")
        self.git("config", "filter.review-test.clean", "cat")
        self.git("config", "filter.review-test.smudge", "sed 's/blob/checkout/'")
        self.git("config", "filter.review-test.required", "true")
        (self.repo / ".gitattributes").write_text("*.sh filter=review-test\n")
        script = self.repo / "filtered.sh"
        script.write_bytes(b"#!/bin/sh\nprintf 'blob\\n'\n")
        script.chmod(0o755)
        self.git("add", ".gitattributes", script.name)
        self.git("commit", "-m", "Add filtered executable")
        blob = subprocess.check_output(["git", "show", f"HEAD:{script.name}"], cwd=self.repo)

        result = self.run_script(self.review, "--base", base)
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = json.loads(result.stdout)
        source = Path(snapshot["source"])
        self.addCleanup(shutil.rmtree, source.parent)
        verify = self.run_script(self.review, "--base", base, "--expect", snapshot["revision"])
        self.assertEqual(verify.returncode, 0, verify.stderr)
        self.assertEqual((source / script.name).read_bytes(), blob)
        self.assertEqual((source / script.name).stat().st_mode & 0o777, 0o755)
        self.assertEqual((source / ".gitattributes").stat().st_mode & 0o777, 0o644)

    def test_council_rejects_private_paths_on_either_side(self):
        base = self.git("rev-parse", "HEAD")
        private = self.repo / ".ystack"
        private.mkdir()
        (private / "private.md").write_text("private board text")
        self.git("add", "-f", ".ystack/private.md")
        self.git("commit", "-m", "Track private file")
        private_head = self.git("rev-parse", "HEAD")
        for args in (("--base", base), ("--base", base, "--expect", "wrong")):
            with self.subTest(args=args):
                result = self.run_script(self.review, *args)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("private .ystack", result.stderr)
        for change in (("rm", ".ystack/private.md"), ("mv", ".ystack/private.md", "public.md")):
            with self.subTest(change=change):
                self.git(*change)
                self.git("commit", "-m", "Remove private path")
                result = self.run_script(self.review, "--base", private_head)
                self.git("reset", "--hard", private_head)
                if not result.returncode:
                    self.addCleanup(shutil.rmtree, Path(json.loads(result.stdout)["source"]).parent)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("private .ystack", result.stderr)

    def test_council_exports_explicit_head_without_local_head_or_worktree(self):
        base = self.git("rev-parse", "HEAD")
        (self.repo / "pr.txt").write_text("PR change\n")
        self.git("add", "pr.txt")
        self.git("commit", "-m", "PR head")
        head = self.git("rev-parse", "HEAD")
        self.git("checkout", "--detach", base)
        (self.repo / "pr.txt").write_text("unrelated local file\n")

        result = self.run_script(self.review, "--base", base, "--head", head)
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = json.loads(result.stdout)
        source = Path(snapshot["source"])
        self.addCleanup(shutil.rmtree, source.parent)
        self.assertTrue(snapshot["revision"].startswith(f"{base}:{head}:"))
        self.assertEqual((source / "pr.txt").read_text(), "PR change\n")
        self.assertIn("+PR change", Path(snapshot["diff"]).read_text())
        verify = self.run_script(self.review, "--base", base, "--head", head, "--expect", snapshot["revision"])
        self.assertEqual(verify.returncode, 0, verify.stderr)

    def test_council_cleanup_removes_snapshot_and_refuses_other_paths(self):
        base = self.git("rev-parse", "HEAD")
        (self.repo / "a.txt").write_text("hello\n")
        self.git("add", "a.txt")
        self.git("commit", "-m", "Add a")
        snapshot = json.loads(self.run_script(self.review, "--base", base).stdout)
        snap_root = Path(snapshot["source"]).parent
        self.assertTrue(snap_root.is_dir())
        cleaned = self.run_script(self.review, "--cleanup", str(snap_root))
        self.assertEqual(cleaned.returncode, 0, cleaned.stderr)
        self.assertFalse(snap_root.exists())
        # Refuses removing arbitrary directories.
        refused = self.run_script(self.review, "--cleanup", str(self.repo))
        self.assertEqual(refused.returncode, 1)
        self.assertTrue(self.repo.is_dir())

    def test_attribution_lists_branch_and_commit_findings(self):
        self.git("checkout", "-qb", "Claude/fix")
        trailer = "Co-Authored-By: Codex <bot@example.com>"
        generated = "🤖 Generated with an assistant"
        self.git("commit", "--allow-empty", "-m", "First", "-m", trailer)
        first = self.git("rev-parse", "--short", "HEAD")
        self.git("commit", "--allow-empty", "-m", "Second", "-m", generated)
        second = self.git("rev-parse", "--short", "HEAD")
        result = self.run_script(self.attribution, "--attribution", "none", "main")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stderr.splitlines(), [
            "Branch or attribution rule violations:", "branch: Claude/fix",
            f"{second}: {generated}", f"{first}: {trailer}",
        ])

    def test_attribution_preserves_human_credit_and_excludes_base(self):
        self.git("checkout", "-qb", "cursor/preserve-caret")
        self.git("commit", "--allow-empty", "-m", "Document Codex support", "-m",
                 "Co-Authored-By: Jane Cursor <jane@cursor.com>", "-s")
        result = self.run_script(self.attribution, "--attribution", "none", "main")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_attribution_catches_real_tool_trailers(self):
        self.git("checkout", "-qb", "roads/curves")
        trailers = [
            "Co-Authored-By: Claude Opus 4.6 (1M context) <noreply@anthropic.com>",
            "Co-Authored-By: Cursor Agent <cursoragent@cursor.com>",
            "Co-Authored-By: Gemini CLI <x@google.com>",
            "Co-Authored-By: Aider (gpt-4) <noreply@aider.chat>",
            "Co-Authored-By: Claude Fable <noreply@anthropic.com>",
            "Co-Authored-By: Helper <noreply@openai.com>",
        ]
        for trailer in trailers:
            self.git("commit", "--allow-empty", "-m", "Change", "-m", trailer)
        result = self.run_script(self.attribution, "--attribution", "none", "main")
        self.assertEqual(result.returncode, 1, result.stderr)
        for trailer in trailers:
            self.assertIn(trailer, result.stderr)
        self.git("checkout", "-qb", "copilot/fix-1")
        result = self.run_script(self.attribution, "--attribution", "none", "roads/curves")
        self.assertIn("branch: copilot/fix-1", result.stderr)

    def test_attribution_reads_policy_and_accepts_project_override(self):
        installed = self.root / "Ystack/skills/full-send/scripts/check-attribution.py"
        installed.parent.mkdir(parents=True)
        shutil.copy2(self.attribution, installed)
        link = self.root / "check-attribution"
        link.symlink_to(installed)
        policy = self.root / "Ystack/POLICY.md"
        branch_rule = "- **Branch names:** Describe the change. No tool or model prefixes.\n"
        policy.write_text("- **Attribution:** none.\n" + branch_rule)
        self.git("checkout", "-qb", "codex/fix")
        self.git("commit", "--allow-empty", "-m", "Change", "-m", "Generated with a tool")
        result = self.run_script(link, "main")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("branch: codex/fix", result.stderr)
        self.assertIn("Generated with a tool", result.stderr)
        result = self.run_script(link, "main", "--attribution", "allow")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("branch: codex/fix", result.stderr)
        self.assertNotIn("Generated with a tool", result.stderr)
        result = self.run_script(link, "main", "--branch-names", "allow")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn("branch: codex/fix", result.stderr)
        self.assertIn("Generated with a tool", result.stderr)
        policy.write_text("- **Attribution:** allowed.\n")
        result = self.run_script(link, "main")
        self.assertEqual(result.returncode, 0, result.stderr)

        # Missing POLICY.md or unrecognized rule lines warn on stderr instead of silently passing.
        policy.unlink()
        missing = self.run_script(link, "main")
        self.assertEqual(missing.returncode, 0)
        self.assertIn("not found", missing.stderr)

        policy.write_text("- **Attribution:** custom wording.\n- **Branch names:** no AI prefixes.\n")
        unrecognized = self.run_script(link, "main")
        self.assertEqual(unrecognized.returncode, 0)
        self.assertIn("unrecognized Attribution rule", unrecognized.stderr)
        self.assertIn("Branch names rule", unrecognized.stderr)

    def test_attribution_checks_model_author_and_assisted_generated_markers(self):
        self.git("checkout", "-qb", "roads/fix-check")
        self.git(
            "-c", "user.name=Claude Code", "-c", "user.email=noreply@anthropic.com",
            "commit", "--allow-empty", "-m", "Model author commit",
        )
        self.git("commit", "--allow-empty", "-m", "Trailer commit", "-m", "Assisted-by: Codex <noreply@openai.com>")
        self.git("commit", "--allow-empty", "-m", "Body commit", "-m", "Generated by an AI assistant")
        result = self.run_script(self.attribution, "--attribution", "none", "main")
        self.assertEqual(result.returncode, 1)
        self.assertIn("author Claude Code <noreply@anthropic.com>", result.stderr)
        self.assertIn("Assisted-by: Codex <noreply@openai.com>", result.stderr)
        self.assertIn("Generated by an AI assistant", result.stderr)

    def test_workflow_scripts_show_help_outside_a_repo(self):
        for script in (self.companion, self.attribution, self.review):
            with self.subTest(script=script.name):
                result = self.run_script(script, "--help", cwd=self.root)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("usage:", result.stdout)


if __name__ == "__main__":
    unittest.main()
