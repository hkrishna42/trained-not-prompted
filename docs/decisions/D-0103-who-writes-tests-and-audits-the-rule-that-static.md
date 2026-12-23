# D-0103: Who writes, tests and audits the rule that static_profit is blank outside naive's official episodes

- Date: 2026-12-23T05:53:29Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor G1 r4 M4, and prof-rl G1 r4 minor. D-0100 puts static_profit, computed from true parameters, in every episode's in-memory record (spec 14.3). Protocol 5.1 (D-0102) writes it to episodes.jsonl only for naive's official episodes and as null everywhere else. That rule is right, but no document names the code that writes the null or a test or audit that checks it. If it failed, dev-run outputs would show tuning loops each SKU's static optimum. The answer can be given without editing the documents, so the passes on 0aebf89 stand.

## Options considered

Name the code, the test and the audit now, binding them through dispatch briefs (D-0081). Edit the protocol and spec to state them, which voids the passes.

## Decision

(1) Code: the episode runner experiments/evaluate.py (built in T2.8 by baseline-engineer, protocol 4.7 and 10.10) and the language-model arms' runner (T4.x) write static_profit only when the arm is naive and the run kind is official; otherwise they write null. (2) Test: T2.2 (test-engineer) includes, written first, a test that a dev, train or smoke run of any arm, and an official run of any arm other than naive, write static_profit as null; and that naive's official run writes it. It runs in make test and gates T2.8 and T4.x. (3) Audit: before T3.7 and again before G3, the integrity-auditor scans every episodes.jsonl in results/ and reports the count of non-null static_profit outside naive's official episodes. That count must be 0, and a non-zero count is a deviation that blocks the campaign. The same scan runs at T6.0's audits. These go into the T2.2, T2.8, T3.7 and T6.0 briefs.

## Why

It closes the gap at the three points that can fail (the writer, its test, the outputs), using controls the lab already runs, without reopening reviewed text.

## How we would know it was wrong

Any episodes.jsonl outside naive's official episodes holds a non-null static_profit, or a brief for T2.2, T2.8, T3.7 or T6.0 omits its part.
