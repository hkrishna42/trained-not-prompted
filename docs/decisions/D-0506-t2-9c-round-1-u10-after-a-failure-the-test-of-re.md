# D-0506: T2.9c round 1, U10: after a failure the test of repeated actions is larger, and ppo-ref is tested too

- Date: 2026-12-28T17:50:07Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1, prof-rl (event 4568). After one failure at T3.6 the first change on the list with which all ten checkpoints repeat one episode would be taken. If the fault shows in one episode of twenty, a change that does nothing passes about six times in ten. The checkpoints of ppo-ref are other ones, 10.4 and 10.8 ask identical replays of them, and nothing tests them.

## Options considered

(a) After a failure each of the ten plays all 30 pairs of the evaluator twice, once with the machine loaded, and only actions are compared; ppo-ref plays the small test before its first official run. (b) The same single episode again. (c) The large test from the start.

## Decision

(a). For ppo-ref a failure leads to a list and the larger test for it alone, and it is not played if nothing helps. The sentence of 10.4 that treats ppo like policy-as-code now speaks of a fault that shows after the freeze. It completes D-0428.

## Why

(b) takes a change that did nothing too often. (c) costs time where nothing points to a fault. The cost of (a) is 600 episodes for each change; from the smoke run R-20261228-171750-ac5d7c, 20 episodes in about 66 seconds, that is about half an hour on a quiet computer and longer with it loaded. No score is read. It leans against ppo only, so it is his by the measure of event 4184.

## How we would know it was wrong

a fault shows in the official runs although the larger test passed, or the test stops ppo for a difference that comes from the test itself.
