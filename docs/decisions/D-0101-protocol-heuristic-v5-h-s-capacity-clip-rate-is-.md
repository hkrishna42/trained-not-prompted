# D-0101: Protocol heuristic v5: H*'s capacity-clip rate is a reported quantity (T3.1, in the pilot); S13 reads env_spec 14.3's per-SKU static-profit record from naive's official episodes (D-0100)

- Date: 2026-12-23T05:37:59Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0098

## Context

sim-engineer's v1.5.2 cross-check (seq 520). Doubt 2: with S = s + q, the order-up-to level is higher by q, so env_spec 6's capacity clip may bind often on slow non-perishables, and nothing reports how often H* is clipped. Item 3: S13 had no defined route, since true parameters reach only the reference arms (14.4) and test worlds only official runs (14.7); D-0100 adds a 14.3 record of each SKU's expected window profit at each allowed grid index, at true parameters, stock not limiting.

## Options considered

Clip rate: unreported; reported in the pilot; also used to adjust theta or capacity. S13: compute from the world files in analysis code (no route); read the D-0100 record from naive's official episodes.

## Decision

Everything in D-0098 stands, plus the following. T3.1 reports, for every heuristic version the pilot runs (attempts 0 to 5), the share of SKU-days on which the capacity clip reduced H*'s order, by shelf-life class, from the episode records' clip flags; the paper prints the kept version's rate beside the kept m_Q; it changes no theta, formula or capacity. S13's Gamma_{i,w} is the D-0100 record's value at the best allowed index minus its value at list, read from naive's free-regime official episodes in tier1-v1; S13 adds no reader of the privileged channel and no run.

## Why

A heuristic whose orders are often clipped is not the policy its formulas describe, so a reader must see the rate. Reading S13 from a record the simulator writes into an episode that runs anyway keeps the privileged channel to its three named callers.

## How we would know it was wrong

The kept version's clip rate is high on a shelf-life class (then the paper says H*'s batching is capacity-bound there, which is a property of the store, and does not retune); or the D-0100 record is missing from naive's episodes (then S13 is reported as not computed and T2.3 is not passed).
