# D-0435: T3.3e: four readings of the pilot's text that change a number or a stop, for prof-stats and prof-or

- Date: 2026-12-28T13:33:39Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Where protocol 4.2, 4.10, 8.9 and 10.1 can be read in two ways, the brief asks for the reading that helps us least, marked for prof-stats and prof-or. All twelve readings stand in section 11 of docs/review_responses/T3.3e-expected.md. These four change a printed number or a stop.

## Options considered

The ceiling's two sums: (1a) over all 30 pairs; (1b) over the pairs with D above 0, as 5.4 has it. The estimate as a ratio to the first block: (2a) the mean over the SKU-episodes of each one's ratio; (2b) the ratio of the mean estimates. The mean order quantity: (3a) units a SKU-day; (3b) units an order; (3c) both. Crashes for the same reason: (4a) by what the failed run's files show, with a person to read the messages; (4b) by the same message.

## Decision

(1a), (2a), (3c) and (4a).

## Why

(1a) has the words of 10.1, and it is the larger one where a pair has no gap, so it says more against our planner. (2a) gives a very slow item, whose estimate falls most (4.10), the same weight as any other, so it shows the larger fall. (3c): the protocol defines the word nowhere, the first figure moves with the volume and the second with the batch, so both are printed and nobody chooses after seeing them. (4a) can report a stop too many and never one too few.

## How we would know it was wrong

prof-stats or prof-or reads one of them otherwise; then the function behind it changes, with its row on the page, before a dev world exists
