# D-0164: T2.8 runner design: one new process per episode holds the simulator and the arm behind an arm view; arms are experiments/arms/<arm>.py with make(); result.json carries counts only

- Date: 2026-12-24T04:17:37Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.7 needs a new operating-system process per episode with nothing carried between episodes; env_spec 14.5 has the runner hold the simulator and give each arm an arm view, and the privileged handle only to oracle, oracle-list and hindsight; protocol 4.1 has the runner set the loader's view before the arm starts; protocol 4.2 forbids any score in a dev-world run before an arm's attempt 0; protocol 5.1 asks official runs for a trajectory per episode. tests/runner (T2.2) pins the CLI python -m experiments.evaluate --arm ARM --world W.json --seeds S... and episodes.jsonl. Protocol 4.3 and 5.1 (v1.6.1, D-0159) add held_input_days and untrained_input_days for ppo and ppo-ref.

## Options considered

(a) per episode, one child process that imports storegym (seal fixed at import), builds StoreEnv, gives the arm storegym.ArmView in the same process, plays, prints the summary; parent orchestrates and writes. (b) per episode, the simulator in one process and the arm in a second, talking over a pipe. (c) one process for all episodes, re-importing the arm per episode.

## Decision

(a). experiments/evaluate.py: the parent spawns python -m experiments.evaluate --episode per (world, seed), in world-then-seed order; the child's cwd and TMPDIR are a temporary directory deleted at episode end, HARNESS_RUN_DIR is removed from its environment and PYTHONDONTWRITEBYTECODE=1. The arm file is checked with storegym.check_arm_source before it is imported; arms expose make(observation_space, action_space, seed) -> act(obs). Only oracle and oracle-list (kind model) and hindsight (kind hindsight) get a privileged= handle. ppo and ppo-ref expose features(obs) and input_sets() -> (C, C_run) as {input index: value}; the runner counts held_input_days and untrained_input_days over the T observations the arm acted on, inputs taken before act(). result.json holds only episodes and store_days, never a score; scores come from episodes.jsonl through analysis code. Official runs write trajectories/<world_id>__seed<s>.npz with the requested price and order and the record's price_index, price, order_placed, sales, lost, spoiled and on_hand_end. --campaign is a CLI argument (the harness sets no campaign variable). train_seed is null until a trained arm needs it.

## Why

(a) is what env_spec 14.5 describes (the arm view only makes sense in the simulator's process) and what tests/runner tests; the seal is fixed at storegym's import before arm code loads, which T2.2's seal tests already show a process cannot undo. (b) adds an IPC protocol for every observation with no gain the spec asks for; Python isolation is not airtight in either, and the static check and red team cover the rest (14.5). (c) breaks protocol 4.7. Counts-only result.json makes every runner output safe under 4.2's pre-attempt-0 rule.

## How we would know it was wrong

An episode's record changes with the order of episodes (tests/runner fails); an arm reaches the simulator object, episode_record or privileged through the view (T2.9 red team); a ppo arm's network inputs cannot be expressed as features(obs) before its normaliser, so T3.4 needs another interface; or the integrity-auditor reads episodes.jsonl's per-episode profit in a pre-attempt-0 dev plumbing run as a score under 4.2.
