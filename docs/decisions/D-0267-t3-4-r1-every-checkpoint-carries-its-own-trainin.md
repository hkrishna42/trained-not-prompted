# D-0267: T3.4 r1: every checkpoint carries its own training seed (train_seed), so an arm reports act.train_seed from the checkpoint it scores; set before attempt 0's hash exists

- Date: 2026-12-25T02:26:22Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer T3.4 r1 question 2: the runner (experiments/evaluate.py, D-0240) writes act.train_seed, which the arm file supplies, and a checkpoint did not store its seed, so nothing could catch an arm file that names the wrong seed. Protocol 5.1 records train_seed per episode, and 7.2's analysis pools over training seeds 100 to 109, so a wrong seed would mislabel a policy's episodes. Attempt 0's hash is recorded at T3.5, so this can be fixed now without touching a hashed file.

## Options considered

(a) the arm file names the seed and the runner trusts it; (b) train.checkpoint stores train_seed and the arm takes act.train_seed from its checkpoint; (c) (b) plus a runner-side check that act.train_seed equals act.checkpoint['train_seed']

## Decision

(b) now: train.checkpoint(net_state, vec, k, hp, seed) stores train_seed, in both implementations (train.train and sb3_ref.train_sb3), and the D-0240 runner test's arm reports ck['train_seed']. (c)'s runner check is proposed to T2.8's owner (experiments/evaluate.py is not in T3.4's scope). No number changes: the seed is metadata, and an equivalence run against the cited code confirms it.

## Why

The seed then travels with the object that is scored, so a wrong label needs a wrong checkpoint, not a typo in an arm file; storing it costs nothing and comes before any hash. (c) closes the remaining gap from the runner's side.

## How we would know it was wrong

A checkpoint lacks train_seed or carries a seed other than the one it was trained with (test_checkpoint_k_is_the_state_after_update_k checks both implementations); or an arm reports a train_seed that differs from its checkpoint's.
