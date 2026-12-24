# D-0231: T3.3: the model-oracle plays, per SKU, the exact DP where it fits the budget, and otherwise the better on model-drawn demand of the restricted DP and age-blind candidates solved exactly

- Date: 2026-12-24T21:26:00Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0203

## Context

D-0203's oracle restricts a SKU whose exact DP exceeds the work budget to a planning capacity (D-0206). A code review the lead ran for Hari (scratch, not citable), reproduced by baseline-engineer in scratch on the constructed full-size world: 21 of its 30 perishables are restricted; a fast medium-life one (life 8 days, about 45 units a day) got a planning capacity of about 1.6 days of demand, sold out on about 40% of days and earned well below protocol 4.5's naive on that SKU; naive beat the oracle on 8 restricted SKUs at seed 0. D-0206's wrong-if (cap_plan below lead-time-plus-one-day demand) fired. D = J(oracle) - J(naive) divides every NS and 5.4 never lets the normaliser change once fixed, so this must be settled before any cited run. Only naive, the anchor, is read; no compared arm.

## Options considered

(a) keep D-0203 and raise the budget (fivefold bought about one case on the hardest SKUs at several times the CPU); (b) truncate the shelf life or merge ages in the DP (changes the dynamics, so the plan's value predicts nothing); (c) for restricted SKUs, also solve age-blind candidates exactly (ages ignored, pipeline folded into stock, a non-perishable at L = 1 on the inventory position, stock limited to L - 1 + d days of mean demand at list, d from a fixed grid) and play whichever of these and the restricted DP earns most in simulation of the SKU's true dynamics on demand drawn from the true model; (d) replace the DP by a heuristic family tuned by simulation

## Decision

(c), refdp.choose. Unrestricted SKUs: the exact DP, as before. Restricted SKUs: candidates d in (2, 3, 4, 5, 6, 8, 10); choice by mean profit on 200 paths of model-drawn demand (refdp.simulate, the true day at true values; seed fixed from DRAWS, the SKU's position and the day, never an episode's shocks; the same paths for every candidate); the winner's value exact if it is the restricted DP, else its mean on 200 fresh paths, with its standard error reported. oracle-list uses the same function with the index set {5}. Choosing reads no episode and no compared arm.

## Why

The candidates cover exactly the SKUs where the restricted DP starves: for fast sellers the ages matter little and the binding question is how much stock to carry, which a one-dimensional exact DP answers at any capacity. Judging every candidate, the restricted DP included, against the SKU's true dynamics on model draws keeps the oracle a policy with privileged model knowledge and no shock knowledge (env_spec 14.4). The restricted DP stays a candidate, so the oracle does no worse than D-0203's on the selection paths. Fresh paths keep the stated value unbiased. (a) is costly for little; (b) breaks the value; (d) gives up exactness where the DP fits. In scratch on seed 0 the store total rose by about 6% and the large per-SKU shortfalls against naive vanished.

## How we would know it was wrong

On the cited full_size table, or on T2.6's dev worlds, naive beats the oracle on a restricted SKU by more than sampling error across seeds; or a winning candidate sits at the grid's edge (2 or 10 days) on many SKUs; or the oracle's mean profit departs from its stated value by more than the combined standard error; or the candidates' CPU makes tier1-v1 or shift-v1 infeasible.
