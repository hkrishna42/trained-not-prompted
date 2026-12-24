# D-0201: T3.3: the instance sizes of the brute-force checks and of protocol 4.5's exact-DP quality report

- Date: 2026-12-24T09:17:12Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.3 must check both reference arms against brute force on tiny instances, and report the oracle's and oracle-list's gaps to exact DP on the largest single-SKU instances the exact DP can solve, with short shelf life, short lead time and T = 180 (protocol 4.5). No T2.6 world exists, so every instance is a constructed small configuration (env_spec 14.6) built in code. Brute force is exponential; the exact DP's work grows with the shelf life times the cases of capacity.

## Options considered

Fewer, larger instances (more realistic, fewer configurations checked); many tiny instances that each exercise one mechanism (packs, phi, lead time 2 and 3, zero inflation, the costs d, pi_L, v_T, the constrained rule, shifts); for the quality report, a fixed list of shelf lives and demand levels, or a search for the largest solvable size

## Decision

Brute force: TINY, 14 one-SKU instances in experiments/bruteforce.py (pack 2, capacity 4 to 12 units, 3 to 6 prices, stock at several ages on day 0), each isolating a mechanism: expectimax at T = 4 or 5 (T = 3 at L = 3), both price modes, seeds 0 and 1; every action sequence replayed in the simulator at T = 3 with orders of 0 to 2 cases; the exact hindsight DP at T = 15, seeds 0 to 2. Monte Carlo: three one-SKU instances at T = 60 (perishable S = 3; S = 4 with L = 2, zero share 0.2 and every cost term on; a constrained non-perishable), 200 seeds each. Quality report: one SKU, L = 1, T = 180, shelf life 1, 2, 3, 4, 5 or 7 days, mean sales 1, 2.5 or 6 a day at list with a weekly pattern, pack by P34, D_cap 21, n_min 2, J_init 3, margin 0.35 with elasticity -1/0.35, prices 0.70 to 1.10 of list, seeds 0 to 2; the exact DP is attempted when its work is at most 1e8 per price-day and its states at most 3e5, else the row says not solved. Full size: N = 50, T = 180 at the sealed shapes, packs, shelf lives and lead times by storegym.assign, mean sales spread 0.2 to 40, both regimes, seed 0; and the oracle alone at d_L = +2 and +6, descriptive.

## Why

Tiny instances that each switch on one mechanism localise a failure; the replay brute force uses no model at all, and the exact hindsight DP, itself checked against the replay, reaches horizons where the relaxation's size can be seen. The quality ladder spans the short-life class and the demand levels at which the oracle's work budget starts to bind, so the report shows both exact and restricted rows. The full-size world follows the spec's own assignment rules, so its packs and capacities have the shapes the real worlds will have, without pretending to be calibrated.

## How we would know it was wrong

A mechanism fails on T2.6's worlds that none of these instances switches on; or the quality report solves no instance on which the oracle is restricted (then it says nothing about the restriction); or T2.6's SKUs have shapes (shelf life times cases of capacity) far outside the ladder, which T3.3a should check against restricted_skus.
