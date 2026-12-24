# D-0151: No M5 sales or price value is read before the T1.9 freeze: T2.1 is counts-only, and every pre-freeze edit carries a no-read statement

- Date: 2026-12-24T03:24:02Z
- Actor: lead
- Session: S-0001
- Task: T2.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor G1 r5 M5: real M5 data is on disk (T2.1, downloaded 03:19Z) while the pre-registration is still open, the documents do not say what T2.1 may compute, and one agent (calibration-analyst) owns T2.1, T2.4 and the margin band. No sales value has been read. T2.1's shape script scripts/check_m5_shape.py states that it reads identifiers, headers, calendar dates and price keys only, never a sales or price value, and computes no statistic of either.

## Options considered

(a) freeze first and keep the data off disk until then. (b) a written, auditable control: counts-only T2.1, no M5 value read by any agent until T1.9, a no-read statement on every protocol or spec edit before the freeze, and the margin-band decision from assumed parameters only. (c) no control beyond T2.4's dependency on T1.9.

## Decision

(b): until T1.9, no agent reads, parses or summarises an M5 sales or price value. T2.1's checks are counts, identifiers, headers, dates and keys only (scripts/check_m5_shape.py), reviewed by integrity-auditor. Every protocol or spec commit before the freeze states in its response file that no M5 value was read. The margin-band decision (prof-advisor G1 r5 M2) uses only assumed parameters and the T2.5 file.

## Why

The data is already registered or being registered, so (a) would mean deleting and re-downloading it. (b) is auditable: the script is in the repository, every run's command is in the ledger, and the auditor can check that no run before T1.9 opens a sales value. T2.4, the first task that may read sales, cannot start before T1.9 because the harness enforces the dependency.

## How we would know it was wrong

Any registered run, script or agent report before the T1.9 freeze parses an M5 sales or price value, or computes a statistic of one, or a protocol or spec edit before the freeze lacks its no-read statement.
