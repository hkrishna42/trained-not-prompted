# D-0199: T3.3: the hindsight bound is one mixed-integer programme per SKU over the realised demand table, relaxed only by free issuance and by sales below min(demand, stock); the reported value is HiGHS's dual bound plus a relative margin of 1e-6

- Date: 2026-12-24T09:16:10Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.5 and env_spec 14.4 require hindsight's reported value to be a proven bound (the optimum, or a dual bound of a per-SKU problem with the spec's constraints or a relaxation of them); an incumbent without a proven bound is not a bound. Given the shocks, demand on day t at index j is a number (D-0137). SKUs are independent (D-0035). A perishable's exact state (on hand by age) makes an exact deterministic DP infeasible at full size; scipy 1.18.1's milp (HiGHS) reports mip_dual_bound.

## Options considered

(a) exact deterministic DP over the true state per SKU (exact, but exponential in the shelf life); (b) the LP relaxation only (always solvable, looser on case packs, fees and the price choice); (c) a Lagrangian or capacity-free relaxation solved by DP (looser, more code); (d) a MIP per SKU with the spec's constraints (case packs, Q_max, capacity on inventory position after the order, the price grid and regime rule, lead times, shelf lives with write-off after sales on the last day, lost sales) and two relaxations, free issuance across cohorts and sales allowed below min(demand, stock), solved by HiGHS, reporting its dual bound

## Decision

(d), experiments/refmip.py. Perishables: one variable per cohort and day of its life; non-perishables: one stock balance. Orders that would arrive after day T-1 are fixed at zero, which loses nothing (they only pay a fee). The reported value per SKU is the dual bound plus 1e-6 x max(1, |bound|) for solver tolerances; if the tree gives no bound the LP relaxation's optimum is used, and if that fails the trivial bound sum_t max_j max(0, (p_j - c) D[t, j]); each SKU's method is reported. Time limit 120 s and relative gap 1e-6 per SKU. The arm plays the incumbent plan so that its record exists; its profit is never reported as hindsight.

## Why

Every arm's action sequence with the simulator's sales, issuance and write-offs is a feasible point with the same objective (argument in docs/T3.3_reference_bounds.md section 5), so the programme's optimum, and hence the dual bound, is at least every arm's profit on the pair. The relaxations only enlarge the feasible set; under FIFO (phi = 0, the only value any run uses) they cost little, since the simulator already sells oldest first. A time limit can loosen the bound but never invalidate it. (a) does not scale; (b) is valid but much looser for slow movers with large packs; (c) is looser and more code.

## How we would know it was wrong

Any arm's profit exceeds the bound on any pair (protocol 10.6); or the bound's relaxation gap against the exact hindsight optimum on FIFO instances exceeds a few per cent; or the method falls back to lp or trivial on many full-size SKUs; or a time limit binds often enough that the bound differs between machines in a way that matters.
