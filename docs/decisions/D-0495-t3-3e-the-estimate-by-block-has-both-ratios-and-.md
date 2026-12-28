# D-0495: T3.3e: the estimate by block has both ratios, and the other three readings of D-0435 stand; its reason for (2a) and its words on (4a) were wrong

- Date: 2026-12-28T17:16:02Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0435

## Context

Round 1 of the review (events 4510 and 4511), and the lead's rulings 1 and 5 on it. D-0435 took the mean over the SKU-episodes of each one's own ratio to its first block (2a), because it 'shows the larger fall'. prof-stats and prof-or found independently that it does not: a noisy number stands below the line, so that mean reads high where nothing drifts, about 1 + 0.023/r for an item in stock that sells r a day (prof-or's arithmetic), and most for the slowest items. It would have hidden a part of the weakness of our own baseline that 4.10 wants read again. D-0435 also said of the rule on crashes that it reports 'never one too few', which is wrong: one cause can show as a signal once and as a Python error the next time.

## Options considered

The estimate as a ratio to the first block: (2a) the mean of the SKU-episodes' own ratios; (2b) the ratio of the mean estimates; (2c) both, side by side, each with its interval. The other three as in D-0435: the ceiling over all 30 pairs (1a) or over those with D above 0 (1b); the mean order quantity a SKU-day (3a), an order (3b) or both (3c); crashes for the same reason by what the files show, with a person to read (4a), or by the same message (4b).

## Decision

(1a), (2c), (3c) and (4a). Beside the table of the estimate stands that a ratio to a noisy first block can read above 1 without any drift, and most for slow items. A person reads the messages after any three crashes in a row, and the row of the loop says so also where the three show differently.

## Why

Neither ratio is free of the choice: the first reads high by construction, the second gives the slowest items little weight, and the two can point in opposite directions (by hand 1.25 against 0.80, and for medium life on the simulated stores of the tests one is above 1 and the other below). With both printed nobody chooses after seeing them. (1a), (3c) and (4a) keep the reasons of D-0435, less the words 'never one too few'.

## How we would know it was wrong

a reviewer finds that one of the two ratios is not what 4.10 means, or the pilot's two ratios are read in the paper without the sentence beside them
