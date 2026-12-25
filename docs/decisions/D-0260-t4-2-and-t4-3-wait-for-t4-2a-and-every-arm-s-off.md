# D-0260: T4.2 and T4.3 wait for T4.2a, and every arm's official runs get a rule for the finished episodes of a failed run

- Date: 2026-12-25T02:06:39Z
- Actor: lead
- Session: S-0445
- Task: T4.2a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor T4.2a r1. (1) The harness refuses claims from any run that did not end ok, so the finished episodes of a stopped official run cannot be cited; T4.2a settles this for model arms only, but the same holds for every arm whose run of several episodes crashes, and T3.7 uses the same runner. Protocol 9.4 says such a run's episodes are reported as not completed and 10.4 lets a lost machine's run be retried once; neither says what becomes of the episodes already finished. (2) The harness would close T4.2 on prof-rl's pass alone, and T4.3, which depends on T4.2 only, would open; T4.4 does not depend on T4.2a either, and tasks cannot be amended (Q-024).

## Options considered

(a) Hold T4.2 open by this decision, and bind the later briefs. (b) Close T4.2 and rely on T4.2a's acceptance text. (c) Ask Hari to add the dependency in the harness.

## Decision

(a). ./h task done T4.2 is not run, and no live model call is made under T4.3, before T4.2a has passed with test-engineer and integrity-auditor. T4.4's brief quotes T4.2a. T3.7's and T4.7's briefs name the rule for finished episodes of a failed run, and T3.7's fixes for every arm, before the first official run, how episodes are grouped into runs and what happens to the finished ones when a run fails. The wording for 9.4 and 10.4 goes on the amendment list as item 19.

## Why

A choice about finished episodes made after their scores are on file is a second look, so it must be fixed first. (b) would let real calls start on a runner whose review is open. (c) is Hari's time for something a recorded hold does as well.

## How we would know it was wrong

T4.2 is closed, or an API call that is not mock is logged, before T4.2a is done; or an official run of any arm starts before T3.7's or T4.7's brief states the rule.
