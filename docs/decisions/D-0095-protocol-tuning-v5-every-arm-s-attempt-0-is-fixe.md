# D-0095: Protocol tuning v5: every arm's attempt 0 is fixed by hash before its first scored dev run; PPO's T3.5 pilot runs once on that file and T3.6's attempt 0 is the same file; T3.4 reruns need a recorded bug fix; T3.7a's H2 record after T3.6

- Date: 2026-12-23T05:08:23Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0088

## Context

G1 r2, prof-rl B3: T3.5's pilot scores PPO on dev worlds before its attempt 0 with nothing fixing the configuration, so the rl-engineer could watch dev curves, edit, and rerun T3.5 at will, reopening the dev-tuning channel D-0088 closed, for the learner only. 4.2 also said PPO's curves were on train worlds, which 4.3 contradicts. prof-rl r2 minor: T3.4's failure branch allowed unlimited reseeds. prof-stats r2 n3, n4: no named check of the freeze order before tier1-v1; T3.7a's 7.8 record needs T3.6's frozen arms.

## Options considered

Count T3.5's pilot as PPO attempts (as the heuristic's pilot counts); fix attempt 0 by hash before the pilot and run it once; forbid any dev scoring in T3.5.

## Decision

Everything in D-0088 stands, plus the following. For every arm, the attempt-0 file is committed and its SHA-256 recorded in a decision before the arm's first dev-world run that writes a score (heuristic: the pilot; ppo: T3.5); every attempt-0 dev run, including the three fits behind sigma_fit, records that hash; the freeze-time audit checks it. T3.5 trains that file at seeds 0, 1, 2, runs once, and reruns only for a 10.4 infrastructure failure with its prior note. T3.6's attempt 0 is the same file by hash; its dev score is the pilot's seed-0 run, or a fresh seed-0 run of the same file if the flatness rule doubled E. No change between T3.5 and attempt 0; any change is attempt 1. 4.2 now says T3.5's pilot is attempt 0's first evaluation, not development. A T3.4 rerun needs a ledger note naming the commit and the bug fixed before it starts; no bare reseeds; the attempt count is reported. The T3.7 duty row adds the check that the analysis and every arm freeze precede the first tier1-v1 official run; 10.1 orders T3.7a's 7.8 record after T3.6.

## Why

Fixing attempt 0 before its first scored run makes the pilot an evaluation of a committed configuration, so no dev feedback can shape attempt 0. Counting the pilot as attempts instead would charge PPO three attempts for what the protocol needs as a variance estimate. One pass at 0.05 is a chance pass among many reseeds unless each rerun follows a fix.

## How we would know it was wrong

An arm's first scored dev run is found without a prior hash decision (a deviation; the arm's tuning record says so); or T3.5 is run twice without an infrastructure note (the second run is a second look, never used).
