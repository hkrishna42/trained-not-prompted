# D-0232: T3.3: the oracle's settings after D-0231: budget 2e6 and tail 1e-12 kept; age-blind candidates at 2 to 10 days past the lead time, chosen and valued on 200 plus 200 model paths from a fixed seed

- Date: 2026-12-24T21:26:21Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0206

## Context

D-0206's wrong-if fired: on the constructed full-size world (scratch) the restricted planning capacity of fast medium-life perishables fell below their lead-time-plus-one-day demand. D-0231 adds age-blind candidates for every restricted SKU. Their settings, and whether the budget itself changes, need recording before any cited run; the choice reads only the anchor naive, never a compared arm.

## Options considered

Budget: keep 2e6 (the restricted DP stays a candidate, the candidates carry the fast sellers) or raise it; candidate grid: (3, 4, 5, 6) days as first tried in scratch, where one SKU chose the edge, or a wider grid; paths: fewer (cheaper, noisier choice) or more; draw seed: from the episode's seed, or fixed

## Decision

BUDGET = 2e6 and TAIL = 1e-12 as in D-0206; CANDIDATE_DAYS = (2, 3, 4, 5, 6, 8, 10) days of mean demand at list beyond L - 1; PATHS = 200 for the choice and 200 more, independent, for the winner's value; DRAWS = 20261225 with the SKU's position and the planning day as the generator's key, so the draws are the same in every episode and never touch an episode's shocks; Oracle(cache=...) may reuse a plan for any episode that starts from the same morning (no privileged key depends on the seed, D-0136).

## Why

With candidates in place a larger budget buys little: the restricted DP is kept only where it already wins. The grid spans short lives (2 days of stock) to long lives with fees (10 days); its edges are reported by each SKU's method, so a binding edge is visible. 200 paths give a choice whose noise is small beside the gaps that matter (the restricted fast sellers lost by tens of per cent) and keep the oracle's planning near its old CPU. A fixed seed makes the oracle deterministic given the morning, and independent of the run's seed, so it cannot learn the episode's shocks.

## How we would know it was wrong

A candidate at 2 or 10 days wins on many SKUs (widen the grid by decision, before any official run); choices change when PATHS is doubled on the same mornings; the age-blind standard errors are large enough to matter for NS (expected_profit_se beside D); or replans become frequent.
