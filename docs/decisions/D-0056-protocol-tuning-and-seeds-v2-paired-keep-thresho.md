# D-0056: Protocol tuning and seeds v2: paired keep thresholds per arm, K fixed at 10, two-sided flatness at delta/2, a fresh arm per episode with an order-invariance test, no end-game

- Date: 2026-12-23T03:01:07Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0041

## Context

T1.5 r1. prof-rl B1: the flatness rule used a signed difference, so a collapsing seed counted as flat. prof-rl B2: nothing stopped an arm carrying state between test episodes of the same world. prof-rl majors: flatness threshold on the wrong noise scale; K rule read the attempt-0 SD. prof-stats M8: the noise band was not on the scale of the paired comparison it gates; m6: K from 3 seeds is noisy. prof-rl minors: NS_h near the bound, development runs before attempt 0, within-episode memory, stochastic fitting seeds. env_spec r1 P8 (arm view, spec 14.5).

## Options considered

Keep rule: three-evaluation band (v1) vs paired 2*SE per arm. K: the pilot rule, a two-stage rule on the final config's dev SD, or fixed 10. Flatness: signed vs absolute; threshold b vs delta/2. State: trust each arm vs a fresh process per episode with a test.

## Decision

Keep iff the mean paired improvement over the 30 evaluator episodes exceeds c: 2*sd(d_e)/sqrt(30) for heuristic, pto and pac; for PPO add 2*sigma_train^2 from the three pilot seeds; a stochastic classical fit adds 2*sigma_fit^2 from three fits; prompts c = 0 (D-0057). K = 10, seeds 100-109, fixed. Flat iff |mean(last 5) - mean(previous 5)| < delta/2, else 'rising' or 'falling'; E doubles once only if a pilot seed is rising; 'converged' only if all 10 final seeds are flat. Every episode starts from the frozen files in a new process with no carried state; an order-invariance test of the runner (test-engineer, test-first) gates T3.6, T3.7 and T4.7. No arm uses a day count to change behaviour near the end; T3.9 compares the last 14 days with mid-episode. NS_h > 0.95 on a dev pair triggers an audit. Pre-attempt dev and smoke runs are reported by kind. Classical train-world fitting goes through env_spec 14.5's arm view. PPO is feed-forward unless a kept attempt makes it recurrent.

## Why

Each keep threshold is the standard error of the comparison it gates, so no arm is held to a stricter rule by construction. K = 10 costs about five extra training runs and removes a decision taken on a two-degree-of-freedom SD of the wrong configuration. An absolute threshold tied to delta measures the curve's own drift. A fresh process per episode is the only way to make 'no carried state' checkable, and the order-invariance test checks it.

## How we would know it was wrong

The paired threshold keeps changes for heuristic or pto that then fail on other dev seeds (S7 shows a large dev-test gap); or ten PPO training runs do not fit the schedule; or the order-invariance test cannot be made deterministic for an arm because of its own legitimate randomness.
