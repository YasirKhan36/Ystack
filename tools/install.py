"""Install or roll back Ystack's native links and managed configuration."""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
USER_HOME = Path.home()
MARKER_START = "<!-- Ystack managed start -->"
MARKER_END = "<!-- Ystack managed end -->"


def disable_toml_plugin(text, identifier, expected):
    key = re.escape(identifier)
    plugin = rf"""(?:"{key}"|'{key}')"""
    plugins = r"""(?:plugins|"plugins"|'plugins')"""
    enabled = r"""(?:enabled|"enabled"|'enabled')"""

    # Try local edits and accept only one with exactly the expected TOML meaning.
    # This preserves comments, layout, and unfamiliar settings.
    def matches(candidate):
        try:
            return tomllib.loads(candidate) == expected
        except ValueError:
            return False

    assignment = re.compile(rf"""{enabled}[ \t]*=[ \t]*(true)(?=[ \t]*(?:[#,}}\r\n]|$))""")
    for match in assignment.finditer(text):
        candidate = text[:match.start(1)] + "false" + text[match.end(1):]
        if matches(candidate):
            return candidate

    table = re.compile(rf"(?m)^[ \t]*\[[ \t]*{plugins}[ \t]*\.[ \t]*{plugin}[ \t]*\][^\n]*$")
    match = table.search(text)
    if match:
        candidate = text[:match.end()] + "\nenabled = false" + text[match.end():]
        if matches(candidate):
            return candidate

    inline = re.compile(rf"{plugin}[ \t]*=[ \t]*\{{[ \t]*")
    for match in inline.finditer(text):
        separator = "" if text.startswith("}", match.end()) else ", "
        candidate = text[:match.end()] + "enabled = false" + separator + text[match.end():]
        if matches(candidate):
            return candidate

    dotted = re.compile(rf"(?m)^[ \t]*(?:{plugins}[ \t]*\.[ \t]*)?{plugin}[ \t]*\.")
    for match in dotted.finditer(text):
        candidate = text[:match.start()] + match[0] + "enabled = false\n" + text[match.start():]
        if matches(candidate):
            return candidate

    candidate = text.rstrip() + f'\n\n[plugins."{identifier}"]\nenabled = false\n'
    if matches(candidate):
        return candidate
    raise ValueError(f"cannot safely disable {identifier} without changing unrelated settings")


def instruction_pointer(text, *, root=None, claude=False):
    policy = (ROOT if root is None else root) / "POLICY.md"
    managed = (
        MARKER_START + "\n"
        "Ystack is the shared skill collection for this user. Read "
        + str(policy)
        + " when selecting workflows or delegating work. Use installed Ystack skills "
        "implicitly when their descriptions match the request. Read the council roster "
        "in the policy when convening a council. Existing user authorization governs the workflow. "
        "When the project folder (for a git worktree, the main worktree) has an enabled "
        "`.ystack/companion.md` board, follow the Ystack companion skill in every session.\n"
        + (f"@{policy}\n" if claude else "")
        + MARKER_END
    )
    starts, ends = text.count(MARKER_START), text.count(MARKER_END)
    if starts or ends:
        if starts != 1 or ends != 1 or text.index(MARKER_START) > text.index(MARKER_END):
            raise ValueError("invalid Ystack managed block: expected one start marker followed by one end marker")
        start = text.index(MARKER_START)
        end = text.index(MARKER_END) + len(MARKER_END)
        return text[:start] + managed + text[end:]
    return text.rstrip() + ("\n\n" if text.strip() else "") + managed + "\n"


# Cursor keeps user rules in its settings, so it has no instruction file here.
HARNESSES = {
    "codex": (".codex", ".codex/AGENTS.md"),
    "claude": (".claude", ".claude/CLAUDE.md"),
    "cursor": (".cursor", None),
    "gemini": (".gemini", ".gemini/GEMINI.md"),
    "opencode": (".config/opencode", ".config/opencode/AGENTS.md"),
    "pi": (".pi/agent", ".pi/agent/AGENTS.md"),
    "copilot": (".copilot", ".copilot/copilot-instructions.md"),
}


