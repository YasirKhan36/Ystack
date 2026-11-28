"""Check installation reversibility and preservation of unrelated settings."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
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
        for name in ["human", "build"]:
            path = self.root / "skills" / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text("---\nname: " + name + "\ndescription: Example skill\n---\n")
        (self.root / "profiles.json").write_text('{"lean": ["human"]}')
        codex = self.user_home / ".codex"
        (codex / "skills/human").mkdir(parents=True)
        (codex / "skills/human/SKILL.md").write_text("Original personal content")
        self.config = codex / "config.toml"
        self.original_config = 'model = "gpt-6.1-sol"\n[plugins."superpowers@openai-curated-remote"]\nenabled = true\n[features]\nexample = true\n'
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

    def test_install_is_idempotent_and_rollback_restores_originals(self):
        INSTALLER.install(True)
        record = Path(json.loads((self.root / "installation.json").read_text())["record"])
        for folder in [".agents", ".claude"]:
            for name in ["human", "build"]:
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
        self.assertEqual((self.user_home / ".codex/skills/human/SKILL.md").read_text(), "Original personal content")
        self.assertFalse((self.user_home / ".agents/skills/human").exists())
        self.assertFalse((self.user_home / ".codex/AGENTS.md").exists())
        self.assertFalse((self.user_home / ".claude/CLAUDE.md").exists())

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
        self.assertFalse(data["plugins"]["mattpocock-skills@openai-curated-remote"]["enabled"])
        self.assertTrue(data["features"]["example"])
        settings = json.loads(self.claude_settings.read_text())
        self.assertFalse(settings["enabledPlugins"]["superpowers@market"])
        self.assertTrue(settings["enabledPlugins"]["other@market"])
        INSTALLER.install(True, disable_overlapping_plugins=True)
        self.assertEqual(json.loads((self.root / "installation.json").read_text())["record"], str(record))
        INSTALLER.rollback(record)
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertEqual(self.claude_settings.read_text(), self.original_claude_settings)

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
        moved = self.user_home / ".agents/skills/human"
        moved.symlink_to(self.root / "skills" / "retired")
        unrelated = self.user_home / ".claude/skills/elsewhere"
        unrelated.symlink_to(self.base / "other" / "elsewhere")
        retired_legacy = self.user_home / ".codex/skills/make-notes"
        retired_legacy.symlink_to(self.root / "skills/make-notes")
        INSTALLER.install(True)
        self.assertFalse(stale.is_symlink())
        self.assertFalse(relative.is_symlink())
        self.assertEqual(moved.resolve(), (self.root / "skills" / "human").resolve())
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
            self.assertTrue((folder / "human").is_symlink())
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
        self.assertTrue((self.user_home / ".claude/skills/human").is_symlink())
        self.assertIn("User changed this later", instructions.read_text())

    def test_partial_failure_restores_existing_personal_files(self):
        real_symlink = Path.symlink_to

        def failing_symlink(path, target, *arguments, **keywords):
            if path == self.user_home / ".codex/skills/human":
                raise OSError("Injected failure")
            return real_symlink(path, target, *arguments, **keywords)

        with patch.object(Path, "symlink_to", failing_symlink):
            with self.assertRaises(OSError):
                INSTALLER.install(True)
        self.assertEqual((self.user_home / ".codex/skills/human/SKILL.md").read_text(), "Original personal content")
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertFalse((self.user_home / ".claude/skills/human").exists())


if __name__ == "__main__":
    unittest.main()
