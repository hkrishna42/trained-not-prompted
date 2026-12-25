# D-0251: T3.3: protocol 5.4's normaliser outcome: the model-oracle passes its brute-force checks and runs on full-size worlds, so it is the primary normaliser; hindsight is reported beside it as NS_h

- Date: 2026-12-25T00:45:02Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 5.4: the model-oracle is the primary normaliser unless T3.3 cannot deliver one that passes its brute-force checks and runs on full-size worlds, in which case hindsight becomes primary; the rule reads only T3.3's validity checks, never an arm's score, and T3.3 records the outcome as a decision. T3.3's cited runs from main ca0d6bf (split by D-0247), all exit 0, dirty false: R-20261224-235345-d34c37 (120 tests passed), R-20261224-235351-aa54a3 (expectimax_pass, sequence_pass, hindsight_pass, monte_carlo_pass all true), R-20261224-235356-57883f (quality), R-20261224-235402-35144c (full_size_pass true: oracle, oracle-list and hindsight played at N = 50, T = 180 under both regimes, no price clipped, no arm above the bound), R-20261224-235407-3efd3d (lead_time_pass true).

## Options considered

(a) the model-oracle is primary (both validity conditions hold); (b) hindsight is primary (it would be if either condition failed); (c) defer (not allowed: 5.4 requires the outcome before any official run)

## Decision

(a). NS uses J(oracle) - J(naive) as its gap, per 5.4, and never changes after this. NS_h, normalised by hindsight's reported bound, appears in every table as a secondary metric. As protocol 4.5 says, the paper calls the oracle the reference planner, never a bound. The quality report decides only that wording: R-20261224-235356-57883f solved 43 of 54 single-SKU instances exactly and the oracle's largest gap there was about 4e-7 of the naive-to-optimum gap. The paper may say that on solvable short-life instances the planner matched exact DP, and must add that on SKUs the work budget restricts (21 of 50 at nominal on the constructed world) it is the best of candidate plans, not an optimum.

## Why

Both conditions in 5.4 are met by registered checks: the brute-force flags in R-20261224-235351-aa54a3 and the test run, and the full-size run R-20261224-235402-35144c. No arm's score was read. The anchor naive appears in the check tables only as the protocol's anchor.

## How we would know it was wrong

A later finding invalidates a brute-force check (a bug in the DP, the simulation or the bound); or the oracle cannot run on T2.6's real worlds within the campaign's time; or an arm beats the hindsight bound on any pair (protocol 10.6). Each would be a deviation under protocol 12, not a silent switch, because 5.4 forbids changing the normaliser once fixed.
