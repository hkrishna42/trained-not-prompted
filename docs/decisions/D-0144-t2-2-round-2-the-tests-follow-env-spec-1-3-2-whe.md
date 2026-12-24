# D-0144: T2.2 round 2: the tests follow env_spec 1.3.2 where it settles what D-0140 and D-0110 had pinned

- Date: 2026-12-24T02:21:55Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0140

## Context

env_spec 1.3.2 (commit 2936cd2, sha256 99f5e3f3) settles points that D-0140 and D-0110 pinned as readings: the model channel's keys (D-0136), the demand map (D-0137), rounding and the revenue ceiling (D-0138), the grid (D-0139), the final observation (D-0142), and adds the arm view's reward rule (D-0134), day_of_year (D-0135), the static check's names (D-0141) and event names (D-0143). docs/review_responses/T2.2-spec-round1.md lists the checks the tests must make.

## Options considered

Follow 1.3.2 everywhere it differs, or keep a pinned reading where the spec now differs. Only the first is open to a test-engineer: the tests pin the spec.

## Decision

Follow 1.3.2. simkit.MODEL_KEYS is 14.4's table exactly (W added; holding_rate becomes per-SKU holding_cost; log_base and demand_scale become log_mean_at_list), checked by set equality, seed and day invariance and copies. Grid prices use the integer-cent rule (simkit.grid_price_cents), the revenue ceiling uses the rounded price at hi, grids other than P06's are refused at load_world, StoreEnv and reset, o_T carries day T's arrivals on hand and out of the record, day_of_year is an observation field, ArmView(env, *, train=False) returns None as the reward and train=True is refused off train and small worlds, and the static check takes D-0141's sixteen names as whole words. D-0140's points (1), (3) and (4) stand: the shock rows and inverse CDF agree with D-0137, and the loader and phi pins are untouched by 1.3.2. Superseded in D-0110: (1) the final observation is now pinned, (4) the tie rule is now pinned, (5) the ceiling's half cent is gone. Pinned here, where 1.3.2 leaves it to test-engineer: render(obs, event_names=None) and parse_observation(text, observation_space, event_names=None), a name list of the wrong length raising ValueError.

## Why

The spec owns how the simulator works (D-0043); the tests exist to hold the simulator to it. Each change was checked on the scratch reference: the suite passes, and a break of each settled point turns at least one named test red.

## How we would know it was wrong

A further spec version moves any of these points; then the tests follow it again with a note.
