"""Run watcher, visual companion, and workflow regressions against local fixtures."""

from contextlib import redirect_stdout
import http.client
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import json
from io import StringIO
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, call, patch
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
LOADER = SourceFileLoader("pr_wait", str(SKILLS / "babysit/scripts/pr-wait"))
WATCH = module_from_spec(spec_from_loader(LOADER.name, LOADER))
LOADER.exec_module(WATCH)


class ScriptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ystack-workflow-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def run_cli(self, *args, **kwargs):
        return subprocess.run(args, cwd=self.directory, capture_output=True, text=True, timeout=10, **kwargs)

    def test_workspace_preserves_unmarked_ledger(self):
        self.run_cli("git", "init", "-q").check_returncode()
        plan = self.directory / "plans/plan.md"
        legacy = self.directory / ".superpowers/sdd/plan"
        unmarked = self.directory / ".ystack/work/plan"
        for directory in (plan.parent, legacy, unmarked):
            directory.mkdir(parents=True)
        plan.touch()
        (legacy / "plan-path").write_text("plans/plan.md\n")
        (legacy / "progress.md").write_text("matching ledger")
        (unmarked / "progress.md").write_text("foreign ledger")
        script = SKILLS / "build/scripts/sdd-workspace"

        result = self.run_cli("bash", script, plan)
        result.check_returncode()
        self.assertEqual(Path(result.stdout.strip()), unmarked.with_name("plan-plans").resolve())
        self.assertEqual((Path(result.stdout.strip()) / "progress.md").read_text(), "matching ledger")
        self.assertEqual((unmarked / "progress.md").read_text(), "foreign ledger")
        self.assertFalse((unmarked / "plan-path").exists())

        # Unmarked workspaces are also skipped when there is no legacy match.
        other = plan.with_name("other.md")
        other.touch()
        foreign = unmarked.with_name("other")
        foreign.mkdir()
        (foreign / "progress.md").write_text("another foreign ledger")
        result = self.run_cli("bash", script, other)
        result.check_returncode()
        self.assertEqual(Path(result.stdout.strip()), foreign.with_name("other-plans").resolve())
        self.assertFalse((foreign / "plan-path").exists())

    def test_task_completion_requires_a_real_task_before_running_checks(self):
        self.run_cli("git", "init", "-q").check_returncode()
        self.run_cli("git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                     "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "Base").check_returncode()
        plan = self.directory / "plan.md"
        plan.write_text("### Task 1: Example\n\n~~~md\n### Task 2: Quoted\n~~~\n")
        script = SKILLS / "build/scripts/task-done"
        result = self.run_cli("bash", script, plan, "2", "HEAD", "--", "touch", "check-ran")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("task 2 not found", result.stderr)
        self.assertFalse((self.directory / "check-ran").exists())
        self.assertFalse((self.directory / ".ystack").exists())

        result = self.run_cli("bash", script, plan, "1", "HEAD", "--", "touch", "check-ran")
        result.check_returncode()
        self.assertTrue((self.directory / "check-ran").exists())
        self.assertIn("Task 1: complete", result.stdout)

    def test_task_brief_keeps_nested_headings_and_stops_at_section_boundary(self):
        plan = self.directory / "plan.md"
        brief = self.directory / "brief.md"
        task = "### Task 1: Example\n#### Step 1\n  ~~~~md\n### Fake heading\n  ~~~\n## Still fenced\n  ~~~~\n"
        script = SKILLS / "build/scripts/task-brief"
        for boundary in ("## Review", "### Review"):
            with self.subTest(boundary=boundary):
                plan.write_text("### Task 1.1: Subtask\nSkipped\n" + task + boundary + "\nOut of scope\n### Task 2: Next\n")
                result = self.run_cli("bash", script, plan, "1", brief)
                result.check_returncode()
                self.assertEqual(brief.read_text(), task)

    def test_workspace_recovers_stale_lock_from_dead_pid(self):
        self.run_cli("git", "init", "-q").check_returncode()
        plan = self.directory / "plan.md"
        plan.write_text("### Task 1: Demo\n")
        lock = self.directory / ".ystack/work/.resolve-lock"
        lock.mkdir(parents=True)
        (lock / "pid").write_text("999999\n")
        result = self.run_cli("bash", SKILLS / "build/scripts/sdd-workspace", plan)
        result.check_returncode()
        self.assertTrue(Path(result.stdout.strip()).is_dir())
        self.assertFalse(lock.exists())

    def test_polluter_rejects_dirty_start_and_runner_failure_and_preserves_spaces(self):
        src = self.directory / "src"
        src.mkdir()
        (src / "a test.ts").touch()
        npm = self.directory / "npm"
        npm.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > invoked\nexit 9\n')
        npm.chmod(0o755)
        env = dict(os.environ, PATH=f"{self.directory}{os.pathsep}{os.environ['PATH']}")
        target = self.directory / "pollution"
        target.symlink_to("missing")
        script = SKILLS / "repro/find-polluter.sh"
        args = ("bash", script, target, "src/**/*.ts")
        result = self.run_cli(*args, env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("already exists", result.stderr)
        self.assertFalse((self.directory / "invoked").exists())

        target.unlink()
        result = self.run_cli(*args, env=env)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Search inconclusive", result.stderr)
        self.assertEqual((self.directory / "invoked").read_text().splitlines(), ["test", "--", "./src/a test.ts"])
        self.assertNotIn("all tests clean", result.stdout)

        npm.write_text("#!/bin/sh\ntouch pollution\n")
        result = self.run_cli(*args, env=env)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("FOUND POLLUTER: ./src/a test.ts", result.stdout)
        target.unlink()

        # Custom argv runner works without npm.
        custom = self.directory / "custom-runner"
        custom.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > custom-invoked\ntouch pollution\n')
        custom.chmod(0o755)
        result = self.run_cli("bash", script, target, "src/**/*.ts", "--", str(custom), "--flag")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual((self.directory / "custom-invoked").read_text().splitlines(), ["--flag", "./src/a test.ts"])

    def test_hitl_loop_returns_bug_status_and_rejects_invalid_answers(self):
        script = SKILLS / "repro/scripts/hitl-loop.template.sh"
        for answer, status in (("y", 1), ("n", 0), ("maybe", 2)):
            with self.subTest(answer=answer):
                result = self.run_cli("bash", script, input=f"\n{answer}\nobservation\n")
                self.assertEqual(result.returncode, status, result.stderr)
                if status == 2:
                    self.assertIn("Expected y or n", result.stderr)
                else:
                    self.assertIn(f"ERRORED={answer}\nERROR_MSG=observation", result.stdout)

    def test_routing_rejects_empty_input_and_reports_failed_providers(self):
        script = ROOT / "tools/eval_routing.py"
        cases = self.directory / "cases.json"
        cases.write_text("[]")
        provider = self.directory / "claude"
        provider.write_text("#!/bin/sh\necho '{\"0\":\"write\"}'\necho 'provider refused' >&2\nexit 7\n")
        provider.chmod(0o755)
        env = dict(os.environ, PATH=f"{self.directory}{os.pathsep}{os.environ['PATH']}")
        for args, diagnostic in ((("--runs", "0"), "--runs must be positive"),
                                 (("--cases", cases), "nonempty list")):
            result = self.run_cli(sys.executable, script, "claude", *args, env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(diagnostic, result.stderr)
        cases.write_text('[{"prompt":"write a skill file","expect":["write"]}]')
        for args in (("claude",), ("codex", provider)):
            result = self.run_cli(sys.executable, script, *args, "--cases", cases, env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("exited 7", result.stderr)
            self.assertIn("provider refused", result.stderr)
            self.assertFalse(result.stdout)

    def test_validator_checks_lean_profile_without_installed_mode(self):
        fixture = self.validator_fixture()
        for profile, diagnostic in (
            ('{"lean": ["typo"]}', "Unknown skills"),
            ('["write"]', "must contain a profile object"),
        ):
            (fixture / "profiles.json").write_text(profile)
            result = self.run_cli(sys.executable, fixture / "tools/validate.py")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(diagnostic, json.loads(result.stdout)["errors"][0])

    def test_validator_enforces_calls_and_reflexes(self):
        fixture = self.validator_fixture()
        (fixture / "POLICY.md").write_text("- **Calls** are tools the user picks up: `write`.\n")
        result = self.run_cli(sys.executable, fixture / "tools/validate.py")
        errors = json.loads(result.stdout)["errors"]
        self.assertEqual(result.returncode, 1)
        self.assertIn("README Calls table must list exactly the calls in POLICY.md", errors)
        self.assertIn("Call write must trigger only on the user's request", errors)
        self.assertIn("Call write must state its guarantees in an **Always:** line", errors)
        (fixture / "README.md").write_text("## Calls\n\n| [`write`](skills/write/SKILL.md) | Example |\n\n## Reflexes\n\n## End\n")
        (fixture / "skills/write/SKILL.md").write_text("---\nname: write\ndescription: Use when the user asks for it\n---\n\n# Write\n\nDoes a job.\n\n**Always:** one guarantee.\n\n**Reply:** result.\n")
        result = self.run_cli(sys.executable, fixture / "tools/validate.py")
        self.assertEqual(json.loads(result.stdout)["errors"], [], result.stdout)

    def test_validator_checks_reply_anchors_and_lean_parity(self):
        fixture = self.validator_fixture()
        (fixture / "skills/write/SKILL.md").write_text("---\nname: write\ndescription: Example skill\n---\n\nSee [missing](#no-such-heading).\n")
        (fixture / "README.md").write_text("## Calls\n\n## Reflexes\n\n| Reflex | What | Lean |\n|---|---|---|\n| [`write`](skills/write/SKILL.md) | Example | |\n\n## End\n")
        result = self.run_cli(sys.executable, fixture / "tools/validate.py")
        errors = json.loads(result.stdout)["errors"]
        self.assertEqual(result.returncode, 1)
        self.assertTrue(any("**Reply:**" in e for e in errors), errors)
        self.assertTrue(any("#no-such-heading" in e for e in errors), errors)
        self.assertTrue(any("README Lean checkmarks" in e for e in errors), errors)

    def validator_fixture(self):
        fixture = self.directory / "fixture"
        for path in ("skills/write/agents", "shared", "tools"):
            (fixture / path).mkdir(parents=True)
        (fixture / "skills/write/SKILL.md").write_text("---\nname: write\ndescription: Example skill\n---\n\n**Reply:** ok.\n")
        (fixture / "skills/write/agents/openai.yaml").write_text('interface:\n  short_description: "Example"\n')
        (fixture / "README.md").write_text("## Calls\n\n## Reflexes\n\n| [`write`](skills/write/SKILL.md) | Example |\n\n## End\n")
        (fixture / "POLICY.md").write_text("- **Calls** are tools the user picks up: none yet.\n")
        (fixture / "shared/runtime.md").touch()
        (fixture / "profiles.json").write_text('{"lean": ["write"]}')
        for script in ("install.py", "validate.py"):
            shutil.copy(ROOT / "tools" / script, fixture / "tools")
        return fixture

    def test_validator_distinguishes_preserved_collision_and_missing_policy(self):
        fixture = self.validator_fixture()
        home = self.directory / "home"
        collision = home / ".agents/skills/write"
        collision.mkdir(parents=True)
        (collision / "SKILL.md").write_text("Personal skill")
        env = dict(os.environ, HOME=str(home))
        args = (sys.executable, fixture / "tools/validate.py", "--installed", "--harness", "codex")

        missing = self.run_cli(*args, env=env)
        self.assertEqual(missing.returncode, 1, missing.stderr)
        output = json.loads(missing.stdout)
        self.assertIn("Global policy pointer", output["errors"][0])
        self.assertEqual(output["preserved_collisions"], [str(collision)])

        install = self.run_cli(sys.executable, fixture / "tools/install.py", "--harness", "codex", "--apply", env=env)
        install.check_returncode()
        verified = self.run_cli(*args, env=env)
        self.assertEqual(verified.returncode, 0, verified.stderr)
        output = json.loads(verified.stdout)
        self.assertEqual(output["errors"], [])
        self.assertEqual(output["preserved_collisions"], [str(collision)])
        self.assertEqual((collision / "SKILL.md").read_text(), "Personal skill")

    def start_visual_companion(self, scripts, *args):
        env = {key: value for key, value in os.environ.items() if not key.startswith("BRAINSTORM_")}
        process = subprocess.Popen(
            ["bash", scripts / "start-server.sh", "--foreground", *args],
            cwd=self.directory, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env,
        )

        def cleanup():
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=5)
            process.stderr.close()
            for session in Path("/tmp").glob(f"brainstorm-{process.pid}-*"):
                shutil.rmtree(session)

        self.addCleanup(cleanup)
        pattern = "**/state/server-info" if "--project-dir" in args else f"brainstorm-{process.pid}-*/state/server-info"
        state_root = self.directory if "--project-dir" in args else Path("/tmp")
        for _ in range(100):
            if process.poll() is not None:
                self.fail(process.stderr.read().decode())
            for info in state_root.glob(pattern):
                try:
                    return json.loads(info.read_text()), info.parent.parent
                except json.JSONDecodeError:
                    pass
            time.sleep(0.03)
        self.fail("Visual companion did not start")

    def require_node(self):
        if shutil.which("node"):
            return
        if os.environ.get("CI"):
            self.fail("Node.js is required in CI for visual companion tests")
        self.skipTest("Visual companion requires Node.js")

    def test_visual_companion_rejects_missing_option_value(self):
        scripts = SKILLS / "hash-out/scripts"
        result = self.run_cli("bash", scripts / "start-server.sh", "--project-dir")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing value for --project-dir", result.stdout)

    def test_visual_companion_resolves_relative_project_path(self):
        self.require_node()
        project = self.directory / "project with spaces"
        project.mkdir()
        scripts = self.directory / "visual scripts"
        shutil.copytree(SKILLS / "hash-out/scripts", scripts)
        info, session = self.start_visual_companion(scripts, "--project-dir", project.name)
        self.assertEqual(Path(info["state_dir"]).parent, session.resolve())
        self.assertEqual(session.parent.resolve(), (project / ".ystack/brainstorm").resolve())

    def test_visual_companion_parses_decimal_timeout_with_leading_zero(self):
        self.require_node()
        scripts = SKILLS / "hash-out/scripts"
        info, _ = self.start_visual_companion(scripts, "--idle-timeout-minutes", "08")
        self.assertEqual(info["idle_timeout_ms"], 480000)

    def test_visual_companion_persists_project_mockups_and_confines_decoded_assets(self):
        self.require_node()
        project = self.directory / "project"
        scripts = SKILLS / "hash-out/scripts"
        info, session = self.start_visual_companion(scripts, "--project-dir", project)
        content = session / "content"
        (content / "mockup.html").write_text("<h1>Local mockup</h1>")
        asset = "mock up café #1.svg"
        (content / asset).write_text("asset content")

        conn = http.client.HTTPConnection("127.0.0.1", info["port"], timeout=3)
        self.addCleanup(conn.close)
        conn.request("GET", "/?" + urlsplit(info["url"]).query)
        bootstrap = conn.getresponse()
        cookie = bootstrap.getheader("Set-Cookie").split(";", 1)[0]
        bootstrap.read()

        def get(path):
            conn.request("GET", path, headers={"Cookie": cookie})
            response = conn.getresponse()
            return response.status, response.read()

        status, body = get("/")
        self.assertEqual(status, 200)
        self.assertIn(b"Local mockup", body)
        with self.subTest(branding="local"):
            self.assertNotIn(b"primeradiant.com", body)
            self.assertNotIn(b"Superpowers", body)
            self.assertIn(b"Ystack design preview", body)
        with self.subTest(asset=asset):
            self.assertEqual(get("/files/" + quote(asset)), (200, b"asset content"))
        for url in ("/files/%FF", "/files/%2e%2e%2fstate%2fserver-info", "/files/other%2f" + quote(asset)):
            self.assertEqual(get(url)[0], 404)
        result = self.run_cli("bash", scripts / "stop-server.sh", session)
        self.assertEqual(json.loads(result.stdout)["status"], "stopped")
        self.assertTrue((content / "mockup.html").is_file())

        _, ephemeral = self.start_visual_companion(scripts)
        self.assertTrue(ephemeral.is_dir())
        result = self.run_cli("bash", scripts / "stop-server.sh", ephemeral)
        self.assertEqual(json.loads(result.stdout)["status"], "stopped")
        self.assertFalse(ephemeral.exists())

    def test_stop_preserves_persistent_and_legacy_sessions_under_tmp(self):
        self.require_node()
        project = self.directory / "absolute-project"
        project.mkdir()
        scripts = SKILLS / "hash-out/scripts"
        _, session = self.start_visual_companion(scripts, "--project-dir", project)
        mockup = session / "content/kept.html"
        mockup.write_text("kept")
        # Old sessions lack this metadata. Retain their mockups as well.
        (session / "state/session-ephemeral").unlink(missing_ok=True)
        result = self.run_cli("bash", scripts / "stop-server.sh", session)
        self.assertEqual(json.loads(result.stdout)["status"], "stopped")
        self.assertTrue(mockup.exists())


class WatcherTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        state = patch.object(WATCH, "STATE_DIR", Path(temporary.name))
        state.start()
        self.addCleanup(state.stop)
        self.watcher = WATCH.Watcher("owner/repo", 1, "ready", 5)
        self.watcher.behind = Mock(return_value="")
        self.head = "a" * 40

    def pr(self, head=None, base="main", threads=(), reviews=(), is_draft=False, merge_state="CLEAN"):
        return {
            "url": "https://github.com/owner/repo/pull/1", "state": "OPEN", "isDraft": is_draft, "viewer": "me",
            "headRefOid": head or self.head, "baseRefName": base, "baseRef": {"target": {"oid": "b" * 40}},
            "author": {"login": "author"}, "mergeStateStatus": merge_state, "comments": {"nodes": []},
            "reviews": {"nodes": list(reviews)}, "reviewThreads": {"nodes": list(threads)},
        }

    def wire_poll(self, pr, checks):
        self.watcher.fetch_pr = Mock(return_value=pr)
        self.watcher.fetch_checks = Mock(return_value=checks)
        self.watcher.graphql = Mock(return_value={"repository": {"pullRequest": pr}})

    def check(self, bucket, app=None):
        return {"bucket": bucket, "link": "https://example.com/check", "description": "", "app": app}

    def test_fetch_checks_is_pinned_and_paginates_contexts(self):
        def page(nodes, cursor=None, oid=self.head):
            return {"repository": {"object": {"oid": oid, "statusCheckRollup": {
                "contexts": {"nodes": nodes, "pageInfo": {"hasNextPage": bool(cursor), "endCursor": cursor}},
            }}}}
        job = {"__typename": "CheckRun", "name": "test", "status": "COMPLETED", "detailsUrl": "job"}
        status = {"__typename": "StatusContext", "context": "lint", "state": "PENDING"}
        self.watcher.graphql = Mock(side_effect=[
            page([dict(job, conclusion="SUCCESS")], "next"),
            page([dict(job, conclusion="FAILURE"), status]),
        ])
        checks = self.watcher.fetch_checks(self.head)
        self.assertEqual({key: value["bucket"] for key, value in checks.items()}, {"test": "fail", "lint": "pending"})
        self.assertEqual(self.watcher.graphql.call_args_list, [
            call(WATCH.CHECKS_QUERY, "-f", f"head={self.head}"),
            call(WATCH.CHECKS_QUERY, "-f", f"head={self.head}", "-f", "cursor=next"),
        ])
        self.watcher.graphql = Mock(return_value=page([], oid="c" * 40))
        with self.assertRaisesRegex(WATCH.GhError, "could not read status checks"):
            self.watcher.fetch_checks(self.head)

    def test_poll_rejects_head_change_during_fetch_and_restabilizes_after_push(self):
        self.watcher.until = "green"
        pr = self.pr()
        self.wire_poll(pr, {"test": self.check("pass")})
        with patch.object(WATCH, "required_checks", return_value={"test"}):
            self.watcher.poll()
            next_pr = self.pr(head="c" * 40)
            self.watcher.graphql.return_value = {"repository": {"pullRequest": next_pr}}
            with self.assertRaisesRegex(WATCH.GhError, "PR revision changed"):
                self.watcher.poll()
            self.watcher.fetch_pr.return_value = next_pr
            self.watcher.poll()
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 0)
        self.assertEqual(self.watcher.fetch_checks.call_args_list, [
            call(self.head), call(self.head), call("c" * 40), call("c" * 40),
        ])

    def test_retarget_refreshes_the_required_gate(self):
        self.watcher.until = "green"
        self.wire_poll(self.pr(), {"test": self.check("pass")})
        with patch.object(WATCH, "required_checks", side_effect=[{"test"}, {"release-test"}]) as required:
            self.watcher.poll()
            self.wire_poll(self.pr(base="release/v1"), {"test": self.check("pass")})
            self.watcher.poll()
            self.watcher.poll()
        self.assertEqual(required.call_args_list, [call("owner/repo", "main"), call("owner/repo", "release/v1")])
        self.assertEqual(self.watcher.required, {"release-test"})

    def test_review_thread_pages_include_early_unresolved_threads(self):
        early = {"id": "early", "isResolved": False, "path": "old.py", "line": 1,
                 "comments": {"nodes": [{"id": "one", "url": "old-url", "body": "", "author": {"login": "bot"}}]}}
        late = dict(early, id="late", isResolved=True)
        pages = [self.pr(threads=[early]), self.pr(threads=[late])]
        for pr, next_page in zip(pages, (True, False)):
            pr["reviewThreads"]["pageInfo"] = {"hasNextPage": next_page, "endCursor": "next"}
        self.watcher.graphql = Mock(side_effect=[
            {"viewer": {"login": "me"}, "repository": {"pullRequest": pr}} for pr in pages
        ])
        pr = self.watcher.fetch_pr()
        self.assertEqual(pr["reviewThreads"]["nodes"], [early, late])
        self.assertEqual(self.watcher.graphql.call_args, call(WATCH.THREADS_QUERY, "-F", "number=1", "-f", "cursor=next"))

        self.wire_poll(pr, {"greptile": self.check("pass")})
        self.watcher.say = Mock()
        with patch.object(WATCH, "required_checks", return_value=set()):
            self.watcher.poll()
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 1)
        self.assertIn("old-url", self.watcher.say.call_args.args[0])

    def test_any_change_reports_draft_transitions_across_restarts(self):
        self.watcher.until = "any-change"
        self.wire_poll(self.pr(is_draft=True), {})
        output = StringIO()
        with patch.object(WATCH, "required_checks", return_value=set()), redirect_stdout(output):
            self.watcher.poll()
            self.watcher.save()
            self.assertEqual(output.getvalue(), "")
            for is_draft, message in (
                (False, "marked ready for review"), (True, "converted to draft"), (False, "marked ready for review"),
            ):
                with self.subTest(is_draft=is_draft):
                    self.watcher = WATCH.Watcher("owner/repo", 1, "any-change", 5)
                    self.wire_poll(self.pr(is_draft=is_draft), {})
                    with self.assertRaises(SystemExit) as exited:
                        self.watcher.poll()
                    self.assertEqual(exited.exception.code, 0)
                    self.assertIn(message, output.getvalue().splitlines()[-1])
        self.assertEqual(len(output.getvalue().splitlines()), 3)

    def test_any_change_reports_thread_resolution_transitions(self):
        thread = {"id": "thread", "isResolved": False, "path": "file.py", "line": 7,
                  "comments": {"nodes": [{"id": "comment", "url": "thread-url", "body": "",
                                           "author": {"login": "author"}}]}}
        self.watcher.until = "any-change"
        self.wire_poll(self.pr(threads=[thread]), {})
        output = StringIO()
        with patch.object(WATCH, "required_checks", return_value=set()), redirect_stdout(output):
            self.watcher.poll()
            self.watcher.baseline = False
            self.watcher.poll()
            self.assertEqual(output.getvalue(), "")
            for resolved, message in ((True, "resolved"), (False, "reopened"), (True, "resolved")):
                with self.subTest(resolved=resolved):
                    self.wire_poll(self.pr(threads=[dict(thread, isResolved=resolved)]), {})
                    with self.assertRaises(SystemExit) as exited:
                        self.watcher.poll()
                    self.assertEqual(exited.exception.code, 0)
                    self.assertIn(f"thread {message} on file.py:7: thread-url", output.getvalue().splitlines()[-1])
        self.assertEqual(len(output.getvalue().splitlines()), 3)

    def test_ready_waits_until_the_pr_leaves_draft(self):
        checks = {"greptile": self.check("pass")}
        self.wire_poll(self.pr(is_draft=True), checks)
        output = StringIO()
        with patch.object(WATCH, "required_checks", return_value=set()), redirect_stdout(output):
            self.watcher.poll()
            self.watcher.baseline = False
            self.watcher.poll()
            self.assertEqual(output.getvalue(), "")
            self.wire_poll(self.pr(), checks)
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 0)
        self.assertIn(f"ready on {self.head[:7]}", output.getvalue())

    def test_no_ci_waits_for_review_and_a_failed_bot_check_is_not_a_review(self):
        pending = self.pr()
        pending["comments"]["nodes"].append({
            "id": "summary", "url": "summary-url", "body": f"Failed to review {self.head}",
            "author": {"login": "greptile", "__typename": "Bot"},
        })
        self.wire_poll(pending, {"greptile": self.check("fail")})
        review = {"state": "COMMENTED", "body": "", "author": {"login": "greptile", "__typename": "Bot"},
                  "commit": {"oid": self.head}}
        with patch.object(WATCH, "required_checks", return_value=set()):
            self.watcher.poll()
            self.watcher.poll()
            self.assertIn(f"bot-fail:greptile:{self.head}:['greptile']", self.watcher.reported)
            self.assertNotIn(f"bot:greptile:{self.head}", self.watcher.reported)
            self.wire_poll(self.pr(reviews=[review]), {})
            self.watcher.poll()
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 0)

    def test_required_lookup_fails_closed_on_access_errors(self):
        with patch.object(WATCH, "gh_lines", side_effect=[["ruleset-check"], ["classic-check"]]) as gh:
            self.assertEqual(WATCH.required_checks("owner/repo", "release/v1"), {"ruleset-check", "classic-check"})
            self.assertEqual(gh.call_args.args[0][1], "repos/owner/repo/branches/release%2Fv1")
        with patch.object(WATCH, "gh_lines", return_value=[]):
            self.assertEqual(WATCH.required_checks("owner/repo", "main"), set())
        for message in ("Not Found (HTTP 404)", "Forbidden (HTTP 403)", "Bad Gateway (HTTP 502)"):
            with self.subTest(message=message), patch.object(
                WATCH, "gh_lines", side_effect=[["test"], WATCH.GhError(message, "502" in message)]
            ):
                with self.assertRaisesRegex(WATCH.GhError, "could not read required checks") as raised:
                    WATCH.required_checks("owner/repo", "main")
                self.assertEqual(raised.exception.transient, "502" in message)

    def test_gh_timeouts_are_bounded_and_transient(self):
        timeout = subprocess.TimeoutExpired("gh", WATCH.GH_TIMEOUT)
        with patch.object(WATCH.subprocess, "run", side_effect=timeout) as run, patch.object(WATCH.time, "sleep"):
            with self.assertRaisesRegex(WATCH.GhError, "timed out") as raised:
                WATCH.gh(["api", "graphql"])
        self.assertTrue(raised.exception.transient)
        self.assertEqual(run.call_count, 5)
        self.assertTrue(all(attempt.kwargs["timeout"] == WATCH.GH_TIMEOUT for attempt in run.call_args_list))

    def test_ready_handles_blocked_unknown_and_unstable_merge_states(self):
        checks = {"greptile": self.check("pass")}
        output = StringIO()
        # BLOCKED exits 1 with a distinct blocked line instead of claiming ready.
        self.wire_poll(self.pr(merge_state="BLOCKED"), checks)
        with patch.object(WATCH, "required_checks", return_value=set()), redirect_stdout(output):
            self.watcher.poll()
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 1)
        self.assertIn("merge state BLOCKED", output.getvalue())

        # UNKNOWN keeps waiting (does not exit 0 or 1).
        self.watcher = WATCH.Watcher("owner/repo", 1, "ready", 5)
        self.watcher.behind = Mock(return_value="")
        self.wire_poll(self.pr(merge_state="UNKNOWN"), checks)
        with patch.object(WATCH, "required_checks", return_value=set()):
            self.watcher.poll()
            self.watcher.poll()

        # UNSTABLE with required checks green is allowed to reach ready.
        self.watcher = WATCH.Watcher("owner/repo", 1, "ready", 5)
        self.watcher.behind = Mock(return_value="")
        self.wire_poll(self.pr(merge_state="UNSTABLE"), {"test": self.check("pass"), "optional": self.check("fail"), "greptile": self.check("pass")})
        with patch.object(WATCH, "required_checks", return_value={"test"}):
            self.watcher.poll()
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 0)

    def test_ci_job_mentioning_bot_name_stays_in_gate_and_does_not_satisfy_review(self):
        checks = {
            "test-greptile-integration": self.check("pass"),
            "macroscope-schema-check": self.check("pass", app="github-actions"),
        }
        self.wire_poll(self.pr(), checks)
        with patch.object(WATCH, "required_checks", return_value=set()):
            self.watcher.poll()
            self.watcher.poll()
        self.assertNotIn(f"bot:greptile:{self.head}", self.watcher.reported)
        self.assertNotIn(f"bot:macroscope:{self.head}", self.watcher.reported)

        # A failure in that CI job must fail the default CI gate.
        self.wire_poll(self.pr(), {"test-greptile-integration": self.check("fail")})
        with patch.object(WATCH, "required_checks", return_value=set()):
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 1)

    def test_in_progress_bot_summary_does_not_count_and_review_dismissal_emits(self):
        pr = self.pr()
        pr["comments"]["nodes"].append({
            "id": "wip", "url": "wip-url", "body": f"Reviewing commit {self.head[:7]}...",
            "author": {"login": "greptile-apps[bot]", "__typename": "Bot"},
        })
        self.wire_poll(pr, {})
        with patch.object(WATCH, "required_checks", return_value=set()):
            self.watcher.poll()
            self.watcher.poll()
        self.assertNotIn(f"bot:greptile:{self.head}", self.watcher.reported)

        # Dismissing a previously approved human review emits an event under any-change across restarts.
        approved = {"id": "rev1", "url": "rev-url", "state": "APPROVED", "body": "LGTM",
                    "commit": {"oid": self.head}, "author": {"login": "alice", "__typename": "User"}}
        self.watcher = WATCH.Watcher("owner/repo", 1, "any-change", 5)
        self.watcher.behind = Mock(return_value="")
        self.wire_poll(self.pr(reviews=[approved]), {})
        with patch.object(WATCH, "required_checks", return_value=set()):
            self.watcher.poll()
            self.watcher.save()
        self.watcher = WATCH.Watcher("owner/repo", 1, "any-change", 5)
        self.watcher.behind = Mock(return_value="")
        self.wire_poll(self.pr(reviews=[dict(approved, state="DISMISSED")]), {})
        output = StringIO()
        with patch.object(WATCH, "required_checks", return_value=set()), redirect_stdout(output):
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 0)
        self.assertIn("approved -> dismissed", output.getvalue())

    def test_green_with_no_ci_exits_after_two_stable_polls_and_zero_behind_is_quiet(self):
        self.watcher.until = "green"
        self.wire_poll(self.pr(), {})
        output = StringIO()
        with patch.object(WATCH, "required_checks", return_value=set()), redirect_stdout(output):
            self.watcher.poll()
            with self.assertRaises(SystemExit) as exited:
                self.watcher.poll()
        self.assertEqual(exited.exception.code, 0)
        self.assertIn("no CI checks reported", output.getvalue())

        watcher = WATCH.Watcher("owner/repo", 1, "green", 5)
        with patch.object(WATCH, "gh", return_value=Mock(stdout="0\n")):
            self.assertEqual(watcher.behind("main", "b" * 40, self.head), "")
        with patch.object(WATCH, "gh", return_value=Mock(stdout="2\n")):
            self.assertEqual(watcher.behind("main", "b" * 40, self.head), "; 2 commits behind main")


if __name__ == "__main__":
    unittest.main()
