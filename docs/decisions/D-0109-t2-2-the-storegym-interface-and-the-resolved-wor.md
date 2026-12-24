# D-0109: T2.2: the storegym interface and the resolved-world schema the tests are written against

- Date: 2026-12-24T00:32:02Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec (sha256 2626e621, G1 candidate) names the Gymnasium calls (14.1), the record's contents (14.3), the privileged kinds (14.4), the arm view and static check (14.5), small configurations (14.6) and the seal (14.7), but not the import names, the env constructor, the world-config format, the record's key names, the loader's exceptions, or the text wrapper's functions. T2.3's acceptance names the package storegym. Tests written before the code must import something, and sim-engineer must be able to build to it.

## Options considered

(a) wait for sim-engineer to design the API and write tests after it (not test-first); (b) pin a minimal API and a JSON-native resolved-world dict in tests/sim/simkit.py; (c) pin T2.6's official world format, which does not exist yet.

## Decision

(b). Contract (full text in the tests/sim/simkit.py docstring): storegym.StoreEnv(world=dict), a gymnasium.Env; reset(seed, options={'world': w}) with options['world'] optional and refused (ValueError) if shapes differ; step(dict(price=int[N], order=int[N])); env.episode_record() (RuntimeError before truncation) with named (T,N) arrays demand, sales, lost, spoiled, arrivals, order_requested, order_placed, price_index, price, price_clipped, order_clipped, soldout, on_hand_end and every cost term, (T,) reward, (T+1,) cash, (N,) on_hand_initial, source, draw_r, (N,8) static_profit with NaN outside [lo,hi], and scalars seed, privileged, declared_worlds, world_family, world_id, base_world_id, shift, variants; env.privileged('model'|'hindsight') returning keys t, T and (hindsight only) shocks of shape (W+T,N); storegym.load_world(world) raising ValueError for malformed or oversized worlds and PermissionError for seal refusals; storegym.ArmView(env); storegym.check_arm_source(arm, source) -> list of violations; storegym.text.render(obs) -> str and storegym.text.parse_observation(text, observation_space) -> dict. The world dict is resolved: book values per SKU, a shift factor, variants, a display calendar, and true demand as log_base, the per-day log mean at list price with every non-price term (rows -W..T-1), plus elasticity, dispersion and zero share. T2.6's generator produces this dict from coefficients and the M5 calendar; small configurations (14.6) use it with family 'small'.

## Why

The simulator stays a function of a resolved world, so every mechanic can be set directly by a test, including one future day's demand parameters for the no-peek test. One schema serves the small configurations of 14.6 and the generator's output. Plain JSON lets the runner tests pass a world file. Built-in exceptions add no API surface.

## How we would know it was wrong

sim-engineer or T2.6 cannot express an official world in this schema without loss (for example, a demand term that is not a per-day additive log term at list price), or a reviewer finds a pinned name or shape that contradicts env_spec.
