# D-0463: T3.5b: the runner's own process writes each answer to the file, and the episode's process waits until it is on the disk

- Date: 2026-12-28T15:19:31Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.4 has the runner keep every answer on disk, day by day. The answers of an arm arrive in the episode's process, a child of the runner's. That child has neither the run folder nor its path (protocol 4.7, D-0332). If the runner is killed, the child can live on for a while.

## Options considered

(a) The child sends each answer up, the runner's process writes the line, flushes it with os.fsync and lets the child go on (pick). (b) The child gets the open file and writes by itself. (c) The runner writes and the child does not wait.

## Decision

(a). A day is played only once its answer is on the disk. The lines go over the pipe that already carries the summary, and a language-model arm's messages, between the two processes. In a run of any other kind nothing is sent, and dev and smoke runs stay as they were.

## Why

With (b) a child that outlives its runner could add lines after the harness has recorded the hash of the file, and the retry would be refused for a changed file. It would also hold an open file of the run folder. With (c) a day could be played, and shown in the log, that is on no disk, so the first thing that 10.4 names, the loss of the machine, would lose an answer. The cost is one short message and one flush a day, for 180 days an episode.

## How we would know it was wrong

The flushes take a noticeable part of an official campaign's time, or a file of the days changes after its run has ended.
