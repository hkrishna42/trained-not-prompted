# D-0496: T3.3e: how the lead's rulings on a pair without a gap, on 8.9's empty shelves and on the count of intervals are carried out

- Date: 2026-12-28T17:16:06Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The lead's rulings 2, 3, 4 and 5 after round 1 of T3.3e's review (event 4512) leave open what the rows show. Page: docs/review_responses/T3.3e-expected.md, sections 6, 9 and 14, readings P13 and P16.

## Options considered

Where no verdict may be given because a pair has D at or below 0: (1a) refuse the whole run; (1b) print m, c and the mean of the e without a verdict; (1c) print 'not judged' with the event, keep the three numbers in the closed file, and leave attempt 0 as the version kept. The sentence 'did not change the oracle's behaviour' of 8.9: (2a) by the mean price over the SKU-days that open with stock; (2b) by the figure of 8.6, over all SKU-days, with another sentence where the price moved only through the days without stock. The null value of the pricing share: (3a) none; (3b) zero, as in products.py. Attempt 0 in several runs: (4a) refuse it; (4b) read it, since each run has shown the hash of the one file.

## Decision

(1c), (2b), (3b) and (4b).

## Why

(1c) leaves nobody a verdict to read off, loses no number, and the other figures of the pilot do not wait for U1. (2b) keeps to the text, and a reader still sees that no price moved which a customer could see. (3b): the share is a difference of two arms, and prof-stats ruled zero for it (E29, event 3453). (4b) is one line, and pilot-v1 may have attempt 0 in several official runs.

## How we would know it was wrong

U1 is declined or changed, then (1c) goes with it; or a reviewer reads 8.9's 'changes neither' by the days with stock
