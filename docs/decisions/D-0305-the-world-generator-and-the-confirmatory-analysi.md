# D-0305: The world generator and the confirmatory analysis are written before the data and the scores exist, and their gaps are listed first

- Date: 2026-12-27T20:20:46Z
- Actor: lead
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4a (D-0301) showed what early code is worth. Writing the fitting code turned up 20 points that env_spec 5 leaves open, before anyone had read an M5 sales or price value, so they can still be settled without the data in view (D-0302, D-0304). Two more pieces of code are bound by the frozen text and do not exist yet. One is T2.6's world generator (env_spec 5.2, 8, 10, 12, 12.1 and 13; protocol 3.2 to 3.5, 8.1 and 8.2). The other is T3.7a's confirmatory analysis (protocol 7.7). Both tasks wait for others: T2.6 for T2.4, and T3.7a for the freeze of the simulator. A gap in the generator's rules that is found after T2.4's first read of M5 is a deviation (event 2809). A gap in the analysis touches a confirmatory hypothesis, so it needs Hari's approval, and Hari has asked for signatures to be collected.

## Options considered

(a) Wait until T2.6 and T3.7a are due. (b) Only list the gaps now, and write the code when it is due. (c) Two new tasks now, T2.6c and T3.7b. Each lists its gaps first, before any code, and then writes and tests the code on made-up inputs only. T2.6 and T3.7a later run that code, and T3.7a freezes the analysis.

## Decision

(c). The conditions of D-0301 hold for both tasks: inputs are named on the command line, no run, test or script opens or names data/raw, made-up inputs are marked and are refused as study inputs, their values are chosen before the run and not taken from M5, and each report carries a no-read statement. Both read the documents as the amendments will leave them (T1.11's draft and D-0304). T2.6c writes no world of the study, so Q-035 and Q-036 do not hold it up. T3.7b reads no arm's score, on dev worlds or elsewhere. Gaps that are settled in time join the text Hari is asked to approve; the limit of D-0302, the end of 28 December 2026 (UTC), does not move for them. If they are late, the generator's gaps are still settled before T2.4's first read of M5, and the analysis's gaps before the first official run.

## Why

The step that shows the gaps is writing the code, so (b) would miss many of them. Code written before anybody has seen a fit or a score cannot be shaped by one. And both pieces lie on the path to the first official result, so the time after T2.4 and after the simulator's freeze gets shorter.

## How we would know it was wrong

A run, test, script or tool call of either task opens or names data/raw, or T3.7b reads a score of an arm. Or the parameter file that T2.4a's code writes differs so much from what T2.6c assumed that the generator is written twice. Or a gap in either area turns up only after the first read of M5 (generator) or after the first official run (analysis).
