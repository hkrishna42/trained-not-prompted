# D-0035: env spec: SKUs are independent (no cross-price effects, no shared capacity, no joint order cost)

- Date: 2026-12-23T02:20:19Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Real stores have substitution between items, shared shelf and backroom space, and fixed costs per delivery rather than per item. Each couples SKUs. T3.3 must check the oracle and hindsight bounds against brute-force dynamic programming on tiny instances, and M5's observational, seven-day-averaged weekly prices give little hope of identifying cross-price effects.

## Options considered

(a) independent SKUs, coupled only through the shared calendar; (b) a shared on-hand capacity across SKUs; (c) a joint fixed cost per delivery; (d) cross-price or substitution terms in demand

## Decision

(a). Each SKU has its own capacity (an inventory-position cap) and its own per-line order fee. Listed in the limitations of docs/env_spec.md.

## Why

Separability makes the model-oracle and the hindsight bound per-SKU problems that T3.3 can verify exactly on small instances; (d) cannot be calibrated from the data and would be an assumption on top of a weakly identified own-price elasticity; (b) and (c) change the problem into a joint-replenishment one that none of the planned heuristics address and would need its own baselines.

## How we would know it was wrong

prof-or judges that coupling would change the ranking of arms (for example, that a trained policy's advantage in a real store would come from coordinating SKUs), or T2.4 finds strong evidence of substitution between the selected SKUs.
