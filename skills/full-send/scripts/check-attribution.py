#!/usr/bin/env python3
"""Check the current branch and outgoing commits for model or tool attribution."""

import argparse
from pathlib import Path
import re
import subprocess
import sys

POLICY = Path(__file__).resolve().parents[3] / "POLICY.md"
MODEL = r"(?:aider|anthropic|antigravity|chatgpt|claude|cline|codex|copilot|cursor|deepseek|devin|gemini|gpt|grok|openai|opencode|qwen|t3[ -]?code|windsurf)"
# Ambiguous product terms such as "cursor" can describe the change itself.
BRANCH = re.compile(
    r"(?:antigravity|chatgpt|claude|cline|codex|copilot|cursor-ai|deepseek|devin|gemini|gpt|grok|openai|opencode|qwen|t3[ -]?code|windsurf)(?=[-._/]|$)",
    re.IGNORECASE,
)
ATTR_TRAILER = re.compile(r"^\s*(?:co-authored-by|assisted-by|generated-by):\s*(.*)$", re.IGNORECASE)
MODEL_IDENTITY = re.compile(
    rf"^(?:{MODEL})\b[^<]*(?:<|$)"
    r"|<(?:noreply|no-reply|[\w.-]*agent|[\w.-]*bot)@(?:anthropic\.com|openai\.com|cursor\.com|aider\.chat|google\.com)>"
    rf"|<(?:[0-9]+\+)?{MODEL}(?:[-_](?:ai|bot|assistant))?(?:\[bot\])?@users\.noreply\.github\.com>",
    re.IGNORECASE,
)
GENERATED = re.compile(r"^\s*(?:🤖\s*)?generated (?:with|by)\b", re.IGNORECASE)
ATTRIBUTION_LINE = re.compile(r"^-\s+\*\*Attribution:\*\*\s*(.+)$", re.IGNORECASE | re.MULTILINE)
ATTRIBUTION_NONE = re.compile(r"^-\s+\*\*Attribution:\*\*\s+none\b", re.IGNORECASE | re.MULTILINE)
ATTRIBUTION_ALLOW = re.compile(r"^-\s+\*\*Attribution:\*\*\s+allow(?:ed)?\b", re.IGNORECASE | re.MULTILINE)
BRANCH_LINE = re.compile(r"^-\s+\*\*Branch names:\*\*\s*(.+)$", re.IGNORECASE | re.MULTILINE)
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
        policy_exists = POLICY.is_file()
        policy = POLICY.read_text() if policy_exists else ""
        if not policy_exists and args.attribution is None and args.branch_names is None:
            print(
                f"{parser.prog}: warning: {POLICY} not found; no attribution or branch rules checked "
                "(pass --attribution none and/or --branch-names descriptive to enforce)",
                file=sys.stderr,
            )
        strict = args.attribution == "none" or (args.attribution is None and bool(ATTRIBUTION_NONE.search(policy)))
        descriptive = args.branch_names == "descriptive" or (
            args.branch_names is None and bool(DESCRIPTIVE_BRANCH.search(policy))
        )
        if policy_exists:
            if args.attribution is None and ATTRIBUTION_LINE.search(policy) and not (strict or ATTRIBUTION_ALLOW.search(policy)):
                print(
                    f"{parser.prog}: warning: unrecognized Attribution rule in {POLICY}; "
                    "pass --attribution none or --attribution allow to make intent explicit",
                    file=sys.stderr,
                )
            if args.branch_names is None and BRANCH_LINE.search(policy) and not descriptive:
                print(
                    f"{parser.prog}: warning: Branch names rule in {POLICY} does not say 'No tool or model prefixes'; "
                    "pass --branch-names descriptive or --branch-names allow to make intent explicit",
                    file=sys.stderr,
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
                "--format=%h%x00%an <%ae>%x00%cn <%ce>%x00%B%x00"
                "%(trailers:key=Co-authored-by,key=Assisted-by,key=Generated-by,unfold)",
                f"{base}..HEAD", "--",
            )
            records = iter(log.split("\0"))
            for commit, author, committer, message, trailers in zip(records, records, records, records, records):
                if MODEL_IDENTITY.search(author):
                    findings.append(f"{commit}: author {author}")
                if committer != author and MODEL_IDENTITY.search(committer):
                    findings.append(f"{commit}: committer {committer}")
                for line in message.splitlines():
                    if GENERATED.match(line):
                        findings.append(f"{commit}: {line.strip()}")
                for line in trailers.splitlines():
                    trailer = ATTR_TRAILER.match(line)
                    if trailer and MODEL_IDENTITY.search(trailer[1]):
                        findings.append(f"{commit}: {line.strip()}")
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    if findings:
        parser.exit(1, "Branch or attribution rule violations:\n" + "\n".join(findings) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
