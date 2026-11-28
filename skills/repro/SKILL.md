---
name: repro
description: "Use when diagnosing a bug, test failure, unexpected behavior, regression, intermittent failure, or performance problem."
---

# Repro

Reproduce the original symptom and investigate its cause. For diagnosis-only requests, report the reproduction, evidence, and confirmed cause or remaining uncertainty, then remove temporary instrumentation. Continue to the fix only when the request includes one.

Read the project's own docs and decision records for the area if it has them. Redact every secret in commands and output as `<REDACTED>`; build loops on environment variables so credentials stay out of what you show.

## 1. Build a feedback loop

This is the skill. With a **tight** pass/fail signal that goes **red** on this bug, bisection, hypotheses, and instrumentation all just consume it. Without one, reading code will not save you. Try these in roughly this order:

1. A failing test at whatever seam reaches the bug (unit, integration, e2e).
2. A curl or HTTP script against a running dev server.
3. A CLI run with a fixture input, diffing stdout against a known-good snapshot.
4. A headless browser script (Playwright, Puppeteer) asserting on DOM, console, or network.
5. A replay of a captured trace: save a real request, payload, or event log and run it through the code path.
6. A throwaway harness: one service, mocked deps, one function call that hits the bug path.
7. A property or fuzz loop: 1000 random inputs for "sometimes wrong output".
8. A bisection harness for "it worked at state X": automate the check and `git bisect run` it.
9. A differential loop: same input through old and new versions, or two configs, then diff.
10. Last resort, a human step: drive the user with `scripts/hitl-loop.template.sh` so the loop stays structured.

Then tighten it: faster (narrow scope, skip unrelated setup), sharper (assert the exact symptom, not "didn't crash"), deterministic (pin time, seed RNG, isolate filesystem and network). A 2-second deterministic loop beats a 30-second flaky one. For intermittent bugs, raise the reproduction rate (loop 100×, parallelize, add stress, narrow timing windows) until it is debuggable.

The loop is ready when you can name one command, already run and shown with its output, that goes red on the user's exact symptom, gives the same verdict every run, takes seconds, and runs without the user (a structured human-step loop from item 10 counts when nothing else can reach the bug). Prefer to have that loop before you form theories. If the failure is human-only, intermittent, or in an environment you cannot reach, keep investigating the evidence you do have (logs, traces, the diff since it last worked) while you ask for access to the failing environment, a redacted captured artifact, or permission to add temporary instrumentation, and say which kind of evidence each conclusion rests on.

## 2. Reproduce and minimize

Run the loop and confirm it shows the failure the user described, not a nearby one. Cut inputs, callers, config, and steps one at a time until every remaining element is load-bearing. Keep the original scenario for the final check.

## 3. Hypothesize and instrument

Write 3–5 ranked, falsifiable hypotheses before testing any: "If X is the cause, changing Y makes the bug disappear." Show the list to the user if they are present; don't wait on it. Test one variable at a time. Prefer a debugger or REPL; otherwise log at the boundaries that separate hypotheses, each line tagged with a unique prefix such as `[DEBUG-a4f2]`. To find where a bad value comes from, [trace backward](root-cause-tracing.md) up the call chain. For performance, record a baseline (timer, profiler, query plan) on a fixed workload and rerun the same workload after each change.

## 4. Fix and prove when requested

1. If a seam exercises the real bug pattern, turn the minimized repro into a failing test there and watch it fail. If no such seam exists, record that as a finding.
2. Apply the smallest fix for the root cause.
3. Watch the test pass, then rerun the step 1 loop on the original, unminimized scenario.
4. `grep` the debug prefix and remove every hit. Delete throwaway harnesses.

After three failed fixes, stop and question the design (shared state, coupling, a wrong pattern) and raise it with the user before fix four. When the cause is truly external or timing-dependent, add handling backed by evidence: [condition-based waiting](condition-based-waiting.md), a retry, a timeout, or a clear error. [Layered validation](defense-in-depth.md) stops a bad value at several boundaries.

**Reply:** the reproduced symptom, the cause or remaining uncertainty, and the loop command and observed output. For a fix, include the change and its failing-then-passing output.
