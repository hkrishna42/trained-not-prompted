# D-0343: T2.10a: how the realism report and the count of its verdicts are worked out, where the rulings leave it open

- Date: 2026-12-28T04:26:47Z
- Actor: stats-analyst
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats ruled on what the report compares, on its limits and on the marks of its test (events 3132 and 3156; docs/review_responses/T2.10a-definitions.md). Working it out takes choices that no ruling names. None of them moves a definition, a limit, a target or a mark. The code stands in analysis/realism and its tests in analysis/tests, as agreed with the lead.

## Options considered

(1) The margin of a price factor: fit each of the 20,000 resamples in every row, or find the margin from the sign of each resample's score. (2) The end of a simulated count curve: the largest recorded count, or the count above which 1 in 10,000 of its selling days are left. (3) The size of a planted fault: a grid of round numbers, or the root of the true difference. (4) The limit that sizes a fault of the zero days: from the sales to be expected, or from the set's recorded sales, as the report will set it. (5) Weekdays that come late in the fitted simulator: worked out from the fitted effects, or from the true ones. (6) What a fault does to the rows of other comparisons: not counted, or counted without a mark. (7) A set whose fit does not converge: stop the count, or give the set no result in any row and name it.

## Decision

The second option each time; in (6) for a fault of twice the limit only. The numbers: a factor beyond 100 counts as infinite; a size is found to 1e-4 of the limit, with k divided by up to 100, elasticities multiplied or divided by up to 10, and k multiplied up to the ceiling of 1,000,000. The simulated sets are T2.4a's recovery sets with six stores, 1,553 days, elasticities whose place in the bands is known, promotions no deeper than 0.8 and a stronger weekday pattern (0.7 in FOODS_2); in the kind edges the elasticities spread by 0.02 only. All of it is in analysis/realism/rates.json.

## Why

(1) The score falls in the factor, so its sign at a value says on which side of it a resample's factor lies. A test holds the margins to those of fitted resamples, and no price row needs 20,000 fits any more. (2) A fault that puts sales far out would otherwise be cut off. (3), (4) The size is then exact for the verdict that the report itself gives. (5) A late weekday is a mistake in counting days and does not depend on a fit. (6) The size of the limit is judged only where it is exact. (7) T2.10 would stop on such a fit, so the set says nothing about its verdicts, and leaving it out without a word would hide how often that happens.

## How we would know it was wrong

The test that holds the margins to fitted resamples fails; a row has a size in few sets although its difference can be reached; or prof-stats finds a choice here that moves a verdict.
