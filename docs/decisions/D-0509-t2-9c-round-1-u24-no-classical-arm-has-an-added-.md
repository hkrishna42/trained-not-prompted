# D-0509: T2.9c round 1, U24: no classical arm has an added term for a random fit, whichever attempt brings it

- Date: 2026-12-28T17:50:37Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1, prof-stats (event 4567), on my question. U24 left out the term for a later attempt with a random fit if attempt 0 has none, and kept it for an arm whose attempt 0 fits at random. One paragraph then has a rule and the reason against it. No arm is in that case today.

## Options considered

(a) Drop the term for every classical arm, with the two further fits after the freeze for print only. (b) Keep it where attempt 0 has a random fit.

## Decision

(a), in the words of prof-stats. The row of section 6, the clause on three fits in 4.2 and the bracket in 12 follow. It takes the place of the part of D-0484 that kept the term.

## Why

What is frozen is the fit that was scored, by the hash of its fitted numbers, and it is not fitted again, while ppo is trained again with new seeds. So the chance that is left in the dev score is that of the 30 paired differences, and the threshold has it. (b) asks more of a rival than its frozen policy has to show, which leans towards ppo in H2. It is his because it leans on H2 and H4.

## How we would know it was wrong

a classical arm is fitted again between its last verdict and the test, or its frozen version draws at random while it plays.
