# D-0004: Remove the no-tests pass in make test with the first project test

- Date: 2026-12-21T20:44:57Z
- Actor: lead
- Session: S-0001
- Task: T0.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

make test maps pytest exit 5 (no tests collected) to a pass, because no project tests exist yet. test-engineer's T0.3 review (r1, major) showed that a failing test in a file pytest does not collect (tests/sim/stock_checks.py) then passes make check silently, and asked for a written commitment to remove the mapping.

## Options considered

(a) keep the mapping until some later clean-up; (b) remove it now, so make check fails today with no tests to run; (c) remove it in the same commit that adds the first project test, which is T2.2 (test-engineer writes the simulator tests first), and say so in the T2.2 brief.

## Decision

(c): the lead deletes the exit-5 mapping from the Makefile in the commit that lands T2.2's first tests; the T2.2 brief and review package name it

## Why

(b) would make make check red for weeks for no information, training everyone to ignore it. (a) has no trigger, so it would never happen. (c) ties removal to the first moment the mapping can hide something, and a named task carries it across sessions.

## How we would know it was wrong

Any project test file exists under tests/ (outside tests/harness) while the Makefile still maps exit 5 to a pass; check with: ls tests/ and grep -n 'eq 5' Makefile.
