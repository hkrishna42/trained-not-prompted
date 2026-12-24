# D-0213: T3.4: the PPO arm lives in experiments/ppo/train.py, not agents/ppo/train.py, with sb3_ref.py and crosscheck.py beside it and tests in experiments/tests/test_ppo.py

- Date: 2026-12-24T20:12:57Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.4's acceptance names agents/ppo/train.py. rl-engineer's write scope is src/, configs/, experiments/, docs/ and ops/, so agents/ is outside it; the lead's brief asks for experiments/ppo/train.py and a decision. The arm must also pass env_spec 14.5's static check, so the file that builds the simulator has to be a different file from the arm's.

## Options considered

(a) experiments/ppo/train.py, the arm, plus runner-side experiments/ppo/crosscheck.py (evaluator, reduced world, anchors, rule) and the library glue experiments/ppo/sb3_ref.py; (b) ask Hari to widen the scope to agents/; (c) one file holding arm and runner

## Decision

(a). train.py is the single auditable file of the arm: feature map, hold, normaliser, C_run, rewards, decoder, network, GAE, PPO update, checkpoints, Policy. It names no simulator internal, and a test runs storegym.check_arm_source('ppo', ...) on it. crosscheck.py holds the simulator; sb3_ref.py holds SB3.

## Why

Nothing in the protocol depends on the folder name; the protocol (4.1, 4.3) and lab-autoresearch's 'one editable file' are met by train.py being that file. (c) would fail the static check (the runner names StoreEnv). (b) would cost Hari a decision for no change in what is built.

## How we would know it was wrong

Hari or the board says the editable file must be agents/ppo/train.py (then it is a git mv plus the path in this record and in T3.5's hash record), or a later tuning attempt needs to edit crosscheck.py or sb3_ref.py to change the arm (then the arm is not in one file).
