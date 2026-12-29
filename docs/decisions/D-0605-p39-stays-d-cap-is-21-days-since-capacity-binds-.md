# D-0605: P39 stays: D_cap is 21 days, since capacity binds far below env_spec 7.1's limit

- Date: 2026-12-29T18:00:24Z
- Actor: lead
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 7.1 revisits D_cap (P39) by decision before G2 if capacity binds on more than 5% of SKU-days. R-20261229-174552-ed945c gives basestock_capacity_clip_share for basestock on the 36 train worlds, five seeds each, and capacity_clip_above_limit false. T2.6b asked for the short covers apart; the same run has them for the two classes with five items or more, with share_bound 'less than 1'. test-engineer reviewed it in round 2 of T2.8.

## Options considered

(a) keep 21 days; (b) raise D_cap within its range of 7 to 42, because basestock loses 11.1% and 18.5% of the units on the short covers of medium and short; (c) give the short covers a rule of their own

## Decision

(a). D_cap stays at 21 days, and Q_max at 64 (D-0586). The lost units on the short covers are what basestock loses there for any reason, not what the shelf costs: capacity bound on less than 1 per cent of those days and the arm never reads its capacity. No text calls them sales lost to the shelf.

## Why

The limit of 5% was fixed before any run and is not near. The share is that of one simple policy; an arm that holds more stock can meet the limit more often, so the paper reports the binding share for each arm beside its result. The short covers are chosen by demand that is high against capacity, and capacity comes from the same 28 days that the arm first estimates from, so their losses are no fair sample either.

## How we would know it was wrong

a tuned arm in the pilot or on the dev worlds has its orders cut by capacity on more than 5% of SKU-days; then the board sees it before the test worlds are played, and by protocol 10.1 the store is not changed for a pilot result without a deviation
