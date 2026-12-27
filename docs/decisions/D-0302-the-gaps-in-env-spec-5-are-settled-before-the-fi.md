# D-0302: The gaps in env_spec 5 are settled before the first read of M5 and signed together with the first amendment

- Date: 2026-12-27T20:02:50Z
- Actor: lead
- Session: S-0445
- Task: T2.4b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4a listed 19 points that env_spec 5 leaves open (docs/review_responses/T2.4a-gaps.md, commit 4ffb9d9), first written after gate G1 (event 2806). Most can move an estimate or its source, and so the simulator. env_spec 5.3 says that T2.4 chooses none of its rules. D-0301 asks for an amendment with a decision and a board review before T2.4's first read of M5. Protocol 12 reserves for Hari a change that touches the test or shift worlds, and at least points 6 (the envelope, so the shift levels) and 8 (the test stores' fit) seem to. Hari has asked for signatures to be collected into as few sittings as possible and for the work to go on meanwhile.

## Options considered

(a) T2.4 makes the choices and records each as a decision. (b) The first amendment goes to Hari now, and the gaps follow later as a second one, with a second signature and a second lifting of the freeze. (c) The gaps are settled now, in a text of their own that has the first amendment's format, and both enter together under one signature, which Hari gives by item.

## Decision

(c), as task T2.4b. First, prof-stats and prof-or rule on each point from the two documents alone, and integrity-auditor says which points protocol 12 reserves for Hari. Then calibration-analyst brings the code in line with the rulings, while protocol-author writes them as exact replacement text. The three reviewers read that text. No agent reads an M5 sales or price value before the text is in and frozen. T2.4 is listed as ready, but it does not start before T2.4a and T2.4b are done; the harness cannot add a dependency to an existing task (Q-024). If the text has not passed by the end of 28 December 2026 (UTC), the first amendment goes to Hari without it.

## Why

(a) is what 5.3 was written to exclude: whoever chooses while looking at the data can be led by it. (b) costs Hari a second sitting and the documents a second round of lifting, reading and freezing. (c) puts the points on the longest path first. What waits for the first amendment (T3.1's merge, T3.3b, T2.3e, T2.6b) can run beside T2.4 later, so holding the signature for the gaps costs little.

## How we would know it was wrong

A ruling or its text is dated after the first read of M5. Or the code frozen for T2.4 does something that the text does not say. Or the first amendment is still waiting for the gaps after 28 December 2026.
