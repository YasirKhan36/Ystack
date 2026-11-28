"""Install or roll back Ystack's native links and managed configuration."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
USER_HOME = Path.home()
MARKER_START = "<!-- Ystack managed start -->"
MARKER_END = "<!-- Ystack managed end -->"


def set_plugin_enabled(text, identifier, enabled):
    header = '[plugins."' + identifier + '"]'
    pattern = re.compile(r"(?m)^" + re.escape(header) + r"\s*$")
    match = pattern.search(text)
    value = "true" if enabled else "false"
    if not match:
        return text.rstrip() + "\n\n" + header + "\nenabled = " + value + "\n"
    next_section = re.search(r"(?m)^\[", text[match.end():])
    end = match.end() + next_section.start() if next_section else len(text)
    section = text[match.end():end]
    if re.search(r"(?m)^enabled\s*=", section):
        section = re.sub(r"(?m)^enabled\s*=.*$", "enabled = " + value, section)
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


# Always-loaded instruction files that point each harness at POLICY.md. Skills
# need only two roots: ~/.agents/skills is read by Codex, Cursor, Gemini CLI,
# OpenCode, GitHub Copilot CLI, and Pi; ~/.claude/skills is read by Claude Code.
# Harnesses other than Codex and Claude Code get a pointer only when their
# config folder already exists. Cursor keeps user rules in its settings, so it
# has no file here.
OPTIONAL_INSTRUCTIONS = [
    (".gemini", ".gemini/GEMINI.md"),
    (".config/opencode", ".config/opencode/AGENTS.md"),
    (".pi/agent", ".pi/agent/AGENTS.md"),
    (".copilot", ".copilot/copilot-instructions.md"),
]


def instruction_files():
    files = [USER_HOME / ".codex/AGENTS.md", USER_HOME / ".claude/CLAUDE.md"]
    for folder, relative in OPTIONAL_INSTRUCTIONS:
        if (USER_HOME / folder).is_dir():
            files.append(USER_HOME / relative)
    return files


def same_link(path, target):
    return path.is_symlink() and path.resolve() == target.resolve()


def overlapping_plugin_changes():
    changes = []
    codex_config = USER_HOME / ".codex/config.toml"
    original = codex_config.read_text() if codex_config.exists() else ""
    updated = original
    for identifier in ["superpowers@openai-curated-remote", "mattpocock-skills@openai-curated-remote"]:
        updated = set_plugin_enabled(updated, identifier, False)
    if original != updated:
        changes.append((codex_config, "text", updated))

    claude_settings = USER_HOME / ".claude/settings.json"
    original = json.loads(claude_settings.read_text()) if claude_settings.exists() else {}
    updated = json.loads(json.dumps(original))
    for key in updated.get("enabledPlugins", {}):
        if key.split("@")[0] in ["superpowers", "mattpocock-skills"]:
            updated["enabledPlugins"][key] = False
    if original != updated:
        changes.append((claude_settings, "text", json.dumps(updated, indent=2) + "\n"))
    return changes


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


def install(apply, *, profile="full", disable_overlapping_plugins=False):
    available = {path.parent.name: path.parent for path in ROOT.glob("skills/*/SKILL.md")}
    if not available:
        raise SystemExit("No skills found under skills/")
    try:
        names = profile_skill_names(ROOT, profile, available)
    except (KeyError, OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
    changes = []
    roots = []
    for root in [USER_HOME / ".agents/skills", USER_HOME / ".claude/skills"]:
        # One folder can be a link to the other; plan each physical folder once.
        if all(root.resolve() != seen.resolve() for seen in roots):
            roots.append(root)
    for skill_root in roots:
        for name in sorted(names):
            skill = available[name]
            path = skill_root / name
            if not same_link(path, skill):
                changes.append((path, "link", str(skill)))
        # Prune removed skills and standard links outside the selected profile.
        # Keep custom aliases that still resolve and links to other checkouts.
        if skill_root.is_dir():
            for path in sorted(skill_root.iterdir()):
                if path.is_symlink() and path.name not in names:
                    target = Path(os.path.normpath(path.parent / os.readlink(path)))
                    if target.parent == ROOT / "skills" and (
                        target.name == path.name or not (target / "SKILL.md").is_file()
                    ):
                        changes.append((path, "unlink", None))
    # Preserve the older human link and prune retired links owned by this checkout.
    legacy_root = USER_HOME / ".codex/skills"
    if all(legacy_root.resolve() != root.resolve() for root in roots):
        if "human" in names:
            path = legacy_root / "human"
            target = available["human"]
            if not same_link(path, target):
                changes.append((path, "link", str(target)))
        if legacy_root.is_dir():
            for path in sorted(legacy_root.iterdir()):
                if path.is_symlink():
                    target = Path(os.path.normpath(path.parent / os.readlink(path)))
                    if target.parent == ROOT / "skills" and not (target / "SKILL.md").is_file():
                        changes.append((path, "unlink", None))
    for path in instruction_files():
        original = path.read_text() if path.exists() else ""
        updated = instruction_pointer(original)
        if path.parent.name == ".claude":
            updated = updated.replace(MARKER_END, "@" + str(ROOT / "POLICY.md") + "\n" + MARKER_END)
        if original != updated:
            changes.append((path, "text", updated))
    plugin_changes = overlapping_plugin_changes() if disable_overlapping_plugins else []
    print("Profile", profile, "skills", len(names), "native roots", len(roots), "changes", len(changes) + len(plugin_changes))
    if not apply:
        for path, kind, _ in changes:
            print(kind, path)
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
                temporary = path.with_name(path.name + ".ystack-tmp")
                temporary.write_text(value)
                if path.exists():
                    shutil.copymode(path, temporary)
                temporary.replace(path)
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
    parser.add_argument(
        "--disable-overlapping-plugins",
        action="store_true",
        help="disable the Superpowers and Matt Pocock plugins in Codex and Claude Code",
    )
    arguments = parser.parse_args()
    if arguments.rollback:
        rollback(arguments.rollback)
    else:
        install(arguments.apply, profile=arguments.profile, disable_overlapping_plugins=arguments.disable_overlapping_plugins)
