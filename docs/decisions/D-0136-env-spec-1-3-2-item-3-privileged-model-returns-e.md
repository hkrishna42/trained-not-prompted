# D-0136: env_spec 1.3.2 (item 3): privileged('model') returns exactly a fixed key set: the true values the dynamics read, in resolved form, nothing the observation already carries unshifted, and nothing that depends on the seed

- Date: 2026-12-24T02:01:31Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Spec 14.4 says kind 'model' gives every true parameter, any shift factor, t and T, not the shocks, but names no keys (prof-or T2.2 r1, model-channel major and question 5). A channel that returned book values would make oracle a book-value planner on shift worlds, and every NS on the shift study would then be normalised by the wrong reference. The world schema of D-0109 is resolved: true demand is a per-day log mean at list, not the calibrated coefficients.

## Options considered

(a) leave 'every true parameter' open, for T2.3 to choose; (b) the calibrated coefficients (alpha, tau, seasonal, weekday, event and SNAP effects); (c) a fixed key set in resolved form: the quantities the simulator's dynamics and reward read, at true values.

## Decision

(c). The keys are t, T, W, shift, lambda_max, picking_share, order_fee, disposal_rate, lost_sale_penalty and terminal_value. Per SKU (N): lead_time, shelf_life, unit_cost, holding_cost, elasticity, dispersion and zero_share. Per day: log_mean_at_list, (W+T) x N, row r for day r - W, with log(1 + s_D) included. hindsight adds shocks, of the same shape and row convention. Fields the observation carries and no shift moves (case_pack, list_price, price_range, capacity, pricing_regime) are not repeated. t is the number of steps taken in the episode. The values are copies. No key depends on the seed.

## Why

A fixed key set is what lets a test compare each value with the world's truth under every shift factor, and assert that the set is exactly this one. The resolved form is what the dynamics use, so the oracle plans against the same model the simulator runs, and T2.6 can produce it from any calibrated coefficients. Seed-independence is testable in one comparison (two seeds, one world) and proves that no key carries the shocks or realised demand. Copies keep a reference arm from changing the simulator.

## How we would know it was wrong

T3.3's oracle or hindsight solver needs a true quantity the set lacks. Or a key's value differs from the world's truth under some shift factor. Or a key's value changes with the seed.
