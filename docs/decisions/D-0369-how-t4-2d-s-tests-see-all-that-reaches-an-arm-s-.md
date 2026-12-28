# D-0369: How T4.2d's tests see all that reaches an arm's process, and what they take "exactly" to mean

- Date: 2026-12-28T06:00:17Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Round 1 of T4.2d's review: the integrity-auditor put the world's true unit costs into each morning's info, then the day, and all 483 tests stayed green. env_spec 14.5 says what the arm's process is given and that it gets nothing else: the two spaces, its seed, its own files, each morning the observation and the two clip flags, and the arguments and variables of a fixed list. A test of "nothing else" has to see every byte on every way in, and must not take the runner's own constants for the truth.

## Options considered

(1) How to listen: (a) wrap the start of processes and the pipes inside the episode's process; (b) replace json.loads in the arm's process; (c) a sitecustomize.py in the test's throwaway tree, which Python loads by itself at the start of every process that has the tree on its path: it notes the arguments, the variables, the folder's files at the start and at the end and the open descriptors, and copies standard input byte for byte through a pipe. (2) What a morning's message is compared with: (a) the names and numbers of the runner's encode(); (b) the observation and info of env_spec 14.1, made by a second simulator that replays the recorded actions. (3) The first message: (a) its field names as the runner writes them; (b) its ten numbers, whatever their names. (4) Arguments and variables: (a) against the runner's arm_start(); (b) against a list written out a second time in the test.

## Decision

1c, 2b, 3b, 4b: the tests listen from inside the arm's process through a sitecustomize.py, compare each morning's message with a second simulator's observation and info, take the first message by its ten numbers and not by their names, and hold the arguments and variables against a list of their own.

## Why

(1) (a) changes the code under test and sees only what goes through the calls it wraps. (b) starts after the first message has been read and misses what is no JSON. (c) changes nothing of the runner, sits in the arm's own process before any code of the lab runs, and needs no knowledge of how the runner starts it. (2) and (4): a comparison with the runner's own function passes whatever that function does, which is how the auditor's changes stayed green. (3) 14.5 says what the first message holds and not how it is spelled, so the names are free, as long as they are the same in two worlds that differ in everything an arm is not told.

## How we would know it was wrong

something reaches an arm by a way that the tap does not hear, for example a file that is laid in its folder and taken away again while it plays; or a change that 14.5 allows, such as another encoding of the two spaces, turns one of these tests red.
