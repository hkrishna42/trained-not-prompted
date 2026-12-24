# D-0206: T3.3: the oracle's two truncations: a work budget of 2e6 per price-day sets a planning capacity in whole cases, searched upward from one case; sales outcomes of probability at most 1e-12 are left out and re-planned if met

- Date: 2026-12-24T09:39:29Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0203's exact DP is exponential in the shelf life times the cases of capacity. On a constructed world of the official shapes (N = 50, T = 180, env_spec 15.3's packs and shelf lives, mean sales 0.2 to 40 a day; scratch probes, not citable) the full-capacity DP is out of reach for medium-life SKUs, and an enumeration probed at too large a capacity cost tens of seconds before giving up. Fast medium-life perishables (pack 24, life 8 to 11 days, 15 to 45 units a day) were the hardest: raising the budget fivefold bought about one case.

## Options considered

(a) truncate the planning shelf life; (b) merge old ages into one bin; (c) cap the number of cohorts on hand; (d) cap the inventory position the planner may order up to (cap_plan), the largest whole number of cases whose work fits a budget; for the budget, 1e6, 2e6, 5e6 or 1e7 per price-day; for outcome truncation, none, or a tail probability

## Decision

(d) with BUDGET = 2e6 state-outcome-order triples per price-day (experiments/refdp.py), searched by doubling from one case then bisection, an enumeration abandoned once its states alone imply more work than the budget (work >= states x the empty state's order choices); if even one case does not fit, one case. TAIL = 1e-12: sales outcomes above the smallest level whose upper tail is at most 1e-12 on every day and price are left out; a state they would lead to is re-planned from that day (report()['replans'] counts it). The exact DP of the quality report uses neither (tail 0, full capacity). bounds_check reports, for every SKU the budget restricts on the full-size world, its cap_plan in days of mean demand and its value at five times the budget.

## Why

(a) to (c) change the dynamics or the state the policy sees, so the plan's value would no longer predict its play and the true state could fall outside the model. (d) only removes actions, so the value is the exact expected profit of what the oracle plays and its cost is measurable. 2e6 kept the probe's whole-world planning near two minutes of CPU per episode (the cost protocol 8.7 needs); 1e7 gained one case on the hardest SKUs for several times the time. 1e-12 changes values by far less than a cent on every tested instance and lets fast movers drop impossible outcomes.

## How we would know it was wrong

On T2.6's worlds the restricted SKUs' value at five times the budget exceeds their value at the budget by more than a per cent or two, or their cap_plan is below their lead-time-plus-one-day demand; or replans are frequent; or the per-episode CPU makes tier1-v1 or shift-v1 infeasible (then the budget is revisited by decision, before any official run, reading only cost).
