# D-0283: T3.3: the oracle's settings after round 1 (supersedes D-0232): CANDIDATE_DAYS widened to (2, 3, 4, 5, 6, 8, 10, 14, 21, 28); budget, tail, paths and draws unchanged

- Date: 2026-12-25T09:45:03Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0232

## Context

D-0232's wrong-if fired (prof-or and prof-rl T3.3 r1): in R-20261224-235407-3efd3d the top edge, age-blind-10, won on 6 of 10, 7 of 8 and 5 of 8 age-blind SKUs at d_L +2, +4, +6, several of them non-perishables, for which a grid sized to shelf life has no rationale. After the reading fix (D-0282) a scratch probe from the worktree (constructed full-size world, free prices, seed 0's morning; every restricted SKU chosen under the production grid and under it plus 14, 21 and 28 days, both valued on the same 400 fresh model paths) found 2, 7, 10 and 4 SKUs at the 10-day edge at d_L 0, +2, +4, +6; the wider grid changed 0, 2, 3 and 5 choices, for total gains of 0.0, 0.7 (se 0.1), 3.8 (se 0.4) and 7.4 (se 0.7). The winners above 10 were 14 and 21 days; 28 never won.

## Options considered

(a) keep 2 to 10 and report the edge; (b) add 14 and 21; (c) add 14, 21 and 28; (d) a grid in multiples of the capacity.

## Decision

(c). BUDGET 2e6, TAIL 1e-12, PATHS 200 + 200, DRAWS 20261225 and plan reuse by morning as D-0232. The registered check, bounds_check's grid section (R-20261225-082901-1f50b8, scratch from the worktree at 249f5fc): with this grid no SKU chooses the top edge (28 days) at any of d_L 0, +2, +4, +6; the bottom edge (2 days) wins once at +4 (base-stock) and once at +6 (age-blind); the grid widened by 42 and 56 days changes no choice at any level. PATHS stays 200 although D-0232's other wrong-if fired at one level: with PATHS doubled, 3 of 32 choices changed at +4 for a total gain of 2.57 (se 0.88) on the same 400 fresh paths, and none changed at 0, +2 or +6.

## Why

the gains are beyond sampling error at every shifted level, so D-0232 says to widen. They are small (at most 7.4 of the oracle's profit, which was 75,936 at +6 in R-20261224-235407-3efd3d), so the widening changes no conclusion, but an edge that binds is a defect a reader can see. Capacity is the largest of n_min cases, D_cap = 21 days of mean prehistory sales and the initial position (env_spec P39, storegym/env.py), so on a SKU whose capacity is near 21 days a 28-day limit is the capacity itself and cannot bind; where capacity is larger (big packs, a large initial position) the grid section's 42 and 56 days show whether it does. (d) ties the grid to a parameter whose units differ by SKU. Cost: three more candidates per restricted SKU; the oracle's planning CPU at nominal rose from 168 s (R-20261224-235402-35144c) to 231 s (R-20261225-033722-91530c). PATHS is kept because doubling it moves every age-blind valuation (the value paths come from the same generator), and so every nominal stated value, for a gain of 2.6 of profit at one level, next to D of about 7,700 to 10,600 at nominal.

## How we would know it was wrong

as D-0232 (a candidate at either edge wins on many SKUs; choices change when PATHS is doubled on the same mornings; the age-blind standard errors matter beside D; replans become frequent), read on bounds_check's grid, full_size and lead_time sections; or the planning CPU makes tier1-v1 or shift-v1 infeasible.
