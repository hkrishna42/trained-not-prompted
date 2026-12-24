# D-0131: Which T2.2 tests gate which task: tests/sim gates T2.3, except test_text_wrapper.py (T2.7), and tests/runner gates T2.8

- Date: 2026-12-24T01:47:06Z
- Actor: lead
- Session: S-0001
- Task: T2.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.3's acceptance says storegym passes every T2.2 test. T2.2 also wrote tests/sim/test_text_wrapper.py, which needs T2.7's text wrapper, and tests/runner/test_runner.py, which needs the runner experiments/evaluate.py that T2.8 builds. T2.7 and T2.8 both depend on T2.3, so T2.3 cannot pass those files alone. The harness cannot amend T2.3's acceptance (Q-024).

## Options considered

(a) T2.3 is judged on tests/sim without test_text_wrapper.py, T2.7 must pass test_text_wrapper.py, and T2.8 must pass tests/runner. (b) T2.3 also builds the wrapper and the runner. (c) leave the acceptance as written and let T2.3 wait for T2.7 and T2.8.

## Decision

(a): tests/sim except test_text_wrapper.py gates T2.3, test_text_wrapper.py gates T2.7, tests/runner gates T2.8, and every later reviewer runs the full T2.2 suite

## Why

It keeps each task's scope as PLAN.md sets it and avoids a dependency cycle. No test is dropped: each one gates the task that builds the code it tests. The T2.3 reviewer (test-engineer) also checks that no test was weakened.

## How we would know it was wrong

A test in tests/sim other than test_text_wrapper.py turns out to need the wrapper or the runner, or T2.7 or T2.8 is closed without its gating tests passing.
