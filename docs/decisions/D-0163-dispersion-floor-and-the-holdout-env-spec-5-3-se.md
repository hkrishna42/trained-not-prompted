# D-0163: Dispersion floor and the holdout: env_spec 5.3 selects and scores specifications with the fitted k_hat; the simulator and every report of the simulator's demand (T2.10's included) use the floored k it carries; T2.4 gives the floored item-stores' holdout score under k_min beside their count; the 5% trigger counts item-stores under the selected specification only (prof-stats m2, G1 r6; amends D-0157's reporting)

- Date: 2026-12-24T04:06:23Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats G1 r6 m2. env_spec 5.3 selects and scores with the fitted k_hat, while the simulator carries max(k_hat, k_min) (D-0157). Where the floor binds, the holdout score and any coverage or PIT report describe a model the simulator does not run. D-0157 also leaves open whether its 5% trigger counts item-stores under every candidate specification or the selected one. T2.4 is todo and depends on T1.9, and no M5 value has been read.

## Options considered

(a) select and score with k_hat, report the floored item-stores' holdout score under k_min beside their count, use the floored k in every report of the simulator's demand, and count the 5% under the selected specification; (b) apply the floor inside every candidate's fit; (c) leave it unstated

## Decision

(a), stated in env_spec 5.1's floor bullet.

## Why

Selection must judge the fitted models as fitted; the floor is a guard on the simulator, not part of the model. (b) would let a computational guard enter model choice. (a) still shows, by the floored item-stores' holdout score under k_min, how much the guard costs in fit, and makes every report of the simulator describe the simulator. Counting under the selected specification only matches what the simulator carries.

## How we would know it was wrong

A holdout, coverage or PIT report of the simulator's demand uses k_hat where the floor binds; or the 5% count is taken under a specification the simulator does not use.