def selected_harnesses(explicit=None, *, home=None):
    if explicit:
        return set(explicit)
    home = USER_HOME if home is None else home
    return {name for name, (folder, _) in HARNESSES.items() if (home / folder).is_dir()}


def native_skill_roots(harnesses, *, home=None):
    home = USER_HOME if home is None else home
    roots = []
    for harness in sorted(harnesses):
        root = home / (".claude/skills" if harness == "claude" else ".agents/skills")
        if all(root.resolve() != seen.resolve() for seen in roots):
            roots.append(root)
    return roots


def same_link(path, target):
    return path.is_symlink() and path.resolve() == target.resolve()


def plugin_configurations(harnesses, *, home=None):
    home = USER_HOME if home is None else home
    if "codex" in harnesses:
        yield "codex", home / ".codex/config.toml", tomllib.loads
    if "claude" in harnesses:
        yield "claude", home / ".claude/settings.json", json.loads


def read_plugin_config(path, parse):
    try:
        original = path.read_text() if path.exists() else ""
        data = parse(original) if path.exists() else {}
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a configuration object")
    return original, data


def overlapping_plugin_changes(harnesses):
    changes = []
    for harness, path, parse in plugin_configurations(harnesses):
        if not path.is_file():
            continue
        original, expected = read_plugin_config(path, parse)
        updated = original
        if harness == "codex":
            plugins = expected.get("plugins", {})
            if not isinstance(plugins, dict):
                raise ValueError(f"{path}: expected a plugins table")
            for identifier in ("superpowers@openai-curated-remote", "mattpocock-skills@openai-curated-remote"):
                plugin = plugins.get(identifier)
                if isinstance(plugin, dict) and plugin.get("enabled") is not False:
                    plugin["enabled"] = False
                    try:
                        updated = disable_toml_plugin(updated, identifier, expected)
                    except ValueError as error:
                        raise ValueError(f"{path}: {error}") from error
        else:
            plugins = expected.get("enabledPlugins", {})
            if not isinstance(plugins, dict):
                raise ValueError(f"{path}: expected an enabledPlugins object")
            for key in plugins:
                if key.split("@")[0] in ("superpowers", "mattpocock-skills") and plugins[key] is not False:
                    plugins[key] = False
                    updated = json.dumps(expected, indent=2) + "\n"
        if updated != original:
            try:
                if parse(updated) != expected:
                    raise ValueError("proposed edit would change unrelated settings")
            except ValueError as error:
                raise ValueError(f"{path}: cannot safely edit plugin configuration: {error}") from error
            changes.append((path, "text", updated))
    return changes


def checkout_link(path, *, root=None):
    if not path.is_symlink():
        return None
    target = Path(os.path.normpath(path.parent / os.readlink(path)))
    return target if target.parent.resolve() == ((ROOT if root is None else root) / "skills").resolve() else None


def profile_skill_names(root, profile, available):
    if profile == "full":
        return set(available)
    profiles = json.loads((root / "profiles.json").read_text())
    if not isinstance(profiles, dict):
        raise ValueError("profiles.json must contain a profile object")
    names = profiles.get(profile)
    if not isinstance(names, list) or not names or any(not isinstance(name, str) for name in names):
        raise ValueError(f"The {profile} list in profiles.json must contain skill names")
    missing = set(names) - set(available)
    if missing:
        raise ValueError(f"Unknown skills in the {profile} list in profiles.json: {sorted(missing)}")
    if len(set(names)) != len(names):
        raise ValueError(f"Duplicate skills in the {profile} list in profiles.json")
    return set(names)


