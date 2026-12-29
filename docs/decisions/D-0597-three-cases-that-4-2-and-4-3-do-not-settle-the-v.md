# D-0597: Three cases that 4.2 and 4.3 do not settle: the verdict program takes the stricter way

- Date: 2026-12-29T17:18:06Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Attempt 0 can be run again late (D-0452). 4.2 says it is judged against the version kept by then, in the order of the runs. That is silent for an attempt 0 of several runs, for ppo after its pilot was made again with a later version (D-0505), and for a broken-off run between crashes.

## Options considered

for each: choose a reading and judge; or stop and say so

## Decision

Readings Q4 to Q6 of docs/review_responses/T3.6a-expected.md. Q4: if a later attempt started between two runs of attempt 0, the program stops. Q5: ppo's attempt 0 run again after a later attempt stops it too, since 4.3 does not say whose three scores and which E hold. Q6: a broken-off run whose cause is open ends the row of crashes, and the loop waits for it.

## Why

The lead's ruling for round 1: where the text does not settle a case, the program stops and says so. For Q6 nothing is said that is not known, and the loop waits anyway.

## How we would know it was wrong

prof-rl reads 4.2 or 4.3 as settling one of them, or one occurs in T3.6 and an amendment is needed.
