---
name: lab-sim-testing
description: How to test and attack the store simulator. Covers invariants, determinism, no-peek tests, text-wrapper parity and exploit audits. Use when writing simulator tests, implementing the simulator or reviewing it.
---

# Testing the simulator

Every result in the paper passes through the simulator. A reinforcement learner optimises whatever
the code actually rewards, so every accounting slip becomes a "policy".

## Invariants (property tests over random policies and random worlds)

For every SKU and every day:

```
stock[t+1]  = stock[t] + arrivals[t] - sales[t] - spoiled[t]        (units are conserved)
sales[t]    = min(demand[t], sellable[t])                            (lost sales; demand itself is hidden)
cash[t+1]   = cash[t] + revenue[t] - purchase[t] - holding[t] - order_fees[t]
arrivals[t] = orders placed at t - lead_time                         (nothing appears or vanishes in transit)
stock, pipeline, sales, spoiled >= 0;  prices and orders inside their bounds
units spoil oldest first; nothing is sold after its shelf life
profit reported at the end = sum of the daily terms above
```

Use a property-based testing library to generate policies and worlds. Add the Gymnasium environment
checker.

## Determinism and paired randomness

- Same world, seed and actions give bit-identical trajectories (compare a hash).
- Demand randomness comes from its own stream, indexed by (world, seed, day, SKU), and does not
  depend on the actions taken. Two different policies on the same world and seed face the same
  underlying shocks. Without this, paired comparisons are not paired.

## No peeking

- Perturb demand parameters or shocks for days after `t`. Observations and any baseline's actions up
  to day `t` must be unchanged.
- The observation holds no true parameters, no future calendar effects beyond what a manager knows
  (the public calendar is fine; future demand is not), and no world identifier that would let a policy
  memorise worlds.
- Baselines and the oracle are run through the same test, with the oracle's extra information stated.

## Text-wrapper parity

Parse the text observation back into numbers and compare with the array observation. Every field in
one appears in the other. Record tokens per day.

## Test the tests

In a scratch worktree, break the simulator on purpose (sell spoiled units, skip the holding cost,
deliver orders a day early). Each break must turn at least one test red. A break that stays green is
a missing test.

## Exploit audit (red-team at G2 and G3)

Scripted probes: price at each bound all episode; order nothing; order the maximum every day;
alternate extremes daily; liquidate on the last day; order just before a known event. Then random
search over simple parametric policies for the highest profit. Look for: profit above the oracle
bound, profit that grows without limit with an action bound, negative costs, stock that was never
bought. Each finding becomes a failing test first, then a fix, then the audit is rerun.

## After the freeze

The simulator is frozen at G2. A bug found later is a decision record, a board review, a fix, a new
freeze, and a rerun of every official result. That cost is why the testing happens now.
