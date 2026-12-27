# D-0298: T3.3d: a tie in the age-aware family's base index at equal distance from list goes to the lower index

- Date: 2026-12-25T23:10:49Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

refdp.AgeAware takes as base index b the allowed index with the largest (price - c) x lift, ties nearest list (ledger event 2427 section 1(A)). Event 2427 does not settle a tie between two indices at equal distance from list (LIST - k and LIST + k), and T3.3's code stops there with an assertion (refdp.py, AgeAware.__init__), which would abort an official episode (prof-or T3.3 r2, minor). The tie needs two products of the SKU's true parameters to be equal in floating point, so it arises only on constructed parameters. This decision is recorded before the code.

## Options considered

(a) the lower of the two indices (the cheaper price); (b) the higher; (c) keep the assertion and check every perishable's base index on T2.6's worlds before the freeze; (d) list when the tie occurs

## Decision

(a). In AgeAware.__init__ the assertion and 'self.b = near[0]' become 'self.b = min(near)'. Where near has one index, min(near) is that index, so the new rule is reached only where T3.3's code stopped with the assertion. A test builds a SKU whose two indices LIST - 1 and LIST + 1 tie exactly and checks that the family is built, plays, and takes LIST - 1, the same base index the constrained regime gives.

## Why

Under the constrained regime every index is at most list, so there the higher index is not allowed and the lower one is still the nearest index of largest (price - c) x lift: (a) makes the free and the constrained oracle start from the same base index at a tie. It is also what the tests' own written-out rule (test_age_aware.base_index, the minimum over the allowed indices by value, then distance) already does. (b) has no such reason. (c) leaves an episode able to abort on any world after the freeze. (d) is not a maximiser of (price - c) x lift when list is not among the best. No finished run can change: each ended with exit 0, and a run that met a tie would have stopped at the assertion; elsewhere the code returns the same index as before.

## How we would know it was wrong

a finished run's values change under the new code; or the tie arises on T2.6's worlds and the free and constrained oracles' base indices differ there
