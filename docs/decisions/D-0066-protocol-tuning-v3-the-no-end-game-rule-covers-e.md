# D-0066: Protocol tuning v3: the no-end-game rule covers every published window end (train, dev, test) and every arm; the T2.9 end-game probe runs on dev and gates tuning; threshold noise stated

- Date: 2026-12-23T03:21:45Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0056

## Context

T1.5 r2, prof-rl major: with the date observable (env_spec D-0053) and every window published in 3.3, the tuning loops optimise against dev windows and could keep an end-of-window run-down nobody designed; 4.7 and the T3.9 check named only train-window ends and only trained arms. prof-rl question 2 (does T2.9 include dev windows, and what then). prof-stats n3, n4 and prof-rl minors on the noise in PPO's sigma_train estimate and the clustered evaluator episodes.

## Options considered

End-game: train ends only (v1.1) vs every published end and every arm. Probe: report only vs gate tuning on it. Threshold noise: pool more seeds vs state it.

## Decision

Everything in D-0056 stands, plus the following. No arm or designer may key behaviour to any published window end (train, dev, test). T3.9 compares, for every arm including pac and the language-model arms, the last 14 days of each window with mid-episode, and every window-end date with the same dates mid-episode elsewhere. T4.8 applies the comparison to language-model test episodes. T2.9 runs the scripted stock-up and run-down probe on the dev evaluator's 30 episodes. If its paired gain exceeds the classical keep threshold 2*sd/sqrt(30) on its own differences, it is a simulator finding fixed before G2 under D-0053's wrong-if, and no tuning loop starts until the probe is below it. 4.8 states that sigma_train from 3 seeds has 2 df (95% factor 0.03 to 3.7), re-estimates it from the 10 final seeds for reporting, and says the classical threshold treats 6 worlds x 5 seeds as independent, with S7 as the check.

## Why

The dev windows are where a keep rule rewards an end-game without anyone designing it, and every arm sees the date. Gating tuning on the probe stops such a gain from being found by the loops at all. The noisy thresholds affect how conservative tuning is, not the bias of the test, so stating them suffices.

## How we would know it was wrong

T3.9 finds date-keyed behaviour in a frozen arm (then that arm's dev and test scores are reported with the finding, and the simulator remedy of D-0053 applies before any rerun); or the probe threshold is so small that ordinary end-of-window noise trips it.
