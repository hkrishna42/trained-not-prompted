# D-0290: T3.10's reproduction reruns are recorded in the clean clone's ledger only, with a note here

- Date: 2026-12-25T14:22:03Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats (T1.11 r2, major): the amended 7.1 counts every official run in the ledger as an attempt, so reproduction reruns recorded here would each stop the analysis as an unnoted attempt. 10.8 does not say where they are recorded. The integrity-auditor's instructions rerun in a scratch clone, and tools/harness.py finds its ledger from the clone's own .git.

## Options considered

(a) recorded in this ledger, with a REPRODUCTION 10.8 note and an exception in 7.1; (b) recorded in the clone's ledger only, with the auditor's note here giving what is needed to check them.

## Decision

(b). 10.8 gains: 'Where it is recorded: the reruns are made in a clean clone and are in the clone's ledger, not in this one, so 7.1 does not count them and no result comes from them. A note by the integrity-auditor in this ledger, made when they end, gives the clone's commit and, for each rerun, its run ID, the ID of the run it repeats and the sha256 of its episodes.jsonl.' 10.4's last bullet begins 'Outside 10.8's sample and the replays above, a run that finished is never rerun'.

## Why

It is what already happens, it needs no exception in the analysis code, and a test world is not opened a second time in this ledger. prof-stats gave (b) as sufficient if it is said and noted.

## How we would know it was wrong

T3.10 cannot make an official rerun in a clone, or its reruns turn up in this ledger.
