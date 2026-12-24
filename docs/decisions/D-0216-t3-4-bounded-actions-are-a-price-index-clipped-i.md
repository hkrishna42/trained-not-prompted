# D-0216: T3.4: bounded actions are a price index clipped into [lo, hi] and an order-up-to level j of 0..20 as j/20 of capacity, ordered in whole cases, never above the room under capacity or Q_max

- Date: 2026-12-24T20:13:05Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.4's acceptance asks for bounded actions. env_spec 6 clips prices into [lo_i, hi_i] and orders to the room under capacity, and counts each clip. One network serves SKUs whose capacities range from a few cases to hundreds of units, so an order in cases is not comparable across positions. Protocol 4.3 holds pipeline at evaluation.

## Options considered

Price: a mask on the 8 logits vs a clip of the sampled index into [lo, hi]. Order: cases 0..Q_max; an order quantity as a share of capacity; an order-up-to level as a share of capacity on the inventory position.

## Decision

Per SKU, a MultiDiscrete([8, 21]) action. The price index is clipped into the SKU's [lo, hi] before the simulator sees it. Level j orders the fewest whole cases that bring the inventory position up to at least j/20 of capacity, capped at the room floor((cap - IP)/pack) and at Q_max, so neither simulator clip fires in the free regime at lead time 1 (tested). IP is on hand plus pipeline as the held observation shows it: at evaluation the decoder, like the network, sees pipeline at 0, so at lead-time levels the simulator's own clip may act and is counted.

## Why

A share of capacity is scale-free across positions, and capacity is an observed field. Order-up-to makes one level mean one target stock whatever is on hand, which a feed-forward policy can learn; a level step is about one day of demand at D_cap = 21. Clipping the price keeps the action space stock-SB3-compatible with no masked logits on either side of the cross-check; out-of-range indices alias the nearest allowed one. Reading the held observation keeps the hold's meaning: the trained policy meets stock on order nowhere.

## How we would know it was wrong

A train-world episode shows price_clips or order_clips above 0 for ppo in the free regime; the 1/20-of-capacity step is too coarse for short-life fast movers (T3.6 finds more levels better); or reviewers read the decoder's use of the held pipeline as a way round the hold.
