#!/usr/bin/env python3
"""Check the current branch and outgoing commits for model or tool attribution."""

import argparse
from pathlib import Path
import re
import subprocess

POLICY = Path(__file__).resolve().parents[3] / "POLICY.md"
MODEL = r"(?:aider|anthropic|chatgpt|claude|codex|copilot|cursor|deepseek|gemini|gpt|grok|openai|opencode|qwen|t3[ -]?code|windsurf)"
BRANCH = re.compile(rf"{MODEL}(?=[-._/]|$)", re.IGNORECASE)
CO_AUTHOR = re.compile(r"^\s*co-authored-by:\s*(.*)$", re.IGNORECASE)
MODEL_IDENTITY = re.compile(rf"\b{MODEL}\b", re.IGNORECASE)
GENERATED = re.compile(r"^\s*(?:🤖\s*)?generated with\b", re.IGNORECASE)
ATTRIBUTION_NONE = re.compile(r"^-\s+\*\*Attribution:\*\*\s+none\b", re.IGNORECASE | re.MULTILINE)


def git(*args):
    return subprocess.check_output(["git", *args], text=True, errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="base ref or commit to exclude (use the fetched PR base)")
    parser.add_argument(
        "--attribution", choices=("none", "allow"),
        help="override Ystack POLICY.md for this project: none runs the check, allow skips it. "
             "By default the check runs when POLICY.md sets Attribution to none.",
    )
    args = parser.parse_args()
    try:
        strict = args.attribution == "none" or (
            args.attribution is None and POLICY.is_file() and ATTRIBUTION_NONE.search(POLICY.read_text())
        )
        if not strict:
            return 0
        branch = git("symbolic-ref", "HEAD").strip().removeprefix("refs/heads/")
        base = git("rev-parse", "--verify", "--end-of-options", f"{args.base}^{{commit}}").strip()
        log = git(
            "log", "--no-show-signature", "--no-notes", "--no-color",
            "-z", "--format=%h%x00%B", f"{base}..HEAD", "--",
        )
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")

    findings = []
    if BRANCH.match(branch):
        findings.append(f"branch: {branch}")
    records = iter(log.split("\0"))
    for commit, message in zip(records, records):
        for line in message.splitlines():
            co_author = CO_AUTHOR.match(line)
            if GENERATED.match(line) or (co_author and MODEL_IDENTITY.search(co_author[1])):
                findings.append(f"{commit}: {line.strip()}")
    if findings:
        parser.exit(1, "Disallowed attribution:\n" + "\n".join(findings) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
