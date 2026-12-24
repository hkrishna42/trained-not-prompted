# D-0157: env_spec 5.1: every world's negative-binomial size k_i is at least k_min = 0.01; the parameter file carries max(fitted k_i, k_min), the loader refuses a smaller k_i, and T2.4 reports how many item-stores the floor sets; the zero-inflated map's conditional shock is held below 1. Fixed before any fit, from computation alone (test-engineer T2.3 r1 major 2 and minor)

- Date: 2026-12-24T03:41:17Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer's T2.3 review (docs/reviews/task-T2.3__test-engineer__r1.md, major 2): the loader accepts k down to 1e-12 (world.py line 138), and the demand draw (scipy nbinom.ppf, D-0148 (3)) slows sharply as k falls. The review's scratch run R-20261224-033424-0bead1 times the top shock cell: milliseconds at k = 1e-3 (lam 1 and 160), seconds at 1e-6, over a minute at 1e-9. So T2.6 could generate a world that does not finish. Its minor: in the zero-inflated map, q = (u - pi)/(1 - pi) can round to exactly 1.0 at the top shock cell, giving infinite demand and a NaN reward at pi_L = 0. P17 (k_i) and P18 (pi_i) are DATA from T2.4, which has not started and cannot before T1.9; no M5 value has been read (D-0151), and none informs this choice. As k falls the count family puts nearly all its mass at zero and the rest on very large counts; the variance is lam + lam^2/k.

## Options considered

(a) a floor k_min in the spec: the parameter file carries max(k_hat_i, k_min), the loader refuses k_i < k_min, T2.4 records the count it sets; (b) a constraint in T2.4's fit only, with no loader check; (c) no floor: a faster or truncated quantile in the simulator; (d) a floor from data, chosen after T2.4's fits. Value, if a floor: 1e-3 (the smallest value the review measured as fast), 0.01, or 0.1 and above

## Decision

(a), with k_min = 0.01, a design value. env_spec 5.1 states it; section 0's loader refusals and section 16 item 15 add it; a new section 16 item asks T2.2 to test that the loader refuses k_min minus a little and accepts k_min, and that a draw at k_min, at lam = 10^4 and the top shock cell, returns a finite integer under a test timeout. T2.4 records, in the run that fits P17, the number of item-stores whose fitted k_i is below k_min; the parameter file then carries k_min for them; protocol 10.10's T2.4 row and 13.1 report the count. If it exceeds 5% of the item-stores fitted, the lead files a question for Hari under D-0036 before G2. After T2.4's first run that reads M5 sales, a change to k_min is a deviation (protocol 12). For the zero-inflated form, the map's conditional shock is min(q, the largest double below 1), so the top shock cell gives a finite demand; T2.2 adds the regression test (pi > 0, top cell, demand finite).

## Why

(b) leaves the hang reachable from any file the loader is given, a test configuration included. (c) treats the symptom: the distribution at tiny k is still degenerate, and a truncated quantile changes the shocks' map that common random numbers rest on (D-0137). (d) chooses the floor after seeing the fits, a forking path, and D-0151 forbids it before T1.9. On the value: 1e-3 is where the review measured the draw as fast, but only up to lam 160; 0.01 keeps a factor of ten in hand for larger lam (fast movers at a markdown with Lambda_max and a demand-level shift), and its variance-to-mean ratio of 1 + 100 lam is still extreme, so it binds only on series that look like a few huge sales among zeros. 0.1 or more would be a modelling choice that could bind often, and nothing before the data supports it. If the floor binds, it understates that SKU's dispersion, which makes the store slightly easier for every arm and lowers the value of safety stock; the count and the 5% question make that visible. The q guard changes one cell in 2^52 per SKU-day and removes an infinite demand.

## How we would know it was wrong

T2.2's test shows a draw at k_min and lam = 10^4 that does not finish within the test timeout on the recorded machine (the floor is too low for computation); or T2.4 finds more than 5% of item-stores below k_min (the floor then reshapes the calibrated store, and Hari decides before G2); or a reviewer shows a configuration the loader accepts in which a draw does not terminate.
