# D-0503: T2.9c round 1, U25: the second decision on cost comes before the first official run of tier1-v1, a late raise of the cap changes no tested pair, and the prompted models are tuned in step

- Date: 2026-12-28T17:49:58Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1 (events 4567 and 4568). prof-stats: with a raised cap the number of pairs of H1, H3 and H5 could be chosen with the scores of ppo on those pairs known, which breaks the error rate of 7.2 and contradicts 10.3. prof-rl: "leans to neither side" is not true of cut 7 while prompts are tuned, and no text fixes the order of the loops. prof-stats: an author who sees the warning has a reason not to try thinking time. The lead has accepted all of it. No prompt has been tuned and no score exists.

## Options considered

(a) The second decision before the first official run of tier1-v1, later only after an early release by Hari; if any score or profit of an official test run had been computed when he raises the cap, H1, H3 and H5 are tested on the pairs of the step without the raise, with all pairs beside it as secondary; the loops of the prompted models in step; the calculation made by run-operator and kept from the author of the prompts; the leans of cut 7 named. (b) No raise of the cap at all after the last freeze. (c) As D-0487 has it, with a sentence that says which scores had been read.

## Decision

(a), in the words of the two reviewers. Mine beside them: the same rule for the decision of T4.3 if that comes after a release; at cut 7 without a raise P_LLM is that of cut 6 for sft-v1, and after a late raise at cut 7 none of the three hypotheses is tested; a loop that has ended is passed over and an attempt that waits holds up the others; the guards in the same order; an iteration of pac still to come at the cost of T4.3; cuts 2 and 4 are closed because the decision of T4.3 closed the list. It completes D-0487 and takes the place of its words on when the decision is made.

## Why

10.1 has every arm of llm-v1 frozen before the first official test run, so the earlier date costs nothing in the ordinary order. After a release the rule on the tested pairs keeps the choice of the pairs apart from any result. (b) would forbid Hari to buy precision that nobody can misuse once the test does not read it. (c) only reports the problem. The order in step takes away the choice which model runs out of money first. It is his because it sets the number of pairs of H1, H3 and H5 and can take tries from a rival.

## How we would know it was wrong

a case is found in which the pairs of a test can still depend on a test score, or the step order holds up one model for weeks because the provider of another is down, or the calculation reaches the author of the prompts by another way.
