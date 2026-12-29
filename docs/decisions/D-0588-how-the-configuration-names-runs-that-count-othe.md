# D-0588: How the configuration names runs that count otherwise, and that a repair without a named review gives no result

- Date: 2026-12-29T16:55:31Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7f
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0568

## Context

D-0568 let an unnamed review of a repair pass with a printed line. The lead answered on T3.7f's report that it stops.

## Options considered

(a) stop, with a message that says what to add; (b) print it and go on, as D-0568 had it

## Decision

(a). The rest of D-0568 stays: the keys set_aside, early and reviewed, each with its decision; a run under a waiver is a stop unless set_aside names it; an early run whose scores had been seen doubles the states under every note. 7.1's checks give no result and still print which repair lacks its review.

## Why

Without the review's place in the ledger nothing shows whether a new run started before it, and 7.1 refuses such a run.

## How we would know it was wrong

a repair without a board review has to be analysed
