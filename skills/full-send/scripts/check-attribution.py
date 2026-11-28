#!/usr/bin/env python3
"""Check the current branch and outgoing commits for model or tool attribution."""

import argparse
from pathlib import Path
import re
import subprocess

POLICY = Path(__file__).resolve().parents[3] / "POLICY.md"
MODEL = r"(?:aider|anthropic|chatgpt|claude|codex|copilot|cursor|deepseek|gemini|gpt|grok|openai|opencode|qwen|t3[ -]?code|windsurf)"
# Ambiguous product terms such as "cursor" can describe the change itself.
BRANCH = re.compile(
    r"(?:chatgpt|claude|codex|copilot|cursor-ai|deepseek|gemini|gpt|grok|openai|opencode|qwen|t3[ -]?code|windsurf)(?=[-._/]|$)",
    re.IGNORECASE,
)
CO_AUTHOR = re.compile(r"^\s*co-authored-by:\s*(.*)$", re.IGNORECASE)
MODEL_IDENTITY = re.compile(
    rf"^(?:{MODEL})\b[^<]*(?:<|$)"
    r"|<(?:noreply|no-reply|[\w.-]*agent|[\w.-]*bot)@(?:anthropic\.com|openai\.com|cursor\.com|aider\.chat|google\.com)>"
    rf"|<(?:[0-9]+\+)?{MODEL}(?:[-_](?:ai|bot|assistant))?(?:\[bot\])?@users\.noreply\.github\.com>",
    re.IGNORECASE,
)
GENERATED = re.compile(r"^\s*(?:🤖\s*)?generated with\b", re.IGNORECASE)
ATTRIBUTION_NONE = re.compile(r"^-\s+\*\*Attribution:\*\*\s+none\b", re.IGNORECASE | re.MULTILINE)


DESCRIPTIVE_BRANCH = re.compile(
    r"^-\s+\*\*Branch names:\*\*[^\n]*\bNo tool or model prefixes\b", re.IGNORECASE | re.MULTILINE,
)


def git(*args):
    return subprocess.check_output(["git", *args], text=True, errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="base ref or commit to exclude (use the fetched PR base)")
    parser.add_argument(
        "--attribution", choices=("none", "allow"),
        help="override POLICY.md: none disallows generated signatures and model co-authors",
    )
    parser.add_argument(
        "--branch-names", choices=("descriptive", "allow"),
        help="override the branch-prefix rule in POLICY.md",
    )
    args = parser.parse_args()
    try:
        policy = POLICY.read_text() if POLICY.is_file() else ""
        strict = args.attribution == "none" or (args.attribution is None and ATTRIBUTION_NONE.search(policy))
        descriptive = args.branch_names == "descriptive" or (
            args.branch_names is None and DESCRIPTIVE_BRANCH.search(policy)
        )
        findings = []
        if descriptive:
            branch = git("symbolic-ref", "HEAD").strip().removeprefix("refs/heads/")
            if BRANCH.match(branch):
                findings.append(f"branch: {branch}")
        if strict:
            base = git("rev-parse", "--verify", "--end-of-options", f"{args.base}^{{commit}}").strip()
            log = git(
                "log", "--no-show-signature", "--no-notes", "--no-color", "-z",
                "--format=%h%x00%B%x00%(trailers:key=Co-authored-by,unfold)", f"{base}..HEAD", "--",
            )
            records = iter(log.split("\0"))
            for commit, message, trailers in zip(records, records, records):
                for line in message.splitlines():
                    if GENERATED.match(line):
                        findings.append(f"{commit}: {line.strip()}")
                for line in trailers.splitlines():
                    co_author = CO_AUTHOR.match(line)
                    if co_author and MODEL_IDENTITY.search(co_author[1]):
                        findings.append(f"{commit}: {line.strip()}")
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    if findings:
        parser.exit(1, "Branch or attribution rule violations:\n" + "\n".join(findings) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
