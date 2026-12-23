# D-0048: env spec: perishables have a smallest case pack (default 4 units), so slow perishables can have cases larger than shelf-life demand

- Date: 2026-12-23T02:43:48Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r1 M2: round 1's rule (pack = largest grid value up to 2 days of chain-wide mean sales) gives the slowest items packs of 1 and ties no pack to shelf life. It removes the hardest real case, a slow perishable whose case outlasts its shelf life, which is where base-stock policies spoil and markdowns pay.

## Options considered

(a) round-1 rule; (b) the velocity rule with a minimum case for perishables, pack_i = max(pack_min, largest grid value <= kappa_pack mu_bar_i); (c) fixed packs per class whatever the velocity

## Decision

(b): pack_min = 4 units for perishables (P42, range 1 to 12), 1 for non-perishables; kappa_pack = 2 days (P34), its range widened to 0.5 to 14 days. Arithmetic on assumed values: at mean demand 0.5 a day, shelf life 5 days and a case of 4, at least 1 - 2.5/4 = 37.5% of each case spoils at list price when cases are ordered one at a time. Before G2, T2.5 reports from the parameter file the share of perishable SKUs that cannot be stocked at a profit at list price ordering one case at a time (min(1, mu S / pack) <= 1 - g); above 20% of perishable SKUs in train and dev worlds, pack_min is revisited by decision before G2.

## Why

Real perishables come in cases that do not shrink with velocity; (a) makes the slow perishables easy, (c) ignores velocity entirely. (b) keeps fast movers sensibly packed and puts the hard case in the nominal store, where the value of markdowns and of joint pricing and ordering can show. The guard stops the store filling with SKUs no policy can stock.

## How we would know it was wrong

The T2.5 share exceeds 20%; or sensitivity runs at pack_min 1 and 12 (if the protocol registers them) reorder heuristic and PPO, in which case the paper reports the dependence.
