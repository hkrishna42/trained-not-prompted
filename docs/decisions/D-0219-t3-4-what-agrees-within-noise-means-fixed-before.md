# D-0219: T3.4: what 'agrees within noise' means, fixed before any cross-check run: 4.3's Welch-TOST rule on 10 + 10 seeds, a budget set by a single-file-only pilot and 4.3's flatness doubling, SB3 on the shared adapter, one evaluator in process

- Date: 2026-12-24T20:13:17Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

4.3 fixes the rule (Welch two-sided 90% interval for the difference in mean final NS inside (-0.05, 0.05), 10 training seeds per implementation, 20 evaluation episodes, per-seed curves) and that a rerun needs a recorded bug fix and new seeds. It leaves to T3.4 the seeds, the training budget in store-days, how SB3 meets 4.3's hold, normaliser and C_run, and how evaluation is run. 4.7 asks for a fresh process per episode in every kind of run.

## Options considered

Budget: fixed now; read from a pilot of both implementations; read from a pilot of the single-file PPO alone with a pre-stated rule. SB3: VecNormalize; the shared adapter. Evaluation: in process with an order-invariance test; a new process per episode.

## Decision

Training seeds: single-file 300 to 309, SB3 310 to 319 (disjoint, so Welch's samples are independent); a rerun after a recorded bug fix uses 320 to 339. Evaluation: seeds 5000 to 5019 on t34-reduced-1, deterministic policy, at 20 evenly spaced checkpoints; the metric is the last checkpoint's mean NS. Budget: a registered pilot trains only the single-file PPO, seeds 900, 901, 902, for 400 rollouts (819,200 store-days), with the same evaluator and checkpoints. If any pilot seed's curve is rising by 4.3's flatness rule (Delta_flat >= delta/2 = 0.025), the budget is doubled once to 1,638,400 store-days, with no further check; otherwise it is 819,200. No SB3 run is scored before the check. SB3 2.9.2 PPO with its stock MlpPolicy runs on train.SkuVec through a VecEnv (sb3_ref.py), so the feature map, hold, normaliser, C_run, rewards and decoder are one code path; VecNormalize is not used (its per-element statistics are not 4.3's pooled ones). SB3's weights are exported into train.ActorCritic and every checkpoint of both is scored by crosscheck.evaluate. Evaluation runs in the training process: the policy is feed-forward with frozen weights and normaliser, a test shows each seed's episode is identical whatever order the seeds run in, and the world is a constructed small configuration.

## Why

Disjoint seeds match Welch's assumption. The pilot reads only the single-file PPO's curves, through 4.3's own rule for E, so the budget cannot be chosen by which value makes the two agree. Sharing everything but the learner makes a failure point at the learner, which is what the check is for; a VecNormalize on one side would make the two differ by design. A process per episode for 8,000 checkpoint episodes would cost hours for a guarantee the frozen, stateless policy and the order test already give.

## How we would know it was wrong

The pilot curves are falling or erratic enough that 400 or 800 rollouts says nothing about convergence (then say so beside the check); the board holds 4.7's process rule to cover checkpoint evaluation on small configurations (then the evaluator is wrapped in T2.8's per-episode runner and the check is rerun with new seeds); or any check run is made with seeds or a budget other than these.
