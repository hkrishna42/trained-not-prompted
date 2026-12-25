# D-0255: T3.2: pto's planner as built, extending D-0252: outdating-adjusted reorder position, no later-day markdown, 128 Sobol scenarios

- Date: 2026-12-25T01:27:13Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0252 fixed the design before the planner was written and named a too-narrow later-day policy class as a way to be wrong. Comparing the planner, given the TRUE demand distribution, with the exact DP (refdp.solve) on constructed one-SKU instances (scratch, not a registered run, no world family, no other arm) showed that gap on slow, erratic perishables: about 0.88 of the optimum on the worst instance (shelf life 3, mean 1 a day, k 1, pack 2) however many scenarios were used. All ratios here are scratch design checks and may not be cited as results.

## Options considered

Later-day policy: (a) reorder on total position, as D-0252; (b) leave out units due to expire before an order placed that day could land and not expected to sell by then, protocol 4.10's W_i idea; (c) add a later-day markdown on ageing stock; (d) both. Scenarios: (e) independent permuted strata per day; (f) a scrambled Sobol net per SKU; M of 128, 256 or 512. First morning: (g) 2 alternations of coefficients and k; (h) 10.

## Decision

(b), (f) with M = 128, (h). No later-day markdown: today's price is still searched over every allowed index jointly with the order, every morning. M, a power of 2 because of the Sobol net, stays a tunable in PARAMS.

## Why

Nine perishable instances, 2 seeds, M = 1024: (a) 0.976 mean, (b) 0.991 with the worst instance going from 0.875 to 0.999; (c) 0.968, (d) 0.975 to 0.990 for more candidates. At M = 128 over 6 seeds, (f) 0.983 against (e) 0.977; at 256, 0.985 against 0.984, at more time per plan. Final code, 12 instances, 3 seeds: mean 0.989, lowest instance 0.964, lowest single seed 0.944. With 2 alternations a true k of 4 was estimated at 2 on the first morning. Time, one full-size constructed episode each (180 days, 50 SKUs), scratch, on a machine at load 50 to 85: 25 to 36 CPU s across free, constrained, lead time +6 and halved-shelf-life-factor worlds, against D-0252's target of 60.

## How we would know it was wrong

The gap to the exact optimum on perishables with lead times above 1 (none were solved here) is clearly larger than on these instances; or prof-or judges that a plan whose later days follow a parametric policy is not 4.9's plan; or a registered timing exceeds 60 CPU s per episode.
