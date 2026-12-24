# D-0200: T3.3: five readings where the spec leaves the reference arms open: the constrained rule is planned, not clipped; the demand map is rewritten in the simulator's shapes; the runner records hindsight's report; naive's anchor is exact; yesterday's index is read from the observation

- Date: 2026-12-24T09:16:32Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 14.4 and protocol 4.5 fix what the three reference arms know and what hindsight reports, but not how they meet S8's constrained regime (prof-or T2.3d r1 minor: plan under the rule, not plan freely and get clipped), how T3.3's solver computes D-0137's map, how the runner learns hindsight's bound (T2.8's runner, unmerged, records only the episode's profit), how 4.5's exact pricing share gets its naive anchor, or what the held index is on day 0.

## Options considered

(1) constrained regime: plan freely and let the simulator clip, or plan within the rule; (2) demand map: import storegym.env.quantile, or write the map again; (3) hindsight's value: a separate script per pair, or the arm exposes it to the runner; (4) naive's anchor in the exact pricing share: Monte Carlo, or exact; (5) the held index on day 0: assume list (the simulator's reset value), or read it from price_hist

## Decision

(1) within the rule: every index at most list; a non-perishable's index is a state variable in the DP and a constraint in the MIP, changing only on Saturdays (M5 wday 1), with day 0 held at yesterday's index; perishables move daily at or below list. (2) Written again in refmodel.demand_table with the simulator's array shapes and checked equal to the record element for element. (3) act.report() on every reference arm; hindsight's report()['bound'] is the value protocol 4.5 reports, and T2.8's runner must write it (and the oracles' report) into the episode summary: an open item for the lead. (4) Exact: experiments/naive_exact.py propagates the distribution of (state, u) forward. (5) Read from price_hist's last column, which equals list on day 0.

## Why

(1) A clipped free plan is a different, worse policy than the constrained optimum, and a free bound is looser than the constrained one, so planning within the rule is what makes S8's anchors what they claim. (2) Importing the simulator's function would make the test of the map compare the simulator with itself; rewriting it in the same shapes keeps the floating point identical, and the record check is exact. (3) A separate script would score hindsight outside the campaign that runs every arm. (4) 'Computed exactly' in protocol 4.5 should cover the denominator too. (5) Reading the observation is right whatever the reset value.

## How we would know it was wrong

(1) any reference arm has price_clips > 0 in any regime; (2) the map differs from the record on any world; (3) T2.8's runner merges without recording report()['bound'], so tier1-v1's hindsight values would be incumbent profits, not bounds; (4) naive_value departs from naive's simulated mean by more than sampling error; (5) price_hist's last column ever differs from the index the simulator holds.
