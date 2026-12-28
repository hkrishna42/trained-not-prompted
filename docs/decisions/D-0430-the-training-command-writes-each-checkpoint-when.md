# D-0430: The training command writes each checkpoint when the training reaches it, by wrapping train.py's checkpoint() while it trains

- Date: 2026-12-28T13:14:31Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 7.1 asks that the checkpoints which a training that the machine ended and its repeat both reached are the same byte for byte. train() of experiments/ppo/train.py (attempt 0) hands its 20 checkpoints over at its end, and experiments/ppo/run.py wrote them then. A run that ends in its seventh hour would have left none, and the rule would have had nothing to compare.

## Options considered

(a) leave it, and compare the lines of diagnostics.jsonl, which are written after every rollout; (b) a callback in train.py that gives the checkpoint out; (c) run.py puts its own function in the place of train.py's checkpoint() for the time of the training, which calls the original, writes the file and hands the same object on

## Decision

(c): run.py wraps train.py's checkpoint() for the time of the training and writes each file at once; train.py stays as it is

## Why

(a) 7.1 names the checkpoints, and a line of losses is only a trace of the weights. (b) changes attempt 0's file: it would no longer be the file that passed T3.4's cross-check, and acceptance 7 of T3.5c would need its comparison. (c) leaves the file as it is. Its cost is that a reader of train.py does not see the wrapper, so the head of run.py names it. Shown: with the same seed and stores the 20 checkpoints, the diagnostics and the training episodes are the same bytes as before the change (R-20261228-120932-3c4b5e before, R-20261228-130834-d85256 after; both from the worktree, so not citable). We would know it was wrong if test_the_run_trains_what_attempt_0s_train_gives_and_counts_the_store_days_that_it_used turned red, which compares the files with what train() returns, or test_a_run_that_ends_in_its_training_leaves_the_checkpoints_that_it_reached.

## How we would know it was wrong

Not stated.
