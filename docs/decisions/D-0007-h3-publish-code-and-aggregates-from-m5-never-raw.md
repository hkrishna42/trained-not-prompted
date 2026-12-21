# D-0007: H3: publish code and aggregates from M5, never raw data

- Date: 2026-12-21T22:14:26Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

PLAN.md section 9 H3, question Q-003. The demand model is calibrated on the M5 data, whose licence terms T1.4 reads. T2.1 (acquiring M5) waits on this answer and on T1.4.

## Options considered

(a) code and aggregate figures; raw data never; fitted parameters only if the T1.4 licence memo says the terms allow it; (b) release fitted parameters regardless; (c) release nothing derived from M5.

## Decision

(a). Hari accepted the default in chat on 2026-12-21 (his words: accept the defaults for H1 to H10). Raw M5 data is never published. Fitted parameters are published only if the T1.4 licence memo says the terms allow it.

## Why

It stays inside whatever the licence allows while still letting others rerun the simulator; the licence memo, not a guess, settles the fitted parameters.

## How we would know it was wrong

The T1.4 memo shows that aggregate figures or code derived from M5 may not be published, or that the data may not be used for this work at all.
