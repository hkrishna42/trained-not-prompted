# D-0541: T3.3e closes although its last corrections reached main after the study's worlds were written

- Date: 2026-12-28T23:46:38Z
- Actor: lead
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.3e's acceptance wants the pilot's programs shown on simulated stores before a dev world is written. The version of round 1 was, from main (R-20261228-210138-aa1a45, 21:01 UTC on 28 December). The worlds were written at 22:09 UTC (R-20261228-220945-e7697a). Two corrections that protocol v1.11.0 asks for were committed on the author's branch at 21:31 UTC and shown from main at 23:26 UTC (R-20261228-232619-005133).

## Options considered

(a) close the task and say so; (b) change the acceptance afterwards; (c) leave the task open, which nothing could ever close, since the worlds exist

## Decision

(a). The clause is met for the first version and not to the letter for the two corrections. The closing evidence and the package of G3 say it in these words.

## Why

The clause keeps the programs from being shaped by what the dev worlds show. No arm had played any world of the study when the corrections were written, merged or run, and no program of this task had read one; both corrections follow from text that was in force before the worlds were written (event 4767) and were asked for by a reviewer who had seen no result (event 4807).

## How we would know it was wrong

a run in the ledger before R-20261228-232619-005133 turns out to have played a train or dev world with an arm, or to have read one for this task
