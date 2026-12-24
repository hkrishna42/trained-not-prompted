# D-0203: T3.3: the model-oracle is the exact finite-horizon DP of each SKU's MDP over the states reachable from the morning, restricted only in the inventory position it may order up to

- Date: 2026-12-24T09:26:30Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.5 and env_spec 14.4 make the model-oracle a reference policy that knows every true parameter, t and T, but not the shocks. Its full-size DP cannot be solved exactly (61 age bins, 12 pipeline bins), so T3.3 reports its gap to exact DP on the largest solvable single-SKU instances, and protocol 5.4 makes it the primary normaliser if it passes its brute-force checks and runs on full-size worlds. SKUs are independent (D-0035). Nominal worlds have L = 1 for every class (P38), shelf lives of 3 to 21 days and capacities near 21 days of demand (P39).

## Options considered

(a) rollout of a base-stock policy with a Monte Carlo lookahead; (b) a rolling sample-average or certainty-equivalent MIP, as pto but with the true parameters; (c) policy search over a parametric class (base-stock levels, markdown thresholds) by simulating the true model; (d) approximate DP on an aggregated state (total stock, age buckets) with a one-step lookahead on the true state; (e) the exact DP of each SKU's MDP over the morning states reachable from day 0's, restricted to orders that keep the inventory position at most cap_plan when the work would exceed a budget

## Decision

(e), experiments/refdp.py. Backward induction from day T-1 at the true demand pmf, over every reachable morning state (on hand by age 0..S-1, units ordered 1..L-1 days ago, and the held index of a non-perishable under the constrained regime), with exact env_spec 3 dynamics and env_spec 7 rewards; a non-perishable with L = 1 has its own exact one-dimensional path over the whole capacity. Solved once on the morning of day 0, played by look-up, re-planned from the day if a state outside the enumeration appears. oracle-list is the same planner with the index set {5}. Its value at day 0 is reported by act.report() as expected_profit.

## Why

Where the work fits, (e) is the optimum, so on those SKUs the oracle is exact rather than merely strong. Where it does not, the restriction is on actions only: the dynamics stay exact, the DP's value is the exact expected profit of the policy the oracle plays, and its shortfall from the unrestricted optimum is the cost of the restriction alone, which the quality report measures against the exact DP and the Monte Carlo check confirms against the simulator. (a) and (c) carry sampling noise and give no exact value of their own play; (b) plans every later decision with that scenario's future known, so it is optimistic in planning and no better grounded; (d) changes the dynamics, so its value predicts nothing about its play and the true state may fall outside its model.

## How we would know it was wrong

The quality report shows the oracle's gap at more than a few per cent of V* - E[J_naive] on solvable instances; or on T2.6's worlds many SKUs are restricted (report()['restricted_skus']); or a tuned arm beats the oracle in expectation on many dev pairs at L = 1 (protocol 5.4 reports it; it would point at the restriction); or the oracle's mean profit over seeds departs from its own expected_profit by more than sampling error; or, under the lead-time shift, the restriction leaves fast movers with less than the lead-time demand (docs/T3.3_reference_bounds.md section 8).
