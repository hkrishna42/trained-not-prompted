# D-0286: T3.3: protocol 5.4's normaliser outcome after round 1 (supersedes D-0251): the model-oracle stays primary, and every quality figure names the branch it covers

- Date: 2026-12-25T13:19:58Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0251

## Context

D-0251 made the model-oracle the primary normaliser under protocol 5.4's validity rule and quoted the quality report's largest gap (about 4e-7 of D). Round 1 (prof-or, prof-rl) found that this figure covers only the exact and restricted branches at L = 1, while the age-blind and base-stock branches, which carry much of the oracle's profit at full size, had no optimality evidence; and the planner D-0251 named has changed (D-0282, D-0283). The lead ruled that no score may use D-0251 until it is superseded. No official run exists, so no score has used it.

## Options considered

(a) the model-oracle stays primary (5.4's rule reads validity only, and both conditions hold for the planner as it now is), with the quality wording stated per branch; (b) hindsight's bound becomes primary; (c) defer the outcome until T2.6's worlds exist.

## Decision

(a). NS uses J(oracle) - J(naive) as its gap; NS_h appears in every table as a secondary metric; the paper calls the oracle the reference planner, never a bound. The paper may state only, with its run: (1) on single-SKU instances with L = 1, shelf lives of 1 to 7 days and T = 180, where the oracle played the exact DP (28 rows) or the restricted DP (15), its largest gap to the exact optimum was 4.2e-7 of V* - E[J_naive] (quality, 43 of 54 rows solved, 33 distinct); (2) where the work budget restricts a SKU, the oracle plays the best, on model paths, of a restricted DP, age-blind plans and (L > 1) base-stock rules, which is not an optimum: on six solvable instances with the budget forced to a twentieth (L = 1, 2, 3; capacity 6 days), the plan chosen was within 4.3% of D* where it was the restricted DP, within 5.5% on non-perishables, and 23.6% (base-stock, life 3 days, L = 2) and 28.6% (age-blind, life 8 days, L = 1) below the optimum on the two perishable instances where another branch was chosen (branches); (3) on the constructed full-size world those branches carry, over seeds 0 to 3 at nominal, 27.4% (restricted) and 38.6% (age-blind) of the oracle's profit, and at d_L +4 and +6 at seed 0, 96.5% and 99.0% (exact SKUs 3.5% and 1.0%); (4) on one SKU at nominal (SKU 45, age-blind, life 12 days) naive is ahead of the oracle in expectation at two of four mornings by about 0.24% of its profit. Runs: R-20261225-024533-c9838a (quality, branches), R-20261225-033722-91530c (full_size), R-20261225-113544-67ea15 (lead_time), scratch from the worktree; the cited runs from main must reproduce them (T3.3-expected.md)..

## Why

5.4's rule reads two conditions, the brute-force checks and a full-size run, and both hold for the corrected planner (the brute-force sections expectimax, sequences, hindsight and monte_carlo all pass in R-20261225-024533-c9838a, value for value as in the cited R-20261224-235351-aa54a3; the oracle runs at N = 50, T = 180 under both regimes in R-20261225-033722-91530c and at four lead-time levels in R-20261225-113544-67ea15). The rule does not read the oracle's quality, so the branch gaps do not change the outcome; they change what the paper may say about it, which is why the wording is fixed here. (b) is not what 5.4 says when its conditions hold. (c) leaves every NS figure without a scale for no gain in validity. Protocol 5.4's make-up of D (prof-or's major) is the lead's question for protocol-author and is not decided here.

## How we would know it was wrong

as D-0251 (a brute-force check is invalidated; the oracle cannot run on T2.6's worlds within the campaign's time; an arm beats the hindsight bound on any pair), each a deviation under protocol 12; and, for the wording: a branch's gap on solvable instances beyond what is stated, or shares of profit by branch on T2.6's worlds far from those stated (T3.3a measures them); or naive ahead of the oracle in expectation on many SKUs of T2.6's worlds.
