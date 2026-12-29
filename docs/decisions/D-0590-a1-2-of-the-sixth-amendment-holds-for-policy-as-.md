# D-0590: A1.2 of the sixth amendment holds for policy-as-code too: D-0545 (b) is changed for pac-A and pac-B

- Date: 2026-12-29T17:01:43Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0545 (b) lets a run pass over an earlier run whose file of the days is gone without a note, for every arm that calls no model. The integrity-auditor (event 5254) and prof-rl (event 5264) point out that protocol 10.4 itself says that a replay of policy-as-code need not come back the same, because 9.4's limit of 5 seconds reads the clock. That is what D-0545 names as its wrong-if. The lead has ruled that policy-as-code is in. No official run exists.

## Options considered

(a) leave D-0545 (b) as it is and say why; (b) the note is asked for pac-A and pac-B as for a model, all other arms without a model as before; (c) the note is asked for every arm

## Decision

(b). For pac-A and pac-B an earlier run whose file of the days is gone is passed over only if a note of run-operator's that cites that run says files=lost, filed before the retry starts. For the other arms that call no model D-0545 (b) stands. The runner has to follow before the first official run of pac-A or pac-B: Past.read() in experiments/evaluate.py asks for the note only for MODEL_ARMS, and Past.__init__ and Past.kept() make the same distinction where they decide whether a run that ended ok or is set aside may be played again. The lead puts it on a task, with tests first.

## Why

A day that was played and is drawn anew without a word is a second draw for any arm whose answers may differ. (a) would keep a gap that the protocol itself describes. (c) costs notes for arms that repeat and closes nothing.

## How we would know it was wrong

pac-A or pac-B turns out to repeat every answer under load, so that the notes were work for nothing; or another arm without a model turns out not to repeat
