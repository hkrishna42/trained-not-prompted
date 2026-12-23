# D-0028: T1.1 points to the existing SalesBench ref instead of recording a second key

- Date: 2026-12-23T01:35:03Z
- Actor: literature-scout
- Session: S-0001
- Task: T1.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Review T1.1 r1 asked for a ref record for SalesBench (Hamza-Mos/salesbench-prime); the coordinator asked for a new key because entries are immutable. T1.1 round 1 recorded no SalesBench ref, so no earlier entry needs superseding. Since then, literature-scout recorded mos2026salesbench during T1.2 (ledger seq 257, 2026-12-23T01:30:31Z): verified yes, with the repo, commit 48ca6f3, both files, the table values, and the status (anonymous, unlicensed, unpublished, not peer-reviewed). In round 2 I re-opened the same files and its text matches what I read.

## Options considered

(a) record a second key such as mos2026salesbench-t11 for the same work; (b) append a new event under the same key mos2026salesbench; (c) point T1.1 to mos2026salesbench and put the extra precision from round 2 in a ledger note.

## Decision

(c). The seed file and the round-2 response cite mos2026salesbench. A ./h note records the points that record lacks: the untrained base is evaluated only against the Default buyer; there is one training run; the repo holds a summary file, not raw logs.

## Why

Two keys for one work invite a duplicate entry in refs.bib. A second event under the same key would overwrite a record that is accurate. The existing record already says what the reviewer asked a ref to say.

## How we would know it was wrong

The integrity auditor or the lead requires a T1.1-specific ref event. Running one ./h ref add under a new key fixes it.
