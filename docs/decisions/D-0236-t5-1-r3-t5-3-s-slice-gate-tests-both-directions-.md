# D-0236: T5.1 r3: T5.3's slice gate tests both directions: over-ordering relative +-15%, under-ordering and all-invalid absolute +-0.10, all-invalid below naive on every unit

- Date: 2026-12-24T22:45:56Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0234

## Context

prof-rl T5.1 r2. Blocking 2: on the synthetic store, tail_naive may favour under-ordering at 28 days (rows in R-20261224-212457-1f5a54 that round 2 did not report; the reviewer's recomputation is exploratory, and this lab's own figures come from the requested analysis run), while D-0234 tested only over-ordering. Major 1: D-0233's 14-day rule was recorded (event 1811) after the lead's note (event 1808) had given the result, so it was not pre-registered, and the 14-day choice was made with the result in view. Minor: D-0234 tests day-0 windows only.

## Options considered

(a) Keep D-0234 (over-ordering only). (b) A relative margin for every policy. (c) A relative margin for the large-gap over-ordering policies, an absolute margin in units of naive's gap for the small-gap ones, and the all-invalid check on every unit.

## Decision

(c). On 36 train worlds, one 5-SKU subset each, 10 seeds (360 units), with windows from day 0 against the same subset's 180-day window. The statistic is fully divisor-free: r = summed gap to canonical / naive's summed gap. The interval is a two-level 90% bootstrap (TOST at 0.05, as protocol 4.3). A horizon passes only if all five conditions hold. (1, 2) over x2 and over x3: r_T / r_180 - 1 inside +-0.15. (3, 4) under x0.5 and all-invalid: r_T - r_180 inside +-0.10. (5) the all-invalid policy's R, with the f term, below 0 on every unit. Training money is released only if 28 days passes (S2); S1 is 14 days if 14 also passes, otherwise 28; if 28 fails, nothing is spent on this curriculum and T5.3 proposes a new decision. An interval crossing its margin is a failure. If memo_tables' power estimate (A.2) for any test is below 0.80, T5.3 uses 20 seeds per world. A rerun needs a recorded bug fix. Stated limit: day-0 windows, while training slices draw offsets.

## Why

It closes the mirror image of round 1's B2: a slice that rewards running stock down could otherwise pass. Relative deviations of small gaps divide by nearly zero, so the small-gap policies get an absolute bound in the unit of naive's advantage over canonical. A tenth of that advantage is the most the slice may overstate under-ordering. The all-invalid check answers lab-finetune's 'invalid output cannot score well' on real instances, where round 2 had it only on one synthetic store.

## How we would know it was wrong

The under-ordering test fails on most real instances at both horizons, which would mean the naive tail itself must change. Or the power estimate is far from the realised interval widths. Or a slice that passes still trains a policy that under-orders on the 180-day dev worlds.
