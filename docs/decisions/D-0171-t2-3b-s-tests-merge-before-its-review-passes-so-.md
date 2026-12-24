# D-0171: T2.3b's tests merge before its review passes, so its fail-first runs can be made from main, and T2.7 is bound to the 15 summary tests

- Date: 2026-12-24T04:57:36Z
- Actor: lead
- Session: S-0001
- Task: T2.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.3b r1: the acceptance needs registered fail-first runs from main after the merge, and none exist. Under D-0133's rule, merges wait for a passing review, which here waits on the runs. prof-or also notes that T2.7 depends only on T2.3, so it could put storegym.text.Recorder on main before run 2 is made, or close without the 15 summary tests passing. The harness cannot amend T2.7's dependencies or acceptance (Q-024).

## Options considered

(a) merge T2.3b's test-only branch into main before its review passes, make runs 1 to 3 from main, check them against the outcome fixed in docs/review_responses/T2.3b-fail-first.md, then prof-or reviews again. (b) keep the rule and accept worktree runs, which record the wrong commit (Q-026). (c) a conditional pass, which prof-or refused because it closed T2.2 early.

## Decision

(a), plus: no T2.7 or T2.3c code reaches main before T2.3b's three runs are recorded from main, and T2.7 is judged on the 15 summary tests in tests/sim/test_text_wrapper.py passing, as D-0131 binds test_text_wrapper.py to T2.7

## Why

The merge adds only tests and a response file, and changes no simulator code, so merging before review cannot change what storegym does. It is the only way to get a correctly attributed fail-first record while Q-026 stands. The lead controls every merge into main, so the order is enforced by the lead's procedure.

## How we would know it was wrong

Any T2.7 or T2.3c code is on main before T2.3b's three fail-first runs are recorded from main, or T2.7 closes without the 15 summary tests passing.
