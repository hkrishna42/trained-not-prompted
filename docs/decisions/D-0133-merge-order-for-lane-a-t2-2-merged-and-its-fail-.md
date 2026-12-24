# D-0133: Merge order for lane A: T2.2 merged and its fail-first run rerun from main before any storegym code reaches main

- Date: 2026-12-24T01:53:43Z
- Actor: lead
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.2 r1 question 4. Because of the worktree commit bug (Q-026, D-0126), the T2.2 fail-first run records the main checkout's commit. A correctly attributed fail-first record can only be made from main while main has the tests but no storegym. sim-engineer builds T2.3 in its own worktree, so its code reaches main only when the lead merges it.

## Options considered

(a) the lead merges T2.2 after its review passes, run-operator reruns the fail-first suite from main and the record is checked, and only then may any T2.3 branch be merged. (b) accept the mis-attributed records and name the branch commit in the evidence.

## Decision

(a): merge T2.2, rerun fail-first from main, verify the record names the merge commit and shows the tests failing for missing storegym, then allow T2.3 merges

## Why

The lead controls every merge into main, so the order is guaranteed by the lead's procedure. The rerun is a few minutes. (b) leaves the cited record wrong.

## How we would know it was wrong

Any storegym file is on main before a fail-first run recorded from main exists.
