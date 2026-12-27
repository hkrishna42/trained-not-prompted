# D-0285: pto attempt 0, fixed by hash: experiments/arms/pto.py at c124b746, the final arm of round 1

- Date: 2026-12-25T13:16:10Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0256

## Context

Protocol 4.2 (D-0095): an arm's attempt-0 file is committed and its SHA-256 recorded in a decision before its first dev-world run that writes a score. D-0256 did that for the file of 9404a8c (38048eb5...). prof-or's round 1 (B1) and D-0278 changed the arm since, by D-0275 and D-0284, and B1 asks that a new attempt-0 hash supersede D-0256's before any dev run. Until now the final hash stood only in a note (ledger event 2382). No train, dev, test or shift world has been played by this file or by an earlier version: those worlds do not exist yet (T2.6). What has been played are constructed instances: one-SKU cases against the exact optimum, three small configurations, one replayed made-up store and bounds_check's full-size world for timing. Unlike when D-0256 was filed, profit was computed on some of these, and the design was chosen on part of them (D-0275, D-0276, D-0284). Protocol 4.2 allows that before attempt 0.

## Options considered

(a) Record the new hash now; (b) wait until m1 is closed after T2.4 and record one hash then, which leaves the ledger naming a file that no longer is the arm; (c) leave it in the note, which 4.2 does not accept.

## Decision

(a). Attempt 0 of pto is experiments/arms/pto.py as committed in 0481128 and merged to main in ada16a5, SHA-256 c124b746acef7d86854b2dc96b41f9ae7ac1561107b9d542794f139934ad4711. PARAMS as shipped: scenarios 1024, coarse 128, finalists 16, margin_sd 1.0, spread 0.5, level_sd 2.0, trend_sd 0.3, elasticity_sd 0.2, weekday_sd 0.3, snap_sd 0.2, event_sd 0.3, season_sd 0.2, k_grid (0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 20.0, 100.0), z (-99.0, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0), gap (0.0, 0.5, 1.0), order_width 4. Carried over from D-0256, still true: it uses no train-world store-days; it imports no experiments/ module and, outside Python's standard library, only numpy and scipy, so the hash covers all of the arm's own code; any change before the first dev run needs a new decision with the new hash, saying what changed and why. Known now to be able to change it before then: m1 (task-T3.2 prof-or r1), closed by decision after T2.4, that is the dispersion grid, which stops at 0.1 where env_spec allows 0.01, and a zero-inflated family if env_spec 5.3 selects one; and a finding of prof-or's round 2. Apart from these the arm does not change (D-0278).

## Why

The hash proves that nothing seen on dev shaped the starting point, and it only does so if it is the hash of the file that will play. Recording it now closes that part of B1. If m1 changes the file, superseding this costs one decision.

## How we would know it was wrong

The file on main has another hash when attempt 0 first plays a dev world and no later decision records it; or a dev-world run of attempt 0 does not carry the recorded hash; or a run of pto on a train, dev, test or shift world from before this decision turns up.
