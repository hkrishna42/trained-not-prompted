# D-0505: T2.9c round 1, U13 and 4.3: when a training of the pilot of ppo is run again, and where its threshold comes from if attempt 0 crashes

- Date: 2026-12-28T17:50:04Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1, prof-rl (second blocking point of event 4568) and prof-stats (event 4567, on U5.1). U13 runs every attempt again that a fault of the lab ended, while 4.3 allows a rerun of the pilot only for a failure by 10.4. And if attempt 0 of ppo crashes by an error in its own file, U5.1 lets a later version take its place, but the threshold of ppo needs three scores of attempt 0, and E and its doubling come from the same pilot. No training of the study has been made.

## Options considered

(a) A training that a failure by 10.4 or a fault of the lab ended is run again with the same file and seed; if attempt 0 crashes, the pilot is made once more with the first later version that can be trained and scored with all three seeds, and a crash of some of the seeds is a crash. (b) The same, but a version of which one or two seeds can be scored stands, with the term from the seeds that are left. (c) Take the term from the final seeds, or leave it out.

## Decision

(a), in the words of prof-rl. That a crash of some seeds is a crash of attempt 0 is a proposal of a reviewer, taken over; that it holds for a later version too, and that the new E holds for every arm from then on, is mine. U13 also asks now that the cause of a crash is recorded before the next attempt starts.

## Why

With (b) or (c) somebody would set the threshold of our own arm in H2 with scores on file. (a) is the strictest for ppo: a file that fails for one seed in three does not go on, and ppo is trained with ten new seeds before the test. It costs two trainings more than an ordinary attempt for each version that has to be tried in this way, each of at most about 8 hours by the rule for E, and one more if E is doubled. It is his because it leans on H2 and H4.

## How we would know it was wrong

attempt 0 crashes for a cause that only one seed meets by accident and the arm loses its simplest version for it; or the second pilot gives an E that makes the attempts of the classical arms that were played before unequal in a way that matters.
