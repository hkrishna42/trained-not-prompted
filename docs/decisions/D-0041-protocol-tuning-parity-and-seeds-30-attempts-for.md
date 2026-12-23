# D-0041: Protocol tuning parity and seeds: 30 attempts for heuristic, pto, ppo and pac with the same store-day budget E per attempt; noise band = spread of three; PPO final checkpoint of fresh seeds (K=5, or 10 if pilot SD > 0.05); every arm frozen before any test run; exact reproduction

- Date: 2026-12-23T02:30:44Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Draft v0 gave 30 attempts per tier-1 arm, a three-evaluation noise band, 5 PPO seeds raised to 10 if the pilot SD exceeded 0.05, and 10 evaluation seeds, all as unjustified defaults; checkpoint choice, early stopping, retries and the reproduction tolerance were open or unstated.

## Options considered

Parity unit: attempts only; attempts plus a shared simulator budget; wall-clock. Checkpoint: final vs best-on-dev. Final seeds: reuse the tuning seed vs fresh seeds. Freeze order: per arm before its own test run vs every arm before any test run.

## Decision

30 attempts each (baseline attempt 0 not counted), keep only if better than the kept score by more than the spread of three evaluations of attempt 0; full budget used unless three same-cause crashes or an implausible score (red-team). E store-days per attempt, fixed at T3.5 from throughput only (one PPO run in at most 8 h; doubled once if a pilot curve is not flat); heuristic and pto may use up to E store-days of train-world simulation per attempt. PPO: train worlds only, tuning seed 0, final seeds 100.., final checkpoint, deterministic action unless tuning changed it; K by the pilot rule, applied once. Eval seeds 0-9. Every tier1-v1 and llm-v1 arm and the analysis code frozen before any official test or shift run (Hari may release tier1-v1 by decision; later freezes labelled). Infra failures retried once; T3.10 sample seeded from the ledger head hash; exact match, relative 1e-9 tolerated only if traced to floating-point order.

## Why

Attempts alone let PPO spend far more simulation than the baselines' inner fitting, or the reverse; a shared store-day budget makes 'tuned as hard as the learner' checkable. Best-on-dev checkpoints and reused tuning seeds both select on noise. Freezing every arm first stops one arm's test results reaching another arm's tuning; the ledger can show the order.

## How we would know it was wrong

T3.5 measures a throughput at which 30 sequential PPO attempts cannot fit the schedule even at the 8 h bound; or the heuristic's inner fitting needs far more than E; or the freeze-order rule stalls tier-1 for weeks because the LLM arms are blocked (then Hari's release clause applies).
