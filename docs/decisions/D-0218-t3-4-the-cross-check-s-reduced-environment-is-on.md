# D-0218: T3.4: the cross-check's reduced environment is one constructed small configuration t34-reduced-1 (5 SKUs, 60 days, sealed observation shapes) with naive and the exactly solved oracle as anchors

- Date: 2026-12-24T20:13:13Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

4.3: 'an env_spec 14.6 small configuration on train worlds, with 5 SKUs and 60-day episodes'; anchors naive and an exactly solved oracle on it. No train world exists (T2.6). T3.3's oracle (experiments/refdp.py, D-0203) is exact when its work budget is off, and is on T3.3's branch, not on main. T2.8's naive arm is on T2.8's branch, not on main.

## Options considered

(a) one constructed small configuration in code, shaped like a train world, with shelf lives small enough for exact DP; (b) wait for T2.6 and slice a train world to 5 SKUs and 60 days; (c) several constructed worlds

## Decision

(a), crosscheck.reduced_world(): family small, N 5, T 60, W 28, at the sealed shapes H 28, F 14, A 61, P 12, so the network input (252 columns) is the full-size one; packs by storegym.assign.case_packs (P34, P42), lead time 1 (P38), store terms at G1 values (P31 0.25, P32 0.25, P43 0, P44 0, P45 0, P46 1, P47 free, P39 21, P40 2, P41 3, P25 8, P07 64); three perishables with shelf lives 3, 4, 5 and two non-perishables, means 1.5, 1.0, 0.8, 4.0, 0.5 a day with a weekly pattern, margins 0.25 to 0.45 with elasticity -1/margin (5.2's Lerner rule). It is constructed, not calibrated. Training and evaluation use this world; training episodes draw seeds at or above 2^32, evaluation seeds are 5000 to 5019. Anchors: naive per protocol 4.5 in crosscheck.naive_profit (T2.8's reading at Q_max), and refdp.Oracle with budget 0, which is exact; the run stops if any SKU is restricted or D <= 0. In a scratch probe before any PPO run on this world (T3.3 WIP c83dbc1), every eval seed had D > 0 and no SKU was restricted.

## Why

4.3 asks for agreement of learners, which one world shows; (b) would stall T3.4 behind T2.4 and T2.6. The sealed shapes keep the network and the feature map the full-size ones. Shelf lives of 3 to 5 at these rates keep the DP exact, which 4.3 requires. The naive rule is the protocol's, so a copy here changes nothing; only D = J_oracle - J_naive scales the difference the rule reads, and naive cancels from it.

## How we would know it was wrong

The cited run cannot import T3.3's oracle from main (the run stops: T3.3 must merge first); the oracle reports a restricted SKU or D <= 0 on an eval seed; or a reviewer reads 'on train worlds' as requiring T2.6's worlds (then the check is rerun on a slice of a train world after T2.6, with new seeds, and both runs are reported).
