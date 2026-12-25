# D-0259: Class H* is strengthened in the first protocol amendment after the G1 signature, prepared now

- Date: 2026-12-25T02:04:20Z
- Actor: lead
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T3.1 r1: revise. The code follows protocol 4.10, but the class as written counts marked-down sales as demand at list, keeps ordering perishables that cannot pay, and never stocks an item that did not sell in the prehistory. Each fault makes the main baseline weaker and so leans towards our own hypothesis H2; each fix uses observed fields only. The protocol at be73a69 waits for Hari's G1 signature with the board's passes on it.

## Options considered

(a) Amend 4.10 before the signature: the changed document needs new passes from the whole board, and everything behind G1 waits longer. (b) Amend 4.10 right after the signature and before heuristic's first dev run, with design, code, tests and draft text prepared now on the author's branch. (c) Leave the class and state the faults as limits.

## Decision

(b). The amendment carries prof-or's B1 to B3, and M1 to M3 as the author answers them, with board review by prof-or at least. T3.1 does not pass, and the pilot does not start, before it is in the protocol and the new attempt 0 has its hash. Hari is told of the faults in the message that asks for the G1 signature, so that the signature is given knowing them.

## Why

(c) would let a handicapped comparator decide H2, which prof-or refuses and so do I. (a) and (b) change the same text before any arm has a dev score; (b) does it without voiding the G1 passes, and prof-or's ruling asks for it in that order. No result can shape the change, because no train, dev or test world exists yet.

## How we would know it was wrong

heuristic plays a train, dev or test world before the amendment is in the protocol; or the G1 signature request does not name these faults; or the amended class is chosen by which variant earns most on the assumed configuration rather than by the reasons in the review.
