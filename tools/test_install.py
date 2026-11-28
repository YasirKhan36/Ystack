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
        for name in ["human", "build"]:
            path = self.root / "skills" / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text("---\nname: " + name + "\ndescription: Example skill\n---\n")
        (self.root / "profiles.json").write_text('{"lean": ["human"]}')
        codex = self.user_home / ".codex"
        (codex / "skills/human").mkdir(parents=True)
        (codex / "skills/human/SKILL.md").write_text("Original personal content")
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
        INSTALLER.install(True)
        personal = self.user_home / ".agents/skills/cold-read"
        personal.mkdir()
        (personal / "SKILL.md").write_text("Personal skill")
        old_cold_read = self.root / "skills/cold-read"
        (self.user_home / ".claude/skills/cold-read").symlink_to(old_cold_read)
        retired = self.root / "skills" / "human"
        shutil.rmtree(retired)
        skill = self.root / "skills/write"
        skill.mkdir()
        (skill / "SKILL.md").write_text("---\nname: write\n---\n")
        (self.root / "profiles.json").write_text('{"lean": ["write"]}')

        INSTALLER.install(True, profile="lean")

        self.assertEqual((personal / "SKILL.md").read_text(), "Personal skill")
        self.assertFalse((self.user_home / ".claude/skills/cold-read").is_symlink())
        for folder in [".agents", ".claude", ".codex"]:
            self.assertFalse((self.user_home / folder / "skills/human").is_symlink())
        for folder in [".agents", ".claude"]:
            self.assertEqual(
                (self.user_home / folder / "skills/write").resolve(),
                skill.resolve(),
            )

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

    def test_personal_skill_collisions_are_skipped_unless_explicitly_replaced(self):
        path = self.user_home / ".agents/skills/human"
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
        self.assertFalse((self.user_home / ".agents/skills/human").exists())
        self.assertFalse((self.user_home / ".codex/AGENTS.md").exists())

    def test_explicit_harness_limits_install_and_handles_fresh_home(self):
        self.user_home = self.base / "fresh"
        with patch.object(INSTALLER, "USER_HOME", self.user_home):
            with self.assertRaisesRegex(SystemExit, "No harness"):
                INSTALLER.install(True)
            INSTALLER.install(True, harnesses=["gemini"])
        self.assertTrue((self.user_home / ".agents/skills/human").is_symlink())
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
                INSTALLER.install(True, replace_existing_skills=True)
        self.assertEqual((self.user_home / ".codex/skills/human/SKILL.md").read_text(), "Original personal content")
        self.assertEqual(self.config.read_text(), self.original_config)
        self.assertFalse((self.user_home / ".claude/skills/human").exists())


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
            return subprocess.check_output(["date", "+%Y-%m-%d %H:%M"], text=True)

        before = date()
        result = self.run_script(self.companion)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(result.stdout, (before, date()))
        self.assertFalse((self.repo / ".ystack").exists())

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
            "Disallowed attribution:", "branch: Claude/fix",
            f"{second}: {generated}", f"{first}: {trailer}",
        ])

    def test_attribution_preserves_human_credit_and_excludes_base(self):
        self.git("checkout", "-qb", "fix/codex-support")
        self.git("commit", "--allow-empty", "-m", "Document Codex support", "-m",
                 "Co-Authored-By: Jane Doe <jane@example.com>", "-s")
        result = self.run_script(self.attribution, "--attribution", "none", "main")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_attribution_reads_policy_and_accepts_project_override(self):
        installed = self.root / "Ystack/skills/full-send/scripts/check-attribution.py"
        installed.parent.mkdir(parents=True)
        shutil.copy2(self.attribution, installed)
        link = self.root / "check-attribution"
        link.symlink_to(installed)
        policy = self.root / "Ystack/POLICY.md"
        policy.write_text("- **Attribution:** none.\n")
        self.git("checkout", "-qb", "codex/fix")
        result = self.run_script(link, "main")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("branch: codex/fix", result.stderr)
        result = self.run_script(link, "main", "--attribution", "allow")
        self.assertEqual(result.returncode, 0, result.stderr)
        policy.write_text("- **Attribution:** allowed.\n")
        result = self.run_script(link, "main")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_workflow_scripts_show_help_outside_a_repo(self):
        for script in (self.companion, self.attribution, self.review):
            with self.subTest(script=script.name):
                result = self.run_script(script, "--help", cwd=self.root)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("usage:", result.stdout)


if __name__ == "__main__":
    unittest.main()
