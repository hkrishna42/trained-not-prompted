# D-0569: Which failures stops 3 and 4 count, and that dev_records keeps its refusal of two records of one episode

- Date: 2026-12-29T15:57:38Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7f
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

10.4 counts only failures after which days that somebody may have seen are drawn anew. T3.6a found that a training with twenty checkpoints was called a second look at itself.

## Options considered

(a) read the kind of failure from the last note on the run; (b) count every failure; and for the training: one line in second_looks alone, or with a refusal of its own

## Decision

(a), and second_looks looks at each place once while dev_records refuses an official run that holds two records of the same place and checkpoint.

## Why

The one line alone would have lost a stop that held until then.

## How we would know it was wrong

a run that wrote one episode twice passes, or a training is refused
