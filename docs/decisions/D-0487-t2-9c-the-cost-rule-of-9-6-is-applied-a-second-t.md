# D-0487: T2.9c: the cost rule of 9.6 is applied a second time, once the language-model arms are frozen, and its sum is made before every prompt attempt (U25)

- Date: 2026-12-28T16:06:02Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

9.6 works out once, at T4.3, how many test pairs the API cap pays for, from the cost of a day with attempt 0's prompt. 9.5 then lets attempts 1 to 8 change the reasoning setting and the output limit, so a kept attempt can make every later day dearer, without a bound (integrity-auditor, third major finding of event 4413; reading R4 of T4.3b). The campaign would then stop in the middle (10.5), and the order of play would decide which episodes are missing. prof-rl ruled in event 4419, with words and four conditions; the lead accepts it whole. No prompt has been tuned, no model has been paid for and no score exists.

## Options considered

(a) Apply the rule a second time after the last arm of llm-v1 is frozen and before the brief lists that block, each arm at the cost of its frozen version, with the cuts that are still possible (1, 3, 6 and 7), and make the same sum as a warning before each attempt from 1 on, the guard and the first practice episode. (b) Forbid prompt attempts to change the reasoning setting and the output limit, or keep money aside for the full number of pairs. (c) Leave the text as it is and let 10.5's budget stop decide.

## Decision

(a), in prof-rl's words, as item U25. Mine beside them: the second decision also comes before the lists of the transfer set and of sft-v1, which play the same pairs or are what cut 1 drops; an arm that is reported as not run does not hold it up; which cost an arm has that has played nothing yet; and what follows at cut 7 if Hari does not raise the cap, since a cheaper model or fewer models are no longer open by then (7.5).

## Why

(b) forbids the prompted models the one setting that may help them most, so it leans towards ppo in H1. (c) can leave one model complete and another not, and the question of more money would come up with test scores possibly open. With (a) cost alone decides, every arm keeps the same pairs, and the worlds were picked by hash before, so no estimate moves to either side. What it can cost is power: fewer pairs make it harder to show ppo ahead of a model and also a model ahead of ppo, and at 6 pairs H3 and H5 are descriptive. It is Hari's, because it sets the number of pairs of H1, H3 and H5; prof-stats is to judge the point on power first.

## How we would know it was wrong

prof-stats finds that the choice of the number of pairs by the cost of the frozen prompts moves an estimate and not only its precision; or the sum before the attempts misses a loop that eats the test money; or the second use cuts pairs although the money would have been enough.
