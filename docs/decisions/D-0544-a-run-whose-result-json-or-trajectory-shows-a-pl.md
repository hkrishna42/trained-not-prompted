# D-0544: A run whose result.json or trajectory shows a played day is an attempt, also if all its files of days are gone

- Date: 2026-12-29T01:11:35Z
- Actor: lead
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

llm-engineer's report on round 2 of T3.5b (commit 21492ee7d8d34dcd8728d5503530dcf30af019d6) names one way to a second draw that D-0539 leaves open. D-0539 (1) says that an ended run with none of the three files on record (episodes.jsonl, the call log, a file of the days) is no attempt. If all three are removed before the end is recorded, a model is asked anew without a note, although the run's result.json has api_calls above 0. D-0539 (5) already reads api_calls and the episode's trajectory as signs of a played day, but only for a run that counts as an attempt. The same report says that a note on an earlier run with files=lost, which opens a refusal under D-0542, serves no run.

## Options considered

(a) leave it to the auditor's look at the folders; (b) the signs of D-0539 (5) also make a run an attempt; (c) every ended run is an attempt

## Decision

(b), as an addition to D-0539 (1): a run that ended is also an attempt if its own files show that a day was played, by api_calls above 0 or by the trajectory of one of its episodes. With none of the three files and neither sign it is no attempt, as before. A note that cites a run and says files=lost is a statement on that run and may stand without serving a retry; T3.7f's count of notes accepts it.

## Why

The signs and the code that reads them exist already, so it is one condition. (c) would ask for a note after every run that died before its first day, which 7.1 does not. (a) finds it only after the model has been paid and asked again.

## How we would know it was wrong

a run that ended before its first day is refused, or a crash that leaves neither file nor sign turns out to be possible after a day was played
