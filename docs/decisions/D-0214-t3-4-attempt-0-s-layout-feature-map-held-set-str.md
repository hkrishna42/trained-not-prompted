# D-0214: T3.4 attempt 0's layout, feature map, held set, structural scales and normaliser constants (the record protocol 4.3 and 10.10 ask of T3.4)

- Date: 2026-12-24T20:12:59Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

4.1 registers a shared per-SKU policy; 4.3 asks T3.4 to record attempt 0's layout, feature map, structural scales, normaliser constants (epsilon, clip), whether any unheld input carries stock on order, and C computed for that layout and map (D-0159, D-0168, D-0170, D-0172, D-0175). T2.6's list does not exist yet. SKU demand rates span about 0.2 to 40 units a day, so raw unit counts differ by two orders of magnitude between positions that share one network.

## Options considered

Layout: one row per SKU (its fields then the store fields) vs one flat store vector. Map: none (raw fields, pooled normaliser) vs scale-free ratios. Normaliser: a library VecNormalize vs a pooled running mean and variance. Held set: computed by rule from source fields vs listed by hand.

## Decision

Layout: shared per-SKU, one row per SKU position with its own env_spec 10 fields then the store fields; one network for every row. Feature map (train.FEATURES): unit counts divided by the SKU's observed capacity (on_hand, sales_hist, spoiled_hist, case_pack), unit_cost divided by list_price, every other field raw, including pipeline, lead_time, order_fee, holding_rate, disposal_rate and pricing_regime. Held set: an output is held if every source field it reads is fixed, so at the G1 values C is exactly 4.3's list: every pipeline bin (0), lead_time (1), order_fee (0.25), holding_rate (0.25), disposal_rate (0), pricing_regime (0) (train.FIXED_G1; T2.6's list confirms it before G2). No unheld input reads pipeline, and the action decoder reads the held observation, so the policy reads stock on order nowhere. Structural scales per 4.3: capacity for raw unit counts (capacity, pipeline), list_price for list_price, 366 for day_of_year, 30 for shelf_life, 7 for price_range, 1 for indicators, one-hots, multipliers, rates, season and every ratio output; order_fee and lead_time none (an input without a scale in C_run raises). Normaliser: running mean and variance per column pooled over SKU positions and stores, SB3's RunningMeanStd update, prior count 1e-4, epsilon 1e-8, clip 10 (the bound of D-0175, enforced in code); updated in training only; C_run tracked per column pooled over positions; at evaluation C_run inputs enter as normalised x_train plus (x - x_train)/s, unclipped. A network input for the counts is one entry of one SKU's row, so a store field counts once per position.

## Why

Ratios to capacity make stock and sales comparable across SKUs whose rates differ a hundredfold, which a shared network cannot learn from raw counts. Passing C's fields through raw keeps C equal to the protocol's G1 list, which 8.6 and the S8 check rely on (pricing_regime must be a held input for S8's held days to be counted). Dividing pipeline by capacity would move it out of C into C_run, contrary to the G1 analysis. The pooled normaliser is what 4.3's pooled C_run needs, and SB3's own update keeps it comparable with the library.

## How we would know it was wrong

T2.6's list fixes a field this map treats as varying, or varies one in FIXED_G1 (C changes by rule); a frozen checkpoint's held set differs from this rule; a C_run input with a NaN scale is met at evaluation (the evaluator raises); or tuning finds the map itself is what limits the score (then a kept attempt changes it, and C, under 4.3).
