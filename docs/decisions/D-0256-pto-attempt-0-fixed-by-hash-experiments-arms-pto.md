# D-0256: pto attempt 0, fixed by hash: experiments/arms/pto.py at 38048eb5

- Date: 2026-12-25T01:27:24Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.2: every arm's attempt-0 file is committed and its SHA-256 recorded in a decision before its first dev evaluation. Train and dev worlds do not exist yet (T2.6). pto has played only small worlds built in code (tests) and, for timing, bounds_check's constructed full-size world, where only CPU time and pto's own operating statistics (fill, waste share, price shares, ordering days, clips) were printed: no profit and no score. Its planner was compared with exact optima on constructed one-SKU instances (D-0255).

## Options considered

(a) fix the file now, before any world family exists; (b) wait for T2.6 and look at dev worlds first, which 4.2 forbids.

## Decision

Attempt 0 of pto is experiments/arms/pto.py as committed in 9404a8c on branch worktree-agent-a9de005226e6b6038, SHA-256 38048eb56ec6c0ebca57859d55bc6d408a57661edab76a8b78fdf6426b45a35b. It uses no train-world store-days.

## Why

The hash proves that nothing seen on dev shaped the starting point. The file imports numpy and scipy only and no experiments/ module, so the hash covers all of the arm's own code.

## How we would know it was wrong

The file on main has another hash when attempt 0 first plays a dev world. A change forced by review or by env_spec 5.3's choice of demand family before then needs a new decision with the new hash, saying what changed and why.
