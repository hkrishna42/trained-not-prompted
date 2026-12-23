# D-0047: env spec: SKU identity is stable and observable across worlds; every arm may carry per-item knowledge from train worlds

- Date: 2026-12-23T02:43:41Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r1 M5: the protocol (3.4) uses the same 50 items in every world, and pack, shelf life, lead-time class, department and list price are fixed per item, so the tuple identifies the item whatever order the arrays use. Round 1's per-world permutation of SKU positions therefore hid nothing from a learner, while making per-item memory harder for the classical arms.

## Options considered

(a) keep the per-world permutation (identity still recoverable from attributes); (b) randomise item attributes per world (a product's case pack and shelf life do not change between stores); (c) fix SKU positions across worlds in protocol 3.4's hash order and label them S01 to S50 in the text wrapper, so every arm can key per-item parameters on position

## Decision

(c). No M5 item_id appears. The paper says plainly that policies may carry item-level knowledge from train stores to test stores, as a chain's central team would, and every arm has the same access to it.

## Why

Identity was already observable in effect; (c) makes it explicit and equal for heuristic, pto, PPO and the language-model arms instead of available only to an arm that learns it from attributes. (b) would make the store less realistic in order to hide something a real chain knows.

## How we would know it was wrong

The board judges item-level memory across stores to make the held-out-store test too easy, in which case the held-out evaluation needs items held out too (a protocol change).
