# D-0546: T3.7f's counting code reads the signs of a played day as D-0545 has the runner read them

- Date: 2026-12-29T01:52:32Z
- Actor: lead
- Session: S-0445
- Task: T3.7f
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0545 (T3.5b) says which files show that a day was played when a call log is gone, and for which arms a missing earlier file refuses a run. T3.7f counts attempts and notes afterwards from the same files, and its acceptance names only the two signs of D-0544.

## Options considered

(a) amend T3.7f's acceptance; (b) leave it to T3.7f's author to find D-0545

## Decision

(a). T3.7f takes a finished record in episodes.jsonl as such a sign too, and accepts a retry from day 0 of an arm that calls no model where no file of the days is left.

## Why

If the runner and the counting code read the same folder differently, a run that the runner allowed is reported as a violation, or the other way round.

## How we would know it was wrong

D-0545 is changed and T3.7f is not
