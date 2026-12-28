# D-0511: T2.9c round 2, U25: any raise of the cap after a test score leaves the tested pairs at what the old cap pays for, H1 at cut 7 stays on the list as not supported, and the prompted models are tuned in rounds with one number of attempts

- Date: 2026-12-28T18:28:10Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0503

## Context

Round 2 of the review of T2.9c (events 4625 and 4627) and the lead's rulings on it. Both reviewers found that D-0503 covers a raise at the second decision or at T4.3's, and not one that Hari makes at cut 7 while prompts are tuned, which 9.6 itself asks him for. prof-stats found that the text said two things of H1 if the step without the raise is cut 7. prof-rl found that the loops in step make the first model by name lose all that the money does not pay for. No world of the study exists, no arm has a score and no model has been called.

## Options considered

The cap: (a) the cap as it stood before the first raise that comes after a test score (prof-stats); (b) the cap as it stood when the first test score was computed (prof-rl). H1 if the step is cut 7: (c) not tested, on the list as not supported; (d) tested on the six pairs of cut 6, with the sentence that the test was made only because the cap was raised. Short money in tuning: (e) one number of attempts for every prompted model, worked out before each round for the whole round; (f) as D-0503, the work that does not fit is left out in the order of names. A round that the API cap itself stops: (g) every loop ends, no guard counts and attempt 0 is frozen for every prompted model; (h) the models earlier in the round keep one attempt more.

## Decision

(a), (c), (e) and (g). What stays of D-0503: the second decision comes before the first official run of tier1-v1, later only after an early release by Hari; all pairs are printed beside the tested ones as secondary; run-operator makes the calculation and the author of the prompts does not get it; an attempt that waits holds up the others and a loop that has ended is passed over; at cut 7 without a raise P_LLM is that of cut 6 for sft-v1 and H5 is descriptive; an iteration of pac still to come stands at the cost of T4.3, now measured with the settings of that call; cuts 2 and 4 are closed. New beside it: a round that has begun is played to its end by every model; the number of attempts is worked out anew before each later round, can rise again to 8 at most, and Hari is asked again only if it falls; every guard, the practice episodes, the iterations of pac and the pairs of cut 6 stay in the sum; the guards are one round; the leans on C3.2, C3.3 and C5.2 are named. It completes D-0487.

## Why

(a) and (b) differ only if the cap is lowered between the first test score and the raise, and then (a) gives as many pairs or fewer. (c) is stricter than the error rate needs; the lead chose it before any result, and it can only take a claim away. (f) would hit llm-A first, which is also behind the practice arm and the other side of C3.2 and C5.2. With (e) the attempt that makes a day dearer is paid for by the next calculation and not by the model after it. (g) costs nothing that could still be used, because at the API cap no guard and no test run can be paid for either. It is his because it sets the number of pairs of H1, H3 and H5 and can take tries from a rival.

## How we would know it was wrong

a way is found in which a raise of the cap with a test score on file changes a tested pair; or two prompted models end with different numbers of attempts for want of money and the difference reaches a frozen prompt; or the provider of one model holds up the rounds of the others for weeks.