def install(apply, *, profile="full", disable_overlapping_plugins=False, harnesses=None, replace_existing_skills=False):
    available = {path.parent.name: path.parent for path in ROOT.glob("skills/*/SKILL.md")}
    if not available:
        raise SystemExit("No skills found under skills/")
    try:
        names = profile_skill_names(ROOT, profile, available)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    harnesses = selected_harnesses(harnesses)
    if not harnesses:
        raise SystemExit("No harness configuration directories found. Select a harness with --harness.")
    changes = []
    replacements = set()
    skipped = []
    roots = native_skill_roots(harnesses)

    def plan_link(path, skill):
        if same_link(path, skill):
            return
        if os.path.lexists(path) and checkout_link(path) is None:
            if not replace_existing_skills:
                skipped.append(path)
                return
            replacements.add(path)
        changes.append((path, "link", str(skill)))

    for skill_root in roots:
        for name in sorted(names):
            plan_link(skill_root / name, available[name])
        # Prune removed skills and standard links outside the selected profile.
        # Keep custom aliases that still resolve and links to other checkouts.
        if skill_root.is_dir():
            for path in sorted(skill_root.iterdir()):
                if path.name not in names:
                    target = checkout_link(path)
                    if target is not None and (
                        target.name == path.name or not (target / "SKILL.md").is_file()
                    ):
                        changes.append((path, "unlink", None))
    # Prune retired links owned by this checkout from the old Codex root.
    legacy_root = USER_HOME / ".codex/skills"
    if "codex" in harnesses and all(legacy_root.resolve() != root.resolve() for root in roots):
        if legacy_root.is_dir():
            for path in sorted(legacy_root.iterdir()):
                target = checkout_link(path)
                if target is not None and not (target / "SKILL.md").is_file():
                    changes.append((path, "unlink", None))
    try:
        for harness in sorted(harnesses):
            _, relative = HARNESSES[harness]
            if relative is None:
                continue
            path = USER_HOME / relative
            try:
                original = path.read_text() if path.exists() else ""
                updated = instruction_pointer(original, claude=harness == "claude")
                if original != updated:
                    target = path.resolve(strict=True) if path.is_symlink() else path
                    changes.append((target, "text", updated))
            except (OSError, ValueError) as error:
                raise ValueError(f"{path}: {error}") from error
        plugin_changes = overlapping_plugin_changes(harnesses) if disable_overlapping_plugins else []
        plugin_changes = [
            (path.resolve(strict=True) if path.is_symlink() else path, kind, value)
            for path, kind, value in plugin_changes
        ]
        text_paths = [path.resolve() for path, kind, _ in changes + plugin_changes if kind == "text"]
        if len(set(text_paths)) != len(text_paths):
            raise ValueError("Configuration paths share an installation target")
    except (OSError, RuntimeError, ValueError) as error:
        raise SystemExit(str(error)) from error
    print("Profile", profile, "skills", len(names), "native roots", len(roots), "changes", len(changes) + len(plugin_changes))
    for path in skipped:
        print("skipped: existing personal skill", path)
    if not apply:
        for path, kind, _ in changes:
            print("replace existing skill with link" if path in replacements else kind, path)
        for path, _, _ in plugin_changes:
            print("disable overlapping Superpowers and Matt Pocock plugins in", path)
        return
    changes.extend(plugin_changes)
    if not changes:
        print("Ystack installation already matches its source")
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup_root = ROOT / "backups" / stamp
    backup_root.mkdir(parents=True, mode=0o700)
    record = {"createdAt": stamp, "root": str(ROOT), "changes": []}
    record_path = backup_root / "installation.json"
    try:
        for index, (path, kind, value) in enumerate(changes):
            existed = os.path.lexists(path)
            entry = {"path": str(path), "kind": kind, "existed": existed}
            if existed:
                backup = backup_root / str(index)
                if path.is_symlink():
                    backup.symlink_to(os.readlink(path))
                elif path.is_dir():
                    shutil.copytree(path, backup, symlinks=True)
                else:
                    shutil.copy2(path, backup)
                entry["backup"] = str(backup)
            record["changes"].append(entry)
            write_text_atomically(record_path, json.dumps(record, indent=2) + "\n")
            path.parent.mkdir(parents=True, exist_ok=True)
            if kind == "unlink":
                path.unlink()
            elif kind == "link":
                if path.is_symlink() or path.is_file():
                    path.unlink()
                elif path.is_dir():
                    shutil.rmtree(path)
                path.symlink_to(value)
                entry["installedTarget"] = value
            else:
                write_text_atomically(path, value)
                entry["installedHash"] = hashlib.sha256(path.read_bytes()).hexdigest()
            write_text_atomically(record_path, json.dumps(record, indent=2) + "\n")
        write_text_atomically(ROOT / "installation.json", json.dumps({"record": str(record_path)}, indent=2) + "\n")
    except BaseException:
        restore_changes(record)
        raise
    print("Installed. Rollback record", record_path)


