# D-0301: T2.4's fitting code is written and tested before the freeze, on simulated sales only, as a task of its own (T2.4a)

- Date: 2026-12-27T19:38:28Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4 is the longest step after Hari's G1 signature, and it waits for the T1.9 freeze. env_spec 5.3 already fixes every calibration rule, so the code that applies them can be written without seeing data. D-0151 says that no agent reads an M5 sales or price value before T1.9. The integrity-auditor, whose finding led to D-0151, was asked and answered in ledger event 2770. Hari asked for T2.4 to start, and for the work to go on while signatures are pending.

## Options considered

(a) Wait for the freeze, then write and run the code inside T2.4. (b) Write the code now and test it on simulated sales only, as T2.4a; T2.4 still waits for T1.9 and then runs the frozen code on M5. (c) Start T2.4 itself now and leave the M5 files closed; the harness refuses that, and rightly.

## Decision

(b), with the auditor's conditions of event 2770 in the task's acceptance text. T2.4a's reviewers are prof-stats, for the statistics, and integrity-auditor, who scans calibration-analyst's tool calls when the task is reviewed, while the transcripts certainly still exist. If T2.4a lists a gap in env_spec 5 before Hari signs G1, the G1 package discloses it. A gap is closed by an amendment with a decision and a board review before T2.4's first read of M5.

## Why

Code written before anybody has seen a fit cannot be shaped by one. Gaps in env_spec 5 come to light while an amendment can still precede the first read of the data. And the longest wait after the signature gets shorter.

## How we would know it was wrong

A run, test, script or tool call of T2.4a opens or names data/raw. Or a true value or a tolerance is dated after the first recovery run. Or the frozen code changes later without a recorded deviation. Or an edit to env_spec 5 rests on something read in M5.
