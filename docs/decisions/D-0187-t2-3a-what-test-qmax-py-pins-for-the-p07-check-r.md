# D-0187: T2.3a: what test_qmax.py pins for the P07 check (refused by reset at the latest, ceil(cap_i / pack_i) as stated, every family, no episode after a refusal), and the kit's Q_max raised to 10^9 so the existing tests survive the check

- Date: 2026-12-24T06:58:38Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.3a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or G1 r11 minor and the lead's note (ledger seq 929): a failing-first test that ceil(cap_i / pack_i) <= Q_max is checked at load for every SKU of every world, sealed worlds included; sim-engineer then adds the refusal. cap_i (env_spec section 8 step 6) comes from the prehistory, which section 13 draws per (world key, seed) at reset, so the world dict alone does not fix it. The kit's worlds had Q_max = 64 with packs of 1 for SKUs selling 8 a day; against a scratch copy of storegym with a reset-time check, many existing cases in tests/sim turned red, and T2.7a's reply tests (merged to main during this task) assume the kit's Q_max is 64 and include a Q_max = 12 world that P07 forbids. Q_max enters only the action space and its validity check, not the dynamics (env.py spaces and _action).

## Options considered

Where: load_world only (it cannot see a seed-dependent cap_i; only n_min > Q_max is seed-free), or StoreEnv/reset before o_0. Bound: floor(cap_i / pack_i) <= Q_max (enough for Q_max never to bind first), ceil as prof-or and the lead state it, or P07's literal 'must exceed'. Scope: every family, or official families only (small exempt). The kit: raise its Q_max, change its packs or D_cap (which changes the dynamics every test exercises), or exempt small configurations.

## Decision

The refusal is ValueError from StoreEnv(world) or reset, before o_0, and the tests accept either; ceil(cap_i / pack_i), loading at equality (test_capacity_is_counted_in_cases_rounded_up pins ceil against floor); every family, the sealed ones checked in a child process under an official declaration; a refused reset leaves no episode, so step raises RuntimeError. Every refusal is paired with the same world and seed at Q_max = max_i ceil(cap_i / pack_i), which loads. simkit's make_world defaults to Q_max = Q_KIT = 10^9; test_api.py's two literal 65s and T2.7a's three Q_max-dependent tests read the world's Q_max, and T2.7a's Q_max = 12 world is replaced by one P07 allows (S03 empty with room for exactly 12 cases, checked).

## Why

A load-time check on the world dict cannot see the realised capacity, so reset is the earliest place the bound is known. Ceil is what the reviewer and the lead asked for and is never weaker than floor. Exempting small configurations has no basis in P07. Raising the kit's Q_max changes no dynamics, while changing packs or D_cap would change what every T2.2 test exercises. The pairs keep a refusal for another reason from passing.

## How we would know it was wrong

The board or the lead finds a reset-time refusal the wrong control for official runs. It is seed-dependent, so a sealed (world, seed) of a campaign could be refused for every arm alike, and the protocol says nothing about what happens then; T2.6 can check train and dev worlds on the campaign's seeds but cannot load test or shift worlds. A seed-free check at generation, capping cap_i at Q_max x pack_i (which can fall below IP_0 and break item 5), or a larger Q_max with the check as an alarm would each change test_qmax.py. Also wrong if the board exempts small configurations or reads the bound as floor.
