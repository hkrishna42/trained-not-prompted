# D-0459: T3.5b: an official run that plays an episode again after an attempt that did not end ok is refused if no note serves it

- Date: 2026-12-28T15:19:07Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 7.1, as the supplement to T2.9b leaves it, asks for run-operator's note before every attempt after the first, says that a run whose note does not count has no note, and says that an attempt without its note is never used, even where no earlier attempt completed. 10.4 calls a retry without a prior note a second look. The tests of T3.5b take either reaction of the runner: it refuses such a run, or it plays it from day 0 with note_seq null.

## Options considered

(a) Refuse the run before any process for an episode starts, and name the earlier run and why no note counts (pick). (b) Play it from day 0 with note_seq null and leave it to 7.1's stop 1. (c) Play it from day 0 and print a warning.

## Decision

(a). The run is refused if, for one of its episodes, the latest earlier attempt of the arm did not end ok or has no end on record, and no note of run-operator's counts for this run. The message names that run and its episodes, and either the last note that cites it with the reason why it does not count, or that none does. An earlier attempt that ended ok refuses nothing: whether a finished episode may be played again is asked by 7.1's stop 1, not by the runner. Under --anew nothing is refused and no note serves the run.

## Why

The run could never be used, whatever it played. With (b) and (c) it shows somebody a score of an episode that is still open, it spends the money of a model's calls, and it uses up the place of the retry, since the next note has to cite this new run. A mistake in a note's form, such as a wrong hash or a misspelt cause, would show only when the analysis runs. A refused run leaves no episodes.jsonl and so is no attempt, and the note can be put right before the next start.

## How we would know it was wrong

A run that the protocol allows is refused: an official run that is no retry, whose episode an earlier run holds that is neither stale nor of another campaign or version, and for which 7.1 has no form of note.
