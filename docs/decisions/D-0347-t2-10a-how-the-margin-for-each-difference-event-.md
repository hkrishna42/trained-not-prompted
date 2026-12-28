# D-0347: T2.10a: how the margin for each difference (event 3366) is worked out and printed

- Date: 2026-12-28T05:30:12Z
- Actor: stats-analyst
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats gave every x of the daily sales and every weekday a margin of its own for the verdict within the limit, and wants the farthest reach printed in each such row (event 3366; the definitions' seventh version, commit eb917d1). The ruling leaves a few small things open. None of them moves a limit, a group, a target or a mark.

## Options considered

(1) Which counts x have a margin: every one that either side's curve has, as the interval's margin took them until now, or those up to the largest recorded count, which section 2.1 names. The same question for the interval's margin. (2) The distances of all counts held at once, or some counts at a time. (3) The farthest reach: its size, or the end of that difference's own interval with its sign. (4) The in-sample side prints it too, or not. (5) The figure shows the intervals that cover all seven weekdays, or each weekday's own. (6) The count's sentence on the weekday rows stands once in a file, or with each row.

## Decision

(1) Up to the largest recorded count, for both margins. (2) 32 counts at a time. (3) With its sign. (4) Not. (5) Those that cover all seven, and the caption says that the verdict within the limit goes by narrower ones. (6) With each row.

## Why

(1) The interval has to cover the same differences that have margins of their own, and 2.1 names them. Beyond the largest recorded count the recorded share is 1, so the gap can only shrink. D-0343 (2) stays: a simulated curve still ends where 1 in 10,000 of its selling days are left, because a true difference is worked out from two simulated curves. On the thirty development sets no estimate, no interval's margin and no a difference is there changed in any of 7,230 rows, to the last bit (R-20261228-052206-5a4484). (2) A k divided by 100 gives a curve of 12,000 counts, whose distances over 20,000 resamples take 2 GB. (3) The sign says which way the difference goes, as the interval's ends do. (4) That side can be called unlike and never within the limit, and a reach would suggest that it can. (5) Event 3366 keeps that interval as the printed one. (6) The tables are read row by row, and the ruling wants the sentence with these rows, also in git.

## How we would know it was wrong

A row is unlike by the present comparisons and not by those of 7e73024 on the same sides, or the other way round; the largest distance between two curves lies beyond the largest recorded count in some set; or a reader takes the interval in the figure for the test of within the limit.
