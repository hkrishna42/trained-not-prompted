# D-0096: Protocol heuristic v2: H* with a shelf-life-aware critical ratio and an additive safety offset, the reorder-gap cap on perishables only, estimated-withdrawal ordering, ceil case rounding; the static price stays list plus a shared offset and the spec's parity sentence changes

- Date: 2026-12-23T05:08:34Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0092

## Context

G1 r2, prof-or B2: the one-day CR (at most g, 0.25 to 0.45) gives every perishable z < 0, and a multiplier in 0 to 3 can never make it positive, so H* could hold no safety stock where the ranking is decided. B3: the reorder-gap cap mu_hat * max(shelf_life, 1) disables (s,S) for non-perishables. M5: on-hand units that will expire unsold count as cover. M6: env_spec 5.2 says the heuristic can hold any static per-SKU price; H* has one shared offset. m5: round vs ceil. m6: dropping sold-out days biases the rate low.

## Options considered

B2: a tuned service level per class; a shelf-life-aware CR plus an additive offset. M6: a per-SKU static price by formula from observed fields; keep the shared offset and change the spec sentence.

## Decision

Everything in D-0092 stands, plus the following. CR_i for SL_i >= 1 is g / (g + (1-g)(1+d)/SL_i + r(1-g)/365), equal to env_spec 7.1's one-day form at SL = 1 and rising to the non-perishable form, which applies at SL = 0. S_i = mu_L + (z(CR_i) + Delta_z[c]) sigma_L, with Delta_z per shelf-life class in -2 to +2, attempt 0 = 0, replacing m_S (theta stays at 15 values). At attempt 0 and assumed d = 0, z(CR) is +0.32 to +1.04 for 5- to 7-day items across g = 0.25 to 0.45. q_i = m_Q EOQ for non-perishables and m_Q min(EOQ, mu_hat SL) for perishables. Ordering uses IP' = IP - W, W the projected FIFO outdating max over k <= min(L+1, SL) of (E(k) - mu_hat k)+, which is estimated withdrawal (Broekmeulen and van Donselaar 2009) and needs no action. Order ceil((S - IP')/case_pack) cases when IP' <= s and IP' < S. The static price stays list plus the shared offset b: a per-SKU static formula from observed fields gives list for every SKU, because list is the static optimum by construction, the inventory-cost correction is about 0.3% against a 10% grid step, and the prehistory is at list with no write-offs; so env_spec 5.2's parity sentence changes instead. 4.10's limits add the low bias from dropping sold-out days.

## Why

Each fix removes a way the frozen class was weak by construction: no safety stock on perishables, no (s,S) where the fee matters, doomed units counted as cover. A per-SKU static price that always returns list would be a formula with no effect, while changing one spec sentence keeps the pair consistent.

## How we would know it was wrong

prof-or finds the shelf-life-aware CR misstates the service level badly on train worlds (Delta_z then carries the correction, and the paper reports the kept values); or a SKU's static optimum is shown to sit a full grid step from list at nominal (then the shared offset is too coarse, and a per-SKU level is needed by amendment before attempt 0).
