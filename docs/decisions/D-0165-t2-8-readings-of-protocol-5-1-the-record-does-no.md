# D-0165: T2.8 readings of protocol 5.1 the record does not carry (T2.3 plan D9): true cost, regime and shelf-life class come from the world in the runner; fields of other arm types are 0 or null by rule

- Date: 2026-12-24T04:17:53Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 5.1 needs stock value at true unit cost, pricing_regime, and received, spoiled and order-clip counts by shelf-life class (short, medium, non-perishable). env_spec 14.3's record carries none of the three (sim-engineer's T2.3 plan, doubt D9). Short and medium are not separable from the book shelf life without P35 and P36. 5.1 also lists fields for model-calling arms, for heuristic (estimation_fallbacks_by_class) and for ppo and ppo-ref (held_input_days, untrained_input_days, null for every other arm).

## Options considered

(1) add unit_cost_true, shelf_class and pricing_regime to storegym's record, test-first by test-engineer; (2) the runner, which holds the simulator and the world (env_spec 14.5), reads them: true cost from storegym.load_world(world).true.c, regime from the world, class from the book shelf life split at P35's upper end; (3) T2.6 writes skus.shelf_class into each world and the runner reads it. For fields of other arm types: 0 for counts that are trivially zero, or null throughout.

## Decision

(2): peak_stock_value and mean_stock_value use storegym.load_world(world).true.c (shift s_c applied); pricing_regime is the world's; class is non_perishable at book shelf life 0, short up to storegym.assign.DEFAULTS short upper end (7, P35), medium above. Fields for arm types that do not apply: api_calls, input_tokens, output_tokens, served_model_mismatches, fallback_days_* (five), fallback_sku_fields and notes_truncations are 0 and cost_usd 0.0 for arms that call no model (true counts); estimation_fallbacks_by_class is null outside heuristic (only H*'s window defines it; T3.1 adds it); held_input_days and untrained_input_days are null outside ppo and ppo-ref, as 5.1 says; train_seed is null; declared_worlds is null when the record says none. Units are written as integers.

## Why

No simulator change: storegym is reviewed (T2.3) and a record key needs a test-engineer test first. The runner already holds the world and the simulator, and is metric code (14.5). At P35 and P36's values every T2.6 world's perishable book shelf life lies in 3..7 (short) or 8..21 (medium) by P37's rule (storegym.assign.shelf_lives), so the split is exact there and needs no new world field; a test-kit world's 1- and 2-day lives fall in short. Zero model calls are a fact, not a gap; H*'s fallbacks are undefined for other arms.

## How we would know it was wrong

T2.6 generates worlds at P35 or P36 values other than storegym.assign.DEFAULTS, or a world whose P37 class input disagrees with the derived class for any SKU (T2.6 can check this from its own inputs); or an analysis treats a 0 model count of a classical arm as a measured LLM count.
