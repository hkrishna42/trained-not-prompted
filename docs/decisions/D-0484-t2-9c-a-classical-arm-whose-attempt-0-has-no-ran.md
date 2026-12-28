# D-0484: T2.9c: a classical arm whose attempt 0 has no random fit gets no extra term in its threshold for a later attempt that has one (U24)

- Date: 2026-12-28T15:51:36Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Protocol 4.2 adds a term for the randomness of a classical arm's fit and measures it on three fits of attempt 0's file. pto's attempt 0 fits nothing at random. The text does not say what holds if a later attempt does (T3.6a, event 4369). prof-rl ruled in event 4393; the lead accepts it. No arm has been tuned and no score exists.

## Options considered

(a) No such term, with the condition that the fitted numbers that were scored are the ones that are frozen. (b) Three fits of the attempt itself before its verdict, with the term added. (c) No random fit at all in a classical arm.

## Decision

(a), in prof-rl's words, as item U24 (4.2, the table of section 6, 10.10): what is frozen is the fit that was scored, by the hash of its fitted numbers, and it is not fitted again. If the frozen version has a random fit, it is fitted twice more after the freeze with seeds 1 and 2, and the dev scores of the three fits are printed. They decide nothing.

## Why

ppo has its term because the frozen configuration is trained again with seeds 100 to 109, so the score of one seed is a noisy sign of what is tested. A classical arm is tested as the very fit that was scored, and the chance left in its dev score is that of the 30 paired differences, which the threshold has. The seed cannot be searched, since 4.2 fixes it at 0; a constant seed written into the file is a fitting seed too. (b) asks more of pto than its frozen policy needs to show, and (c) takes a design choice from it that 4.3 gives ppo; both lean towards ppo in C2.2. (a) leans the other way beside them, which is the safe side for our claim, and gives the same verdicts as the letter of the text. A rule on tuning that touches H2, so Hari's.

## How we would know it was wrong

prof-stats finds that the variance argument does not hold, or the freeze of arm:pto cannot cover fitted numbers that lie outside the arm's one file (T3.6 has to show that it does).
