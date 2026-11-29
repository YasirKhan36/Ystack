"""Check Ystack's skills, links, scripts, and native installation links."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

from install import (
    HARNESSES, available_profiles, checkout_link, instruction_pointer, native_skill_roots,
    plugin_configurations, profile_skill_names, read_plugin_config, selected_harnesses,
)

ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--installed", action="store_true")
parser.add_argument("--profile", choices=available_profiles(ROOT), default="full")
parser.add_argument("--harness", action="append", choices=HARNESSES, help="select a harness instead of detecting it; repeat as needed")
arguments = parser.parse_args()

errors = []
warnings = []
skills = {path.parent.name: path for path in sorted((ROOT / "skills").glob("*/SKILL.md"))}


def check(condition, message):
    if not condition:
        errors.append(message)


def heading_slug(text):
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text


_anchor_cache = {}


def anchors_for(path):
    resolved = path.resolve()
    if resolved not in _anchor_cache:
        counts = {}
        anchors = set()
        body = re.sub(r"```.*?```", "", resolved.read_text(), flags=re.DOTALL)
        for match in re.finditer(r"(?m)^#{1,6}\s+(.+)$", body):
            slug = heading_slug(match.group(1))
            if not slug:
                continue
            if slug in counts:
                counts[slug] += 1
                anchors.add(f"{slug}-{counts[slug]}")
            else:
                counts[slug] = 0
                anchors.add(slug)
        _anchor_cache[resolved] = anchors
    return _anchor_cache[resolved]


for name, path in skills.items():
    text = path.read_text()
    check(bool(re.fullmatch(r"[a-z0-9-]{1,64}", name)), "Invalid directory name " + name)
    check(text.startswith("---\n"), "Missing frontmatter " + name)
    parts = text.split("---", 2)
    if len(parts) < 3:
        errors.append("Unclosed frontmatter " + name)
        continue
    header = parts[1]
    match = re.search(r"(?m)^name:\s*['\"]?([a-z0-9-]+)['\"]?\s*$", header)
    check(match is not None and match.group(1) == name, "Frontmatter name mismatch " + name)
    desc_match = re.search(r"(?m)^description:\s*(\S.*)$", header)
    check(desc_match is not None, "Missing description " + name)
    if desc_match is not None:
        desc_text = desc_match.group(1).strip().strip('"').strip("'")
        if len(desc_text) > 250:
            warnings.append(f"{name} description is {len(desc_text)} characters (recommended <= 250)")
    check("disable-model-invocation: true" not in header, "Implicit invocation disabled " + name)
    check("\n**Reply:** " in text, name + " must end with a **Reply:** line")
    metadata = path.parent / "agents/openai.yaml"
    if metadata.exists():
        check("allow_implicit_invocation: false" not in metadata.read_text(), "Implicit Codex selection disabled " + name)
    # Explicit Markdown resources in the entrypoint must be reachable. Literal
    # paths in fenced examples are checked separately by the native workflow.
    body = re.sub(r"```.*?```", "", parts[2], flags=re.DOTALL)
    for target in re.findall(r"(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)", body):
        if target.startswith(("http:", "https:", "mailto:", "#", "skill:")):
            continue
        target = unquote(target.split("#")[0]).strip("<>")
        if any(character in target for character in ["{", "}", "*"]) or not target:
            continue
        check((path.parent / target).exists(), name + " has missing resource " + target)
    # Only skills that delegate, open PRs, or use harness tools link the shared
    # runtime. A link that exists must point at the one shared copy.
    runtime = path.parent / "references/ystack-runtime.md"
    if runtime.exists() or runtime.is_symlink():
        check(runtime.resolve() == (ROOT / "shared/runtime.md").resolve(), name + " runtime reference diverged")
        outside = path.parent / "references/ystack-runtime-outside.md"
        check(outside.resolve() == (ROOT / "shared/ystack-runtime-outside.md").resolve(), name + " needs references/ystack-runtime-outside.md linked to the shared copy")

# Calls and reflexes are a design rule. POLICY.md names the calls; every other
# skill is a reflex. A call triggers only on the user's request, and the README
# lists each kind in its own table.
policy_text = (ROOT / "POLICY.md").read_text()
calls_line = re.search(r"(?m)^- \*\*Calls\*\*.*$", policy_text)
check(calls_line is not None, "POLICY.md must list the calls")
calls = set(re.findall(r"`([a-z0-9-]+)`", calls_line.group(0))) if calls_line else set()
for name in sorted(calls - set(skills)):
    errors.append("POLICY.md lists unknown call " + name)
readme_text = (ROOT / "README.md").read_text()
def table_skills(heading):
    section = re.search(r"(?ms)^## " + heading + r"\n(.*?)(?=^## )", readme_text)
    return set(re.findall(r"(?m)^\| \[`([a-z0-9-]+)`\]", section.group(1))) if section else set()
check(table_skills("Calls") == calls, "README Calls table must list exactly the calls in POLICY.md")
check(table_skills("Reflexes") == set(skills) - calls, "README Reflexes table must list exactly the other skills")
for name in sorted(calls & set(skills)):
    header = skills[name].read_text().split("---", 2)[1]
    description = re.search(r"(?m)^description:\s*(.*)$", header)
    check(description is not None and "the user" in description.group(1), "Call " + name + " must trigger only on the user's request")
    check("\n**Always:** " in skills[name].read_text(), "Call " + name + " must state its guarantees in an **Always:** line")

# The README is the catalog. A skill it never mentions is easy to miss.
readme = (ROOT / "README.md").read_text()
for name in skills:
    if "`" + name + "`" not in readme:
        warnings.append("README.md never mentions `" + name + "`")

# Codex shows short_description in its skill list and cuts it off when long.
for name, path in skills.items():
    metadata = path.parent / "agents/openai.yaml"
    found = re.search(r'(?m)^\s*short_description:\s*"(.*)"\s*$', metadata.read_text()) if metadata.exists() else None
    check(found is not None and 0 < len(found.group(1)) <= 80, name + " needs agents/openai.yaml with a short_description of at most 80 characters")

# Links in every Markdown file people or agents read, outside code fences.
documents = sorted(ROOT.glob("*.md")) + [p for p in (ROOT / "shared/runtime.md", ROOT / "shared/ystack-runtime-outside.md") if p.exists()]
documents += sorted((ROOT / "docs").rglob("*.md")) + sorted(p for p in (ROOT / "skills").rglob("*.md") if not p.is_symlink())
for document in documents:
    body = re.sub(r"```.*?```", "", document.read_text(), flags=re.DOTALL)
    body = re.sub(r"`[^`\n]*`", "", body)
    for target in re.findall(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)\)", body):
        if target.startswith(("http:", "https:", "mailto:", "skill:")):
            continue
        file_part, has_hash, fragment = target.partition("#")
        file_part = unquote(file_part).strip("<>")
        fragment = unquote(fragment).strip("<>")
        if any(character in file_part for character in "{}*<>"):
            continue
        if not file_part and not has_hash:
            continue
        dest = document if not file_part else (document.parent / file_part)
        if not dest.exists():
            errors.append(str(document.relative_to(ROOT)) + " links to missing " + target)
        elif has_hash and fragment and dest.is_file() and dest.suffix == ".md":
            check(
                fragment in anchors_for(dest),
                f"{document.relative_to(ROOT)} links to missing anchor #{fragment} in {file_part or document.name}",
            )

node_binary = shutil.which("node")
js_files = [
    path for path in sorted((ROOT / "skills").rglob("*"))
    if path.is_file() and path.suffix in (".js", ".cjs")
]
if js_files and not node_binary and os.environ.get("CI"):
    errors.append("Node.js is required in CI to syntax-check JS/CJS skill scripts")

for path in (ROOT / "skills").rglob("*"):
    if path.is_file() and not path.suffix and path.read_bytes()[:2] == b"#!":
        first = path.read_text().splitlines()[0]
        if "python" in first:
            try:
                compile(path.read_text(), str(path), "exec")
            except SyntaxError as error:
                errors.append(str(error))
        elif "sh" in first:
            result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
            check(result.returncode == 0, "Shell syntax error " + str(path.relative_to(ROOT)) + " " + result.stderr.strip())
    if path.is_symlink():
        check(path.exists(), "Broken symlink " + str(path.relative_to(ROOT)))
    if path.is_file() and path.suffix == ".sh":
        result = subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)
        check(result.returncode == 0, "Shell syntax error " + str(path.relative_to(ROOT)) + " " + result.stderr.strip())
    if path.is_file() and path.suffix == ".py":
        try:
            compile(path.read_text(), str(path), "exec")
        except SyntaxError as error:
            errors.append(str(error))
    if path.is_file() and path.suffix in (".js", ".cjs") and node_binary:
        result = subprocess.run([node_binary, "--check", str(path)], capture_output=True, text=True)
        check(result.returncode == 0, "JavaScript syntax error " + str(path.relative_to(ROOT)) + " " + result.stderr.strip())

try:
    lean = profile_skill_names(ROOT, "lean", skills)
except (OSError, ValueError) as error:
    errors.append(str(error))
    lean = None

if lean is not None and "| Lean |" in readme_text:
    readme_lean = {
        match.group(1)
        for match in re.finditer(r"(?m)^\|\s*\[`([a-z0-9-]+)`\]\([^)]+\)\s*\|[^|]+\|\s*([^|]*)\|", readme_text)
        if "✓" in match.group(2)
    }
    check(readme_lean == lean, f"README Lean checkmarks ({sorted(readme_lean)}) must match profiles.json lean ({sorted(lean)})")

collisions = []
if arguments.installed:
    home = Path.home()
    harnesses = selected_harnesses(arguments.harness, home=home)
    check(bool(harnesses), "No harness configuration directories found. Select a harness with --harness.")
    for harness in sorted(harnesses):
        _, relative = HARNESSES[harness]
        if relative is None:
            continue
        path = home / relative
        try:
            text = path.read_text()
            expected = instruction_pointer(text, root=ROOT, claude=harness == "claude")
        except (OSError, ValueError) as error:
            errors.append(f"Global policy pointer in {path}: {error}")
        else:
            check(text == expected, f"Missing or outdated global policy pointer in {path}")
    for _, path, parse in plugin_configurations(harnesses, home=home):
        try:
            read_plugin_config(path, parse)
        except ValueError as error:
            errors.append(str(error))
    selected = profile_skill_names(ROOT, arguments.profile, skills) if arguments.profile != "full" else skills
    if selected is not None:
        for folder in native_skill_roots(harnesses, home=home):
            for name, path in skills.items():
                candidate = folder / name
                own_link = checkout_link(candidate, root=ROOT)
                linked = own_link is not None and candidate.resolve() == path.parent.resolve()
                if name in selected:
                    if (candidate.exists() or candidate.is_symlink()) and not linked and own_link is None:
                        collisions.append(str(candidate))
                    else:
                        check(linked, "Native source mismatch " + str(candidate))
                else:
                    check(not linked, "Unexpected skill for " + arguments.profile + " profile: " + str(candidate))

result = {"skills": len(skills), "errors": errors, "warnings": warnings}
if arguments.installed:
    result["preserved_collisions"] = collisions
print(json.dumps(result, indent=2))
sys.exit(bool(errors))
