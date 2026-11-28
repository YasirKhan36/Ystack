"""Install or roll back Ystack's native links and managed configuration."""

import argparse
from datetime import datetime, timezone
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


def set_plugin_enabled(text, identifier, enabled):
    header = '[plugins."' + identifier + '"]'
    key = re.escape(identifier)
    pattern = re.compile(
        rf"""(?m)^[ \t]*\[[ \t]*(?:plugins|"plugins"|'plugins')[ \t]*\.[ \t]*(?:"{key}"|'{key}')[ \t]*\][ \t]*(?:\#[^\n]*)?$"""
    )
    match = pattern.search(text)
    value = "true" if enabled else "false"
    if not match:
        return text.rstrip() + "\n\n" + header + "\nenabled = " + value + "\n"
    next_section = re.search(r"(?m)^[ \t]*\[", text[match.end():])
    end = match.end() + next_section.start() if next_section else len(text)
    section = text[match.end():end]
    assignment = re.compile(r"""(?m)^([ \t]*(?:enabled|"enabled"|'enabled')[ \t]*=[ \t]*)(?:true|false)(?=[ \t]*(?:#.*)?$)""")
    if assignment.search(section):
        section = assignment.sub(lambda match: match[1] + value, section)
    else:
        section = "\nenabled = " + value + "\n" + section.lstrip("\n")
    return text[:match.end()] + section + text[end:]


def instruction_pointer(text):
    managed = (
        MARKER_START + "\n"
        "Ystack is the shared skill collection for this user. Read "
        + str(ROOT / "POLICY.md")
        + " when selecting workflows or delegating work. Use installed Ystack skills "
        "implicitly when their descriptions match the request. Read the council roster "
        "in the policy when convening a council. Existing user authorization governs the workflow. "
        "When the project folder (for a git worktree, the main worktree) has an enabled "
        "`.ystack/companion.md` board, follow the Ystack companion skill in every session.\n"
        + MARKER_END
    )
    if MARKER_START in text:
        pattern = re.escape(MARKER_START) + r".*?" + re.escape(MARKER_END)
        return re.sub(pattern, lambda match: managed, text, flags=re.DOTALL)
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
                    updated = set_plugin_enabled(updated, identifier, False)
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


def checkout_link(path):
    if not path.is_symlink():
        return None
    target = Path(os.path.normpath(path.parent / os.readlink(path)))
    return target if target.parent.resolve() == (ROOT / "skills").resolve() else None


def profile_skill_names(root, profile, available):
    if profile == "full":
        return set(available)
    names = json.loads((root / "profiles.json").read_text())[profile]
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
    except (KeyError, OSError, ValueError) as error:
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
    # Preserve the older human link and prune retired links owned by this checkout.
    legacy_root = USER_HOME / ".codex/skills"
    if "codex" in harnesses and all(legacy_root.resolve() != root.resolve() for root in roots):
        if "human" in names:
            path = legacy_root / "human"
            target = available["human"]
            plan_link(path, target)
        if legacy_root.is_dir():
            for path in sorted(legacy_root.iterdir()):
                target = checkout_link(path)
                if target is not None and not (target / "SKILL.md").is_file():
                    changes.append((path, "unlink", None))
    for harness in sorted(harnesses):
        _, relative = HARNESSES[harness]
        if relative is None:
            continue
        path = USER_HOME / relative
        original = path.read_text() if path.exists() else ""
        updated = instruction_pointer(original)
        if path.parent.name == ".claude":
            updated = updated.replace(MARKER_END, "@" + str(ROOT / "POLICY.md") + "\n" + MARKER_END)
        if original != updated:
            changes.append((path, "text", updated))
    try:
        plugin_changes = overlapping_plugin_changes(harnesses) if disable_overlapping_plugins else []
    except ValueError as error:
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
            record_path.write_text(json.dumps(record, indent=2) + "\n")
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
                import hashlib
                entry["installedHash"] = hashlib.sha256(path.read_bytes()).hexdigest()
            record_path.write_text(json.dumps(record, indent=2) + "\n")
    except BaseException:
        rollback(record_path, check_current=False)
        raise
    (ROOT / "installation.json").write_text(json.dumps({"record": str(record_path)}, indent=2) + "\n")
    print("Installed. Rollback record", record_path)


def rollback(record_path, check_current=True):
    import hashlib
    record = json.loads(record_path.read_text())
    for entry in reversed(record["changes"]):
        path = Path(entry["path"])
        if check_current:
            if entry["kind"] == "unlink" and os.path.lexists(path):
                raise SystemExit("Path changed after installation, inspect before rollback: " + str(path))
            if entry["kind"] == "link" and not same_link(path, Path(entry["installedTarget"])):
                raise SystemExit("Path changed after installation, inspect before rollback: " + str(path))
            if entry["kind"] == "text" and (
                not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry["installedHash"]
            ):
                raise SystemExit("File changed after installation, inspect before rollback: " + str(path))
    for entry in reversed(record["changes"]):
        path = Path(entry["path"])
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)
        if entry["existed"]:
            backup = Path(entry["backup"])
            if backup.is_symlink():
                path.symlink_to(os.readlink(backup))
            elif backup.is_dir():
                shutil.copytree(backup, path, symlinks=True)
            else:
                shutil.copy2(backup, path)
    print("Restored", record_path)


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
