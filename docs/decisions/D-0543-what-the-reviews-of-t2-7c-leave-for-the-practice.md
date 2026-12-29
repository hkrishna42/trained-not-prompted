# D-0543: What the reviews of T2.7c leave for the practice arm goes into T4.5's acceptance

- Date: 2026-12-29T00:46:59Z
- Actor: lead
- Session: S-0445
- Task: T2.7c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Both reports on T2.7c (docs/reviews/task-T2.7c__prof-rl__r1.md and docs/reviews/task-T2.7c__test-engineer__r1.md, 29 December) have minor findings only. Several concern the first program that will use the summary, which is T4.5's: a count above its denominator stops the summary after the episode has been played and paid for; the text of that error holds the number of days; the summary takes the counts as given; an episode that is broken off and played on must count each day once. And no test plays the summary with 50 SKUs over 180 days.

## Options considered

(a) change text.py and its tests now, with new runs and a further round; (b) carry the points into T4.5, whose tests are written first; (c) leave them to the reports

## Decision

(b). T2.7c closes as it is. T4.5's acceptance gets the five points below, each with a test that is written before the arm's code.

## Why

The code of T2.7c has none of these faults by both reviewers' own trials, at the official size as well. The points are about how the counts reach the summary, and that program does not exist yet. A point that stands only in a report is lost by the time T4.5 starts.

## How we would know it was wrong

T4.5 needs a change of src/storegym/text.py for one of the points after T2.12 has frozen the simulator; then it was wrong to wait
