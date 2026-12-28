# D-0512: T2.9c round 2, U10: ppo-ref plays its test of repeated actions before its first episode in shift-v1; the larger test after a failure stands

- Date: 2026-12-28T18:28:13Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0506

## Context

Round 2 of the review of T2.9c (event 4627). D-0506 has ppo-ref tested before its first official run. The checkpoints come out of training runs, and the text does not say whether those of ppo-ref are official: 8.8 has them declare train worlds, and 7.1 names train-v1 for the final policy and not for ppo-ref. If they are official, the test cannot come before the first of them.

## Options considered

(a) Before its first episode in shift-v1. (b) Before arm:ppo-ref is frozen. (c) As D-0506 has it, before its first official run.

## Decision

(a). All else of D-0506 stands: after a failure each of the ten checkpoints of ppo plays all 30 pairs of the evaluator twice, once with the machine loaded, and only actions are compared; ppo-ref plays one 180-day episode of an unshifted dev world twice for each checkpoint, a failure leads to a list and the larger test for it alone, and it is not played if nothing helps; the sentence of 10.4 that treats ppo like policy-as-code speaks of a fault that shows after the freeze. It completes D-0428.

## Why

8.8 says that ppo-ref is evaluated in shift-v1, so (a) names something that is in the text whatever kind its training runs get. The text names no freeze of arm:ppo-ref. It leans against ppo only, and ppo-ref is in no comparison of H1 to H5; it is Hari's with the rest of U10.

## How we would know it was wrong

ppo-ref plays an episode that enters a figure of the paper outside shift-v1 before this test.
