# D-0426: T2.9c: what the stops of a tuning loop look at, what is on file first, a pair of the prompts without a gap, and four sentences that are or will be out of date (protocol 4.1, 4.2, 7.5, 9.5, 10.1, 16.4)

- Date: 2026-12-28T13:01:10Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Beside the threshold, prof-rl named three things that protocol 4.2 and 9.5 leave open (event 3972), and the lead left them to T2.9c (event 3981). The stop on NS_h does not say on which pairs it looks, and an attempt above the hindsight bound has no stop of its own. Nothing says what has to be on file before an attempt is judged, nor what holds if hindsight cannot be repaired (4.5) or the bound is the normaliser (5.4). The prompts have two pairs or one, and nothing says what holds if one of them has no gap. Notes also left four places for the next change of the text: 4.1 and 16.4 say that the harness does not seal shift and variant worlds, which ends with the harness patch (event 3921); 7.5 says that S9 shows what happens if a cost doubles, which none of its four variants does (event 3547); 10.1 does not say that the five attempts of the pilot are runs of kind tune (event 3496, D21); and one row of the changelog leaves out the last rule of 10.4 (prof-stats, ninth review of T2.9b, N2). No world of the study exists and no arm has a score.

## Options considered

Stop on NS_h: (1a) every pair whose bound is above the profit of naive; (1b) only pairs that have an NS. An attempt above the bound: (2a) a stop of its own, on every pair; (2b) left to 4.5. A missing episode of hindsight: (3a) no attempt is judged until it is there, with a way out if a decision under 4.5 says that it cannot be repaired or the fallback of 5.4 is in force; (3b) the pair is named and the loop goes on. A pair of the prompts without a gap: (4a) its world is passed over in the order, for the evaluator and the guard, before attempt 0; (4b) the pair that is left decides; (4c) another seed on the same world. The seal: (5a) new sentences, placed only if the harness patch is in force, with the three controls kept; (5b) left as it is. S9: (6a) one of these costs stands at the top of its range; (6b) left, since the labels in the code print both values. The pilot: (7a) each of them a tune run; (7b) left to the brief of T3.3a

## Decision

1a, 2a, 3a, 4a, 5a, 6a and 7a, and the row of the changelog. The words for 1, 3 and 4 begin with those of prof-rl; the rest is mine. The blocks are items U2, U3, U4, U6, U7, U11 and U12 of docs/review_responses/T2.9c-supplement.md. They come into force with the next change of the text after the supplement of T2.9b, once the reviews have passed and a decision has lifted the freeze.

## Why

1a and 2a change no verdict and only look for faults on more pairs. Looking on fewer would spare whichever arm has found an exploit (prof-rl). 3b would let a loop go on past a stop that nobody could look for. With 4b one episode would decide eight verdicts on a prompt, and a badly tuned prompt favours our own arm in H1. 4c would choose a seed after seeing a D. In 4a a world that was passed over does not come back, too few worlds mean a change of the text before any prompt is played, and a later repair moves no world, so nothing is left to choose. 5a is true on either side of the signature, because the item is left out if the patch is not in force. 6a and 7a cost nothing and end two readings that somebody could choose between after seeing scores.

## How we would know it was wrong

analysis/keep.py or its tests ask for something else than these words, the two ways out apart; more than two of the six dev worlds have no gap on the pairs of the prompts; the harness patch changes before it is signed, so that 4.1 names something that it does not do; or one of the four values of S9 is not the top of its range
