# D-0288: The oracle gets one bounded pass before the cited runs: an age-aware candidate family and a lower grid edge, in the form prof-advisor fixed; then the planner is final

- Date: 2026-12-25T13:31:41Z
- Actor: lead
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Round 1's answers measured the oracle's substitute plans: on two small budget-restricted perishable instances the chosen plan was 23.6% and 28.6% of D* below the optimum (R-20261225-024533-c9838a, scratch). On the constructed full-size world the hindsight bound minus the oracle on SKUs playing age-blind or base-stock plans is about 8, 7.5, 23 and 35% of D at d_L 0, +2, +4, +6 (R-20261225-113544-67ea15, seed 0, scratch), a ceiling and not an estimate. prof-or (event 2425) asks for a candidate family that sees stock age; prof-rl (event 2426) asks to keep the design and extend the grid below 2 days. prof-advisor settled it (event 2427, disclosure in 2428). Protocol 5.4 does not let the normaliser change once in use; no official run exists.

## Options considered

(a) prof-or's family only; (b) prof-rl's grid edge only; (c) both, once, in a fixed form with a fixed test for staying in; (d) no change, the gap stated; (e) a larger work budget or a naive guard, which both reviewers advise against.

## Decision

(c), exactly as ledger event 2427 sections 1 to 3 define it: the age-aware family (27 candidates) for budget-restricted perishables, 0.5, 1 and 1.5 days added to CANDIDATE_DAYS, everything else unchanged. Each addition stays only if its summed gain on the 400 fresh paths exceeds 1.96 standard errors at one or more of the four lead-time levels; otherwise it is removed and that is reported. The one declared extension is tested once. There is no gap threshold. After this pass only a validity failure reopens the planner. SKU 45, where naive leads by about 0.24% of the SKU's profit, is accepted with its size stated. The use of an ordering rule of the heuristic's kind is disclosed under the four conditions of section 2. The rule of section 4 replaces both reviewers' thresholds for T2.6's worlds: T3.3a starts with a registered run of oracle, naive and hindsight only on the 30 dev pairs, before any compared arm plays a dev world, and it changes wording only.

## Why

Both reviewers agree on the facts, and the far lead-time levels already pass the 20% at which prof-rl would open the new family. The change is cheap now and nearly impossible later. A fixed form and a fixed test keep it from becoming tuning until a gap looks small. T3.3's author files the decision that supersedes D-0283 and D-0286 with the results.

## How we would know it was wrong

The new family makes a stated value differ from its exact value beyond sampling error, or a candidate comes out above V*; or an exactly planned SKU moves; or planning time makes the campaign infeasible; or a later text calls the ceiling an estimate of the oracle's shortfall.
