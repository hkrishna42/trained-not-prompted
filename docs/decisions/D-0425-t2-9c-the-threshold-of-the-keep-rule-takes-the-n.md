# D-0425: T2.9c: the threshold of the keep rule takes the number of pairs that are left (protocol 4.2, 9.8)

- Date: 2026-12-28T13:00:53Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.2 writes the threshold of the keep rule with the root of 30, the number of pairs of the evaluator. A pair on which oracle earns no more than naive has no NS and leaves every analysis of NS (5.4), so fewer than 30 differences can be left. The text does not say which number belongs under the root then. prof-rl read the tests of the shared rule and found the number of pairs left to be right (event 3972). The lead ruled so for the code (event 3981) and left the text to T2.9c. 4.7 has the same sentence already, for the probe before G2. The text in question is v1.10.0, which waits for the signature of Hari. No world of the study exists and no arm has a score.

## Options considered

(a) the number of pairs left, in both rows of the table that have one; (b) 30 always; (c) no verdict while a pair has no gap

## Decision

(a), in the words of prof-rl. 9.8 points to the table and no longer repeats the formula. The blocks are item U1 of docs/review_responses/T2.9c-supplement.md. They come into force with the next change of the text after the supplement of T2.9b, once the reviews have passed and a decision has lifted the freeze.

## Why

4.2 calls the threshold the standard error of the differences, and for 28 of them that has the root of 28. The choice leans towards ppo by a hair: with 28 pairs the threshold of heuristic, pto and pac rises by 3.5 percent and that of ppo by less, because its training term does not depend on the number of pairs (prof-rl). That is accepted, because the lost pairs are the same for every arm and are known before any attempt. (b) would keep a little more than the rule means to, and the text and the code would differ. (c) would hold up every loop for something that is no fault. By a stricter measure of the integrity-auditor (event 2937) the item may be for Hari to approve. So it has a record of its own and can wait without the others.

## How we would know it was wrong

analysis/keep.py or its tests take another number than the text; or a reviewer shows that the lost pairs can depend on a compared arm
