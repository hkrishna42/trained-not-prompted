# D-0568: How the configuration names runs that count otherwise: set aside, under a waiver, early, reviewed

- Date: 2026-12-29T15:57:30Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7f
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

7.1, 10.4 and T3.7f's acceptance ask for records that no ledger field shows.

## Options considered

(a) keys of the configuration, each naming its decision; (b) a rule that guesses from the ledger

## Decision

(a): set_aside, early and reviewed. A run under a waiver is a stop unless set_aside names it. An early run whose scores had been seen doubles the states under every note. A repair whose review is not named is printed and does not stop the analysis.

## Why

A guess could turn a no into a yes without a trace; a key can be checked against its decision.

## How we would know it was wrong

prof-stats wants an unnamed review to stop the analysis
