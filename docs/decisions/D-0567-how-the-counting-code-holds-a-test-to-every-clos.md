# D-0567: How the counting code holds a test to every closing note that counts

- Date: 2026-12-29T15:57:21Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7f
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

10.3 says that a yes holds only if it holds under every closing note once a score of the block had been read. The code had one state.

## Options considered

(a) one test for each note, merged on the result; (b) the last note alone with a warning; (c) refuse the analysis

## Decision

(a): each combination of the notes that count is a full state; the main result keeps the last note's figures and a yes only where every state has it. The configuration says by corrected whether a score had been read and by contradicted which entries the records refute. 8.5's category under several notes and the sentence's smallest group follow the page's readings U4, U6 and U7.

## Why

It uses the same tests on each state, so no second copy of a rule exists, and the outcomes can be printed side by side.

## How we would know it was wrong

prof-stats reads 10.3's category or sentence otherwise (page T3.7f-expected.md, readings U1 to U10)
