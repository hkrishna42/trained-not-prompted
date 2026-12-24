# D-0146: Each later baseline must pass the T2.2 no-peek test before its task closes: T2.8, T3.1, T3.2, T3.3, T3.4

- Date: 2026-12-24T02:35:18Z
- Actor: lead
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.2 r2 asks that the no-peek owners named in tests/sim/test_no_peek.py be carried into acceptance texts or a decision. lab-sim-testing requires every baseline, and the oracle with its extra information stated, to go through the no-peek check. Existing tasks cannot be amended (Q-024).

## Options considered

(a) a decision binding each task to run its baselines through the no-peek test before it closes, quoted in each brief. (b) new follow-up tasks per baseline. (c) leave the owners in the test file only.

## Decision

(a): random, naive and base-stock in T2.8, H* in T3.1 (its own test under protocol 10.10), pto in T3.2, oracle and oracle-list in T3.3 with their privileged channel stated as their extra information, the PPO policy wrapper in T3.4. Each brief quotes this decision and the reviewer checks it.

## Why

It costs nothing extra, it keeps the check next to the code that needs it, and the reviewer of each task can hold the author to it. New tasks would add bookkeeping for a check that is one test parameter per baseline.

## How we would know it was wrong

Any of T2.8, T3.1, T3.2, T3.3 or T3.4 closes without its baselines in the no-peek test.
