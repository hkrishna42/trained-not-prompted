# D-0540: T6.4 prints all five figures of behaviour(), and the batch gets a test before T3.3a reads the bite check

- Date: 2026-12-28T23:37:38Z
- Actor: lead
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's report on T3.3e of 28 December (docs/reviews/task-T3.3e__prof-or__r2.md) has three minor findings: no test notices if units an order no longer count in 'did not change the oracle's behaviour'; T6.4's acceptance names only the two order quantities; and the page of T3.3e lacks a row for an attempt above its hindsight bound.

## Options considered

(a) take all three; (b) leave them to the author's discretion, as minor findings are

## Decision

(a). T6.4 prints the five figures that behaviour() of analysis/pilot.py returns, the mean price on days with stock and the shares of days without among them. stats-analyst adds one test on the batch, shown to fail on the change that prof-or tried (MEANS[:2] in shifts), and the row in the page. The programs themselves do not change.

## Why

On the test worlds the paper prints the mean price, and there empty shelves move it most. A shift that keeps the volume and changes the batch is what a lead time or a fixed cost does.

## How we would know it was wrong

the added test needs a change of analysis/pilot.py to pass; then the task goes back to its reviewers
