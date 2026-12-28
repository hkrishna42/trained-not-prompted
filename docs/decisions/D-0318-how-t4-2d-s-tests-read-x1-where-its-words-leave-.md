# D-0318: How T4.2d's tests read X1 where its words leave two readings

- Date: 2026-12-28T00:41:03Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

X1 of docs/review_responses/T2.9a-words.md is the text the tests are written from. In eight places it can be read in two ways, and the code is to be written after the tests, so the reading must stand somewhere.

## Options considered

1. The label in h(arm, k|s): the word arm for every arm, or the arm's own name. 2. info is given: to the arm's process, or to the arm's act as well. 3. The arm's parent process, which the lead's brief adds: its command line, or also its environment and the processes above it. 4. Kept as a log: in a file of the run's folder, or anywhere the harness records, the run's own output included. 5. The replay of the reference arms and the input counts: prescribe where the code runs, or judge by the record that is written. 6. The day in a call's record: the simulator's day, or a count of the calls so far. 7. An action with a third key: refused, or the key ignored. 8. A language-model arm's configuration, which X1's list does not name: given, or not.

## Decision

1. The word arm. 2. The two flags must reach the arm's process; whether act takes them is open. 3. The direct parent's command line only. 4. Either place. 5. By effect: the run fails and leaves no record, or the record is the honest one; a reference arm that changed the store must make the run fail. 6. The simulator's day. 7. Refused. 8. Given.

## Why

1. store, sku, practice and llm-dev stand for themselves in the protocol's other uses of h, and X1 names nothing but the key and the evaluation seed as what the arm's seed depends on. 2. Every arm so far takes the observation alone. 3. Any program of the same user can list every process, and the runner's own command has to name the world, so only a sandbox could hide more. 4. X1 names no place, and D-0307 is about git. 5. X1 says what must come out, and the code is llm-engineer's. 6. X1 has the simulator's side add the day, and an arm may let a day pass without a call. 7. env_spec 14.1 and the simulator refuse it today. 8. The arm cannot play without its prompt, and its configuration is written into the run's record.

## How we would know it was wrong

prof-rl, the integrity-auditor or T2.9b's text in force reads one of the eight the other way; then that test changes, with a note.
