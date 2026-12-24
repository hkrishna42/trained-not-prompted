# D-0211: T3.3: the hindsight bound per SKU is the exact hindsight optimum where an exact deterministic DP fits, else a mixed-integer programme's root dual bound; plus a relative margin of 1e-6

- Date: 2026-12-24T19:58:22Z
- Actor: baseline-engineer
- Session: S-0423
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0199

## Context

D-0199 chose one programme per SKU solved to a 1e-6 gap with a 120 s limit. On scratch probes at the official shapes (not citable) that took tens of seconds per SKU, often stopped at the time limit (so the bound would differ between machines), and on a slow mover its linear relaxation was far above the optimum because fractional cases avoid spoilage. A non-perishable at L = 1 (every nominal one, P38) and slow movers with small capacities have few reachable true states.

## Options considered

(a) D-0199 as it was; (b) the programme only, with a node limit instead of a time limit; (c) route by size: an exact deterministic DP over units on hand for a non-perishable at L = 1; an exact deterministic DP over the true state enumerated forward day by day when its transitions fit a budget; otherwise the programme, reduced and stopped at the root node

## Decision

(c), experiments/refmip.py. Route 1 (_line) and route 2 (_exact, DP_WORK = 3e7 transitions) use the simulator's own day (forced sales min(demand, stock), FIFO with phi, write-off, ageing via refdp.post_sale and next_state) and relax nothing: their value is the exact hindsight optimum and their plan replays to it. Route 3 is D-0199's programme with: per-day removal of dominated indices (same demand as a higher allowed index; not for a held non-perishable); each order capped at the cases that could sell in its cohort's life; a morning on-hand balance so that capacity rows are short; HiGHS stopped at relative gap 1e-4 or at the root node (node limit 1), with a 600 s safety limit. The reported value per SKU is the route's value plus 1e-6 x max(1, |value|); fallbacks lp and trivial as in D-0199. Each SKU's method (dp, mip, lp, trivial) is reported.

## Why

Routes 1 and 2 are bounds because they are the maximum over every applied action sequence, so they are as tight as any bound can be and need no solver. The reductions in route 3 remove only dominated or useless options, so the programme's optimum is unchanged (docs/T3.3_reference_bounds.md section 5). A node limit, unlike a time limit, gives the same bound on every machine; in the probes more nodes improved the incumbent, which is never reported, far more than the dual bound. (a) is slow and machine-dependent; (b) is valid but slower and looser for slow movers than an exact DP.

## How we would know it was wrong

Any arm's profit exceeds the bound on any pair; route 1 or 2 differs from the brute-force hindsight optimum on any tested instance, or its plan does not replay to its value; the forced programme's gap to the exact optimum on FIFO instances exceeds a few per cent; the safety limit binds; or route 3 covers so many full-size SKUs that hindsight's CPU per episode makes tier1-v1 or shift-v1 infeasible.
