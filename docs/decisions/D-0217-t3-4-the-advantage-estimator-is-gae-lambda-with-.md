# D-0217: T3.4: the advantage estimator is GAE(lambda) with lambda-returns as value targets and a bootstrap of gamma V(o_T) at truncation; attempt 0's PPO hyperparameters are SB3 2.9.2's PPO defaults with rollouts and minibatches sized per store

- Date: 2026-12-24T20:13:09Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Episodes are always truncated at T, never terminated (env_spec 9), and the observation carries no day index (4.7 forbids an end-game), so the value cannot know the horizon. T3.4 must test returns and advantages on a toy problem with known values and match a library PPO.

## Options considered

Estimator: Monte Carlo returns; GAE(lambda) treating truncation as termination; GAE(lambda) with the time-limit bootstrap (SB3, issue 633). Hyperparameters: SB3 defaults; values from inventory-RL papers not yet verified by literature-scout.

## Decision

GAE(lambda), SB3's RolloutBuffer recursion exactly, with gamma V(o_T) added to the last reward of a truncated episode, as SB3's collect_rollouts does. Attempt 0 (train.HP): gamma 0.99, lambda 0.95, clip 0.2, 10 epochs, Adam lr 3e-4 (eps 1e-5), ent_coef 0, vf_coef 0.5, max_grad_norm 0.5, per-minibatch advantage normalisation, no value clipping, no target KL, separate actor and critic tanh MLPs of 64 and 64 with orthogonal initialisation (gains sqrt 2, 0.01, 1); 8 stores in parallel, 256 days per rollout (2,048 store-days), 32 minibatches per epoch; deterministic action (the mode) at evaluation; feed-forward over the current observation.

## Why

The bootstrap makes the infinite-horizon discounted value the fixed point, which is right when the policy cannot see the horizon; treating truncation as termination would teach a value that depends on a day the policy may not read. Tests pin it: hand-computed GAE values, an episode boundary, equality with SB3's own buffer on random data, a constant-reward toy whose value converges to 1/(1 - gamma) = 10, the bootstrap added at truncation, and a toy whose best action PPO finds. SB3's defaults make the matched settings of 4.3's cross-check the library's own, and tuning (T3.6) may move them under 4.2.

## How we would know it was wrong

Any of those tests fails; the cross-check shows the single-file PPO outside Welch-TOST agreement with SB3; or T3.6 keeps an attempt that changes gamma or lambda by a large step (then attempt 0's values were poor, which is a tuning fact, not a bug).
