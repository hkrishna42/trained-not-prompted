# D-0339: T2.6c round 1: what the drawing script asks before it draws, and which runs count as holding a secret part

- Date: 2026-12-28T03:02:59Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor's first review (major): scripts/draw_secret.py drew in a smoke run, a trial, a run without an ID and from uncommitted code, took a decision that does not exist, and saw no earlier draw once blobs/ was gone. The draw happens once, and each wrong start costs Hari a decision and the paper a line.

## Options considered

(a) Leave it to T2.6's brief. (b) Refuse in the code what the code can see. For an earlier draw: the file in blobs/, the result.json of the run, or either.

## Decision

(b): it refuses any kind but dev, a run without its ID or its folder, a trial (HARNESS_MOCK 1), code that the generator's own uncommitted() finds changed, and a --decision without a file in docs/decisions. A run holds a secret part if blobs/world-secret.txt is there or its result.json has metrics.drawn. This adds to D-0324 and changes nothing in it.

## Why

Git ignores blobs/, so a clone or a tidied folder has the committed result.json alone. No other result.json of the lab has that key today. Whether the decision is Hari's, and the latest, needs a reader of the ledger, which is the lead (event 3176, point 5).

## How we would know it was wrong

The first draw is refused in T2.6 for a reason that env_spec 13 does not know, or a second one is made without Hari's decision.
