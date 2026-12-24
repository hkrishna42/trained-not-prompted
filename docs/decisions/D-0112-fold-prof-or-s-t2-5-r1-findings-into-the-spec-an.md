# D-0112: Fold prof-or's T2.5 r1 findings into the spec and protocol before the G1 freeze (task T1.10)

- Date: 2026-12-24T00:35:57Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's T2.5 r1 review (docs/reviews/task-T2.5__prof-or__r1.md) is revise. B1 and M1 to M5 are mostly not about the parameter file but about the G1-candidate spec and protocol: ranges that no registered study varies (protocol 13.1), the case-pack rule against the verified case covers, shelf life assigned independently of sales rate, a transfer study that only lengthens lead times, a margin check against the wrong Census quantity, and no spoilage realism criterion with FIFO never varied. G1 has not passed and nothing is frozen. No official runs exist.

## Options considered

(a) change the spec and protocol now, before the T1.9 freeze, with a G1 re-review of the change set. (b) freeze the current documents at G1 and amend after, with a decision and board review. (c) treat the findings as outside T2.5 and answer them only in writing.

## Decision

(a): protocol-author answers each finding with a spec or protocol change or with evidence, as T1.10 under gate G1, then calibration-analyst updates the T2.5 file and prof-or reviews again

## Why

These are design questions the pre-registration should settle before it is frozen. Changing before the freeze is cleaner than amending after it, and costs no reruns because no runs exist. G1 still waits on several items only Hari can close, so the work runs in parallel with them and need not delay G1. Option (c) cannot meet T2.5's acceptance, because the transfer study does not use several of the ranges (B1).

## How we would know it was wrong

The change set grows into a redesign that the G1 board must re-review in full, or G1 is otherwise ready to sign and waits only on T1.10.
