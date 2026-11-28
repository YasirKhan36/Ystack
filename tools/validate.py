"""Check Ystack's skills, links, scripts, and native installation links."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

from install import HARNESSES, native_skill_roots, plugin_configurations, profile_skill_names, read_plugin_config, selected_harnesses

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--installed", action="store_true")
parser.add_argument("--profile", choices=("full", "lean"), default="full")
parser.add_argument("--harness", action="append", choices=HARNESSES, help="select a harness instead of detecting it; repeat as needed")
arguments = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
errors = []
warnings = []
skills = {path.parent.name: path for path in sorted((ROOT / "skills").glob("*/SKILL.md"))}


def check(condition, message):
    if not condition:
        errors.append(message)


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
    check(bool(re.search(r"(?m)^description:\s*\S", header)), "Missing description " + name)
    check("disable-model-invocation: true" not in header, "Implicit invocation disabled " + name)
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
documents = sorted(ROOT.glob("*.md")) + [ROOT / "shared/runtime.md"]
documents += sorted((ROOT / "docs").rglob("*.md")) + sorted(p for p in (ROOT / "skills").rglob("*.md") if not p.is_symlink())
for document in documents:
    body = re.sub(r"```.*?```", "", document.read_text(), flags=re.DOTALL)
    body = re.sub(r"`[^`\n]*`", "", body)
    for target in re.findall(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)\)", body):
        if target.startswith(("http:", "https:", "mailto:", "#", "skill:")):
            continue
        target = unquote(target.split("#")[0]).strip("<>")
        if not target or any(character in target for character in "{}*<>"):
            continue
        check((document.parent / target).exists(), str(document.relative_to(ROOT)) + " links to missing " + target)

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

if arguments.installed:
    harnesses = selected_harnesses(arguments.harness, home=Path.home())
    check(bool(harnesses), "No harness configuration directories found. Select a harness with --harness.")
    for _, path, parse in plugin_configurations(harnesses, home=Path.home()):
        try:
            read_plugin_config(path, parse)
        except ValueError as error:
            errors.append(str(error))
    try:
        selected = profile_skill_names(ROOT, arguments.profile, skills)
    except (KeyError, OSError, ValueError) as error:
        errors.append(str(error))
    else:
        for folder in native_skill_roots(harnesses, home=Path.home()):
            for name, path in skills.items():
                candidate = folder / name
                linked = candidate.resolve() == path.parent.resolve()
                if name in selected:
                    check(linked, "Native source mismatch " + str(candidate))
                else:
                    check(not linked, "Unexpected skill for " + arguments.profile + " profile: " + str(candidate))

result = {"skills": len(skills), "errors": errors, "warnings": warnings}
print(json.dumps(result, indent=2))
sys.exit(bool(errors))
