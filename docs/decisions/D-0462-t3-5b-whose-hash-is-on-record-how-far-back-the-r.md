# D-0462: T3.5b: whose hash is on record, how far back the runner looks for an episode's file, and where the episodes of a run that is set aside come from

- Date: 2026-12-28T15:19:25Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.4 lets the runner play from a file only if its sha256 is the one in the ledger or in the note that cites the file's run. It says that the latest run before the cited one that has a file takes its place if the cited run ended before it had one or if its file is lost. And it has an episode of a run that is set aside played from file to its last day if its record and answers still have their hash. The lead's ruling (a) of event 4216: the latest run that has a file decides; if it finished the episode, it is played anew. Open were four cases: a run that has both a recorded end and hashes in a note, several notes on one run, files that are absent in the runs before the cited one, and a run set aside whose own files are changed while a later run has them.

## Options considered

Hash: (a) the ledger's if the harness recorded an end, else that of the latest note that cites the run (pick); (b) either of the two. Absent files of earlier runs: (c) files=lost of the note that serves the run covers them (pick); (d) each needs a note of its own that says so. Set aside: (e) the set-aside run's own file or, for an arm whose answers repeat, the ordinary rule over the runs after it and else day 0, while a model's episode is refused (pick); (f) the latest further run's copy first.

## Decision

(a), (c) and (e). The walk back starts at the latest attempt that holds the episode and stops at the first that ended ok or that has a file. A file that is there and has not the hash on record stops the run, whichever run it is of. One that is gone stops it unless the note that serves the run says files=lost. One that the last note on its own run calls lost is passed over. From files=lost:<day> on, the days are cut.

## Why

(a): once an end is recorded the ledger holds the hash of every file, and a note could only disagree with it. (c): the note says of the files that would show the episode's days that they are lost, and the integrity-auditor checks it; a note cannot be filed later for a run that was served long ago. (e): 10.4 rests the replay of a set-aside run on that run's own files with their hash, and a copy in a further run is a copy of them. A model does not repeat its answers, so without them the episode is missing (10.4), and asking anew would be a second draw.

## How we would know it was wrong

An episode is played from a file that 10.4 does not name, or a retry is refused although a run that 10.4 names has its file whole.
