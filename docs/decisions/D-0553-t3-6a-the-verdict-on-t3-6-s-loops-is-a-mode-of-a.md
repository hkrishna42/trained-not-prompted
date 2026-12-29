# D-0553: T3.6a: the verdict on T3.6's loops is a mode of analysis/pilot.py, and versions stays as it is

- Date: 2026-12-29T14:10:05Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.3e's versions gives 4.2's verdict on the heuristic's first five attempts. T3.6 needs it for heuristic's attempts 6 to 30, for pto and for ppo, whose runs write no figure by item, whose trainings hold 20 checkpoints a pair, and whose threshold comes from T3.5's pilot. The brief asks for whichever is smaller and leaves T3.3e's tested behaviour as it is.

## Options considered

(1) let versions read any arm and 30 attempts; (2) a program of its own beside pilot.py, which imports its input checks; (3) a further mode, loop --arm, in pilot.py, with the pass over the attempts taken out of versions into one function that both call

## Decision

(3). versions still ends with attempt 5 and writes the same bytes; the comparison with the file at daaabd9b is analysis/tests/compare_t36a.py. The rule itself stays in analysis/keep.py, unchanged.

## Why

The input checks, the bound by pair and by item, the pass over the attempts with its stops, the tables and the open and closed files are all in pilot.py. A second program would import most of its private functions or repeat them. (1) would change what the first pilot's page promises: that attempt 6 is not in its table.

## How we would know it was wrong

compare_t36a.py finds a byte that differs, or a verdict of loop on heuristic's attempts 1 to 5 differs from versions'
