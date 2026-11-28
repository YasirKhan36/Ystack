"""Check that skill descriptions route realistic requests to the right skill.

The script shows a model only the skill names and descriptions, the way a
harness lists them, and asks which skill it would load for each request.
It is a proxy for implicit selection, not a full session test.

Usage:
  python3 tools/eval_routing.py claude [--model sonnet] [--runs 1]
  python3 tools/eval_routing.py codex <codex-binary> [--model gpt-6.2-sol]

Add --single to send one request per call. It costs more and is the stricter test.
"""

import argparse
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]


def descriptions():
    result = {}
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        header = path.read_text().split("---", 2)[1]
        lines = header.splitlines()
        for index, line in enumerate(lines):
            if line.startswith("description:"):
                value = line[len("description:"):].strip()
                if value in (">-", ">", "|", "|-"):
                    folded = []
                    for follow in lines[index + 1:]:
                        if follow and not follow[0].isspace():
                            break
                        folded.append(follow.strip())
                    value = " ".join(folded)
                result[path.parent.name] = value.strip().strip('"').strip("'")
    return result


def build_prompt(skills, cases):
    listing = "\n".join("- " + name + ": " + text for name, text in skills.items())
    numbered = "\n".join(str(index) + ". " + case["prompt"] for index, case in enumerate(cases))
    return (
        "You are an agent harness deciding which skill to load before replying. "
        "These skills are available:\n\n" + listing + "\n\n"
        "For each user message below, treat it as the only message in a new conversation. "
        "Answer with the one skill you would load first, or \"none\" if no skill fits and you would just answer. "
        "Do not explain.\n\n" + numbered + "\n\n"
        "Return only a JSON object mapping each message number (as a string) to a skill name or \"none\"."
    )


def run_provider(command, prompt, timeout):
    provider = Path(command[0]).name
    try:
        result = subprocess.run(command, input=prompt, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        diagnostic = (error.stderr or error.stdout or b"").decode(errors="replace").strip()
        raise SystemExit(f"{provider} timed out after {timeout}s\n{diagnostic}") from error
    except OSError as error:
        raise SystemExit(f"Could not run {provider}: {error}") from error
    if result.returncode:
        diagnostic = result.stderr.strip() or result.stdout.strip()
        raise SystemExit(f"{provider} exited {result.returncode}\n{diagnostic}")
    return result


def ask_claude(prompt, model):
    result = run_provider(["claude", "-p", "--model", model, "--output-format", "text", "--tools", ""], prompt, 600)
    return result.stdout or result.stderr


def ask_codex(prompt, binary, model):
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "answer.txt"
        result = run_provider(
            [binary, "exec", "-m", model, "-c", 'model_reasoning_effort="medium"', "-s", "read-only",
             "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "-C", folder, "-o", str(out), "-"],
            prompt, 900,
        )
        answer = out.read_text() if out.exists() else ""
        return answer or result.stderr or result.stdout


def parse(text):
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise SystemExit("No JSON in model answer:\n" + text[:2000])
    return json.loads(match.group(0))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("harness", choices=["claude", "codex"])
    parser.add_argument("binary", nargs="?")
    parser.add_argument("--model")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--single", action="store_true", help="one request per call")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--cases", default=str(ROOT / "tools/routing-cases.json"))
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    skills = descriptions()
    all_cases = json.loads(Path(args.cases).read_text())
    if not isinstance(all_cases, list) or not all_cases:
        parser.error("--cases must contain a nonempty list of routing cases")
    for case in all_cases:
        for name in case["expect"]:
            if name != "none" and name not in skills:
                raise SystemExit("Case expects unknown skill " + name)
    if args.harness == "codex" and not args.binary:
        raise SystemExit("Pass the Codex binary path")

    def ask(prompt):
        if args.harness == "claude":
            return ask_claude(prompt, args.model or "sonnet")
        return ask_codex(prompt, args.binary, args.model or "gpt-6.2-sol")

    misses = {}
    total = 0
    correct = 0
    for run in range(args.runs):
        if args.single:
            # One request per call, so the model cannot match requests to
            # skills by elimination across the batch.
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                texts = list(pool.map(lambda case: ask(build_prompt(skills, [case])), all_cases))
            results = [(case, str(parse(text).get("0", "missing")).strip()) for case, text in zip(all_cases, texts)]
        else:
            cases = all_cases[:]
            random.Random(run).shuffle(cases)
            answers = parse(ask(build_prompt(skills, cases)))
            results = [(case, str(answers.get(str(index), "missing")).strip()) for index, case in enumerate(cases)]
        for case, got in results:
            total += 1
            if got in case["expect"]:
                correct += 1
            else:
                misses.setdefault(case["prompt"], []).append(got)
    print(json.dumps({"correct": correct, "total": total, "misses": [
        {"prompt": prompt, "expected": next(c["expect"] for c in all_cases if c["prompt"] == prompt), "got": got}
        for prompt, got in misses.items()]}, indent=2))
    return 0 if correct == total else 1


if __name__ == "__main__":
    sys.exit(main())
