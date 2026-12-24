# D-0235: T3.3: the model-oracle's planner (supersedes D-0231 for L > 1): the age-blind candidates read the inventory position less the mean demand before the order lands, and at L > 1 base-stock rules at list join the candidates

- Date: 2026-12-24T22:44:51Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0231

## Context

The lead's code review of be95a63..92dc11e for Hari (scratch, not citable), reproduced by baseline-engineer in scratch: under the lead-time shift the D-0231 age-blind twin has L = 1, so it believes today's order is on the shelf tomorrow and covers about one day; its (L - 1 + d) stock limit does not raise its order-up-to level. On the constructed full-size world, against an order-up-to rule at list on the inventory position (level tuned on separate model paths), the chosen plan lost about 5% at L = 3, 18 to 25% at L = 5 and 30 to 40% at L = 7 on fast restricted perishables, and at L = 5 naive beat it on two such SKUs. Protocol 8.3 reruns the oracle in every shifted world and 8.4 normalises each level by its own oracle gap, so this would bias H4's lead-time curve. At L = 1 nothing was found wrong. Only naive, the anchor, and rules written for the check are read; no compared arm.

## Options considered

(a) the twin plans on the projected inventory position: on hand plus pipeline less the mean demand at list over days t .. t+L-2, clipped at 0, with its stock limit set on that projection (d days); (b) also offer order-up-to rules on the inventory position at list, levels (L - 1 + d) mean days, for simulate to judge; (c) give the twin the true lead time (its state then needs the pipeline and is as large as the exact DP's); (d) (a) and (b) together

## Decision

(d), refdp.age_blind, Choice.act and choose. (a) for every age-blind candidate, which changes nothing at L = 1 (the projection is the position itself and the limit is d days as before); age-blind orders are also clipped to the true capacity. (b) only when L > 1, levels (L - 1 + d) mean days for d in CANDIDATE_DAYS, price at list (the held index on a non-Saturday under the constrained regime). Everything else as D-0231: unrestricted SKUs exact; the choice by mean profit on 200 model paths from the fixed seed, the winner valued on 200 fresh paths, oracle-list the same function.

## Why

(a) is the standard projection of an order-up-to decision past the lead time, and it leaves L = 1, where the planner was found sound, untouched, so the quality report and every nominal result stay as they are. (b) covers the cases where a priced plan on a projected state still trails a plain rule, and simulate judges every candidate at the true lead time, so a candidate is only kept if it earns more. (c) would bring back the state explosion that restricted these SKUs. A test at L = 5 (test_choose.py) fails on 92dc11e and passes now.

## How we would know it was wrong

On bounds_check's lead_time table naive beats the oracle on a restricted SKU by more than sampling error at any level; or a plain rule written for a check beats the chosen plan on fresh model paths by more than sampling error at any L; or a base-stock candidate at the grid's edge wins on many SKUs; or the change moves any L = 1 output of the reference runs.
