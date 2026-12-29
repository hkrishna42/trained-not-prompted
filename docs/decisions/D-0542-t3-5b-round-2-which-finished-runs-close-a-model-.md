# D-0542: T3.5b, round 2: which finished runs close a model's episode, what opens a missing earlier file, and where the call log is flushed

- Date: 2026-12-29T00:25:51Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0539 has the runner refuse a model's episode whose latest attempt ended ok, take later days from an earlier file if the latest is lost from a day on, and flush the call log and the files of the days to the drive in one place. Four things were open. (a) A run that was started and has no end on record is an attempt by 7.1. If one follows a run that ended ok, the finished run is no longer the latest, and with a note on the later one a model would be asked anew. (b) 10.4 says of an episode that is set aside that a further run does the same, however the one before it ended, so also after its replacement ended ok. (c) On the way back to the earlier file a run's file may be gone, and no note says so. (d) The client's module is loaded only for the arms that call a model, and only for them does the check of compiled files cover it, so a shared function there would be loaded unchecked in every other arm's run.

## Options considered

(a) look at the latest attempt alone, or at every earlier attempt that counts (pick). (b) refuse after a replacement that ended ok, or play from the set-aside run's file again (pick). (c) pass over it, or refuse until a note on that run says files=lost (pick). (d) the function in the client, loaded and checked for every arm; the same lines in both files; or in the runner, which flushes the log after each call and before the day is played (pick).

## Decision

A model's episode is refused if any earlier attempt that is not stale ended ok, unless the episode is set aside; then it is played from the set-aside run's file, whose replies are all handed down, so no call is new. An earlier file that is gone refuses the run, and a note of run-operator's on that earlier run with files=lost opens it. evaluate.to_drive() is the one place of the flush; llm_client.py is unchanged and keeps its own os.fsync.

## Why

(a) and (c) close two more ways to a second draw at the price of a refusal, which a note or a decision opens. (b) is 10.4's own sentence and asks nothing of a model. (d) adds no unchecked module to the runs of the other arms, and the log is on the drive before its day is played, as every other arm's answer.

## How we would know it was wrong

a run that the protocol allows is refused and neither a note nor a decision opens it, or a reply is lost between the client's write and the runner's flush in a way that an os.fsync inside the client would have prevented
