# D-0045: env spec: unit cost follows the Lerner condition at the chain-wide elasticity estimate, inside a margin band per shelf-life class; elasticity clipped to the band; price lift capped

- Date: 2026-12-23T02:43:26Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r1 B2: with constant elasticity and c = (1-g) p_ref, the static profit-maximising multiplier is m* = (1-g)|b|/(|b|-1) for |b| > 1, and the top of the grid for |b| <= 1. At round 1's g = 0.25 and elasticity ceiling -0.2, every SKU with |b| < 2.67 has its static optimum at the top allowed price (static gain over list 10.7% to 73.6% by arithmetic on those assumed values). The naive anchor prices at list, so the normalising gap and any learned pricing gain would partly measure the clash between an assumed margin and an observational elasticity. Also m1 (margins should follow perishability, not cat_id) and M6 (after the x3 shift the elasticity floor gives a demand lift of about 2^20 at the 0.50 multiplier).

## Options considered

(a) round 1: margin by cat_id, elasticity in [-5, -0.2]; (b) keep the assumed margin, raise the elasticity ceiling until m* <= m_hi (|b| >= 2.67 at g = 0.25): the static optimum is still off list for most SKUs; (c) Lerner: unit cost c_i = p_ref_i (1 - 1/|b_hat_i|), where b_hat_i is the chain-wide item point estimate clipped into [1/g_hi, 1/g_lo] of a margin band per shelf-life class, so the list price is the static optimum at the point estimate; (d) widen the price grid so m* is interior, extrapolating the demand model beyond the data

## Decision

(c), with bands perishable g in [0.25, 0.45] and non-perishable [0.15, 0.35] (P30), and a cap on the demand lift from price, min(m^b, Lambda_max) with Lambda_max = 8 (P25). The world's elasticity is the clipped estimate times the protocol 3.5 draw ratio, times the shift scale in shift worlds. Round-1 P23 and P24 are replaced by the band. Before G2, T2.4 reports, on train and dev nominal worlds, the share of SKU-worlds whose best allowed grid price (stock not limiting) is a corner other than list, and the share of estimates clipped; above 10% corners, the band is revisited by decision before G2. The book unit cost reveals |b_hat_i| (chain knowledge) and this is stated in env_spec section 11; the world's draw and any shift stay hidden.

## Why

(b) leaves a static mispricing gain that the naive anchor cannot take and that is an artefact of two unrelated assumptions. (d) invents demand where the data have none. (c) is what a pricing manager would recognise: regular prices set at the chain's own elasticity estimate. At nominal, list is then statically optimal, so any pricing gain over naive must come from responding to stock, freshness or the world's draw, which is the joint skill the paper is about. Under the elasticity shift, list stops being optimal by design (protocol 8.1). The cap keeps demand finite and fill rates meaningful at every protocol level.

## How we would know it was wrong

T2.4's corner share exceeds 10% of train and dev SKU-worlds; or so many estimates are clipped that elasticity is in effect an assumption (the paper must then say so); or prof-stats or prof-or judge that tying book cost to the elasticity estimate leaks demand information that changes the ranking of arms.