def write_text_atomically(path, value):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".ystack-", delete=False
    ) as file:
        temporary = Path(file.name)
        try:
            file.write(value)
            file.close()
            if path.exists():
                shutil.copymode(path, temporary)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def rollback(record_path):
    record = json.loads(record_path.read_text())
    for entry in reversed(record["changes"]):
        path = Path(entry["path"])
        if entry["kind"] == "unlink" and os.path.lexists(path):
            raise SystemExit("Path changed after installation, inspect before rollback: " + str(path))
        if entry["kind"] == "link" and not same_link(path, Path(entry["installedTarget"])):
            raise SystemExit("Path changed after installation, inspect before rollback: " + str(path))
        if entry["kind"] == "text" and (
            path.is_symlink() or not path.is_file()
            or hashlib.sha256(path.read_bytes()).hexdigest() != entry["installedHash"]
        ):
            raise SystemExit("File changed after installation, inspect before rollback: " + str(path))
    restore_changes(record)
    print("Restored", record_path)


def replace_restored_path(staged, path):
    if not os.path.lexists(path) or not any(
        candidate.is_dir() and not candidate.is_symlink() for candidate in (staged, path)
    ):
        os.replace(staged, path)
        return

    # A directory cannot atomically replace a symlink, file, or nonempty directory.
    parked_dir = Path(tempfile.mkdtemp(dir=path.parent, prefix=".ystack-"))
    parked = parked_dir / "previous"
    try:
        path.rename(parked)
    except BaseException:
        parked_dir.rmdir()
        raise
    try:
        os.replace(staged, path)
    except BaseException:
        parked.rename(path)
        parked_dir.rmdir()
        raise
    shutil.rmtree(parked_dir)


def restore_changes(record):
    restores = []
    for entry in reversed(record["changes"]):
        path = Path(entry["path"])
        backup = None
        if entry["existed"]:
            backup_path = entry.get("backup")
            if not backup_path or not os.path.lexists(backup_path):
                raise SystemExit(f"Missing rollback backup for {path}: {backup_path or 'no backup recorded'}")
            backup = Path(backup_path)
        restores.append((path, backup))

    with ExitStack() as staging:
        staged_restores = []
        for path, backup in restores:
            if backup is None:
                staged_restores.append((path, None))
                continue
            directory = staging.enter_context(tempfile.TemporaryDirectory(dir=path.parent, prefix=".ystack-"))
            staged = Path(directory) / "restore"
            if backup.is_symlink():
                staged.symlink_to(os.readlink(backup))
            elif backup.is_dir():
                shutil.copytree(backup, staged, symlinks=True)
            else:
                shutil.copy2(backup, staged)
            staged_restores.append((path, staged))

        for path, staged in staged_restores:
            if staged is not None:
                replace_restored_path(staged, path)
            elif path.is_symlink() or path.is_file():
                path.unlink()
            elif path.is_dir():
                shutil.rmtree(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--rollback", type=Path)
    parser.add_argument("--profile", choices=("full", "lean"), default="full", help="choose which skills to link")
    parser.add_argument("--harness", action="append", choices=HARNESSES, help="select a harness instead of detecting it; repeat as needed")
    parser.add_argument("--replace-existing-skills", action="store_true", help="back up and replace personal skills with matching names")
    parser.add_argument(
        "--disable-overlapping-plugins",
        action="store_true",
        help="disable the Superpowers and Matt Pocock plugins in Codex and Claude Code",
    )
    arguments = parser.parse_args()
    if arguments.rollback:
        rollback(arguments.rollback)
    else:
        install(
            arguments.apply,
            profile=arguments.profile,
            disable_overlapping_plugins=arguments.disable_overlapping_plugins,
            harnesses=arguments.harness,
            replace_existing_skills=arguments.replace_existing_skills,
        )
