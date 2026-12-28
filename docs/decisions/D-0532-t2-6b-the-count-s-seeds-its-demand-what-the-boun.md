# D-0532: T2.6b: the count's seeds, its demand, what 'the bound sets the capacity' means, and what stays back

- Date: 2026-12-28T22:24:57Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

P07, env_spec 8 steps 4 to 6 and the acceptance of T2.6b name the quantities and no seeds, no days for the true mean demand and no rule for small groups. Written before any number of the study's worlds was seen. Page: docs/review_responses/T2.6b-expected.md.

## Options considered

Seeds: the dev evaluator's 1000 to 1004; 0 to 9 as on test worlds; 1000 to 1099. Demand: the prehistory's days; the days 0 to T-1 that are played; the largest single day. Bound: need above Q_max cases; any difference of capacity between a reset as is and one with no bound.

## Decision

Seeds 1000 to 1099 on every train and dev world, all reported. True mean demand at list is (1 - zero_share) x the mean of lambda over days 0 to T-1. The bound sets a capacity where it differs from the capacity of the same reset with q_max = 10^9, and an opening stock is cut where the two opening positions differ. Sales value is list price x that demand x T. P07's limits are read for train and for dev separately, either one fires. A share of the bound is left out if the SKUs bound, or those not bound, number 1 to 4; counts of SKUs stand (D-0442, D-0329).

## Why

1000 to 1099 holds the dev evaluator's pairs and costs resets only; 100 seeds show the spread. The played days are what capacity has to cover. Comparing two resets uses the simulator's own rule and also counts a capacity that only the cut lowers.

## How we would know it was wrong

A share or the smallest cover crosses a limit of P07 for one seed set and not for another, or with the prehistory's demand in place of the played days; or a reviewer finds that a left-out share can be worked out from the printed ones.
