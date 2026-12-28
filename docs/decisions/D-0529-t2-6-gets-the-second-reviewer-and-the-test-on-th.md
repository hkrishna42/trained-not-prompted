# D-0529: T2.6 gets the second reviewer and the test on the study's own index that the protocol asks for

- Date: 2026-12-28T21:46:11Z
- Actor: lead
- Session: S-0445
- Task: T2.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

sim-engineer held T2.6's acceptance and its row in protocol 10.10 against what will show each thing (event 4843) and found two gaps: the row names prof-rl as reviewer of the list of fixed inputs, and the task names prof-stats alone; and no test under tests/ reads the study's own worlds/index.json, so the split between test and shift worlds and train and dev is shown for the real worlds by the generator's own check only.

## Options considered

(1) leave both and say so in the review package; (2) prof-rl is added as a reviewer, and test-engineer writes the test on the index before the worlds exist

## Decision

(2). The test reads worlds/index.json, fails and does not skip when the file is missing, and holds the points of protocol 3.5 that an index can show. What an index cannot show, that keys and parameter draws differ, stays with the generator's record; the package says so to prof-stats.

## Why

The row of 10.10 governs where the acceptance says less (D-0081). A check by the program that wrote the worlds is not independent of it, and a committed test runs again at every change of the index.

## How we would know it was wrong

the test passes on an index in which a test or shift world shares store and first day with a train or dev world
