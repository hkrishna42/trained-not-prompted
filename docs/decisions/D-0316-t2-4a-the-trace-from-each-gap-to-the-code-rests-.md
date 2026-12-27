# D-0316: T2.4a: the trace from each gap to the code rests on a committed script of deliberate breaks

- Date: 2026-12-27T23:18:07Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The integrity-auditor asks for a check that traces each ruled point from the text to the code (event 2809, part 3), and the lead asks for the test that fails without it. A table written by hand can name a test that would not fail.

## Options considered

(a) A table by hand. (b) A script in the repository's own form (tests/sim/breaks_t23b.py) that takes each point out of a clone of the last commit, runs the tests named beside it, and says which of them failed; the table is made from the script's list. (c) A general mutation tool, which would be a new dependency.

## Decision

(b): tests/calibration/breaks_t24a.py, run as a registered run, and docs/review_responses/T2.4a-trace.md made from its list.

## Why

Writing it showed ruled points that no test guarded, and two tests that a later rule had emptied without a sign. A reviewer can run it again after any change of the code or the tests.

## How we would know it was wrong

A reviewer finds a ruled point that is in neither table of the trace, or changes a line named there and no test fails.
