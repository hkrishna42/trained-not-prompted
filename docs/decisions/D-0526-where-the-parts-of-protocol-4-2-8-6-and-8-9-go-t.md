# D-0526: Where the parts of protocol 4.2, 8.6 and 8.9 go that no task's text holds yet: T3.6a, T3.7a, T3.7f and T6.4

- Date: 2026-12-28T21:32:25Z
- Actor: lead
- Session: S-0445
- Task: T3.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The reading of v1.11.0's 4.2, 8.6 and 8.9 against the pilot's programs (docs/review_responses/T3.3e-round2.md, points b, d, e, f, h and i) found parts of the text that no program does and no task's acceptance names. Point (4) of T3.6a's acceptance still leaves a term for a random fit to a ruling by prof-rl, which 4.2 has since settled (D-0484, D-0509).

## Options considered

(1) leave them to the general sentence that the protocol is followed; (2) change describe.py and pilot.py in T3.3e now; (3) a line in the acceptance of the task that builds each part

## Decision

(3). T3.6a: point (4) follows 4.2 as it stands, and points on an attempt 0 that crashed and on an attempt that is run again late are added. T3.7a: the budgets table's counts and costs, and event 4562's two missing intervals. T3.7f: the words of 13.5's rule on assumed elasticities. T6.4: 8.9's two order quantities on test worlds.

## Why

A part that only a review answer names is lost at the next change of context. T3.3e's programs serve the first pilot, whose attempts are few and read by hand, and prof-stats asks for no more there; the budgets table is needed when the analysis code is frozen, which is T3.7a.

## How we would know it was wrong

the pilot of T3.3a has a crashed attempt 0, a broken-off run or a late rerun before T3.6a is done: then the program is changed first, as the page of T3.3e says
