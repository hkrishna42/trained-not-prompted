# D-0097: Protocol heuristic v3: H*'s order is capped at Q_max, min(ceil((S - IP')/case_pack), Q_max); everything else in D-0096 stands

- Date: 2026-12-23T05:17:13Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0096

## Context

sim-engineer's final cross-check of v1.5 (seq 506), Y1: 4.10 orders ceil((S - IP')/case_pack) cases with no upper limit, but env_spec 6 defines the order action as 0..Q_max (Q_max = 64 cases, P07); an order above it is outside the action space, step raises, and protocol 9.4 makes that a failed run.

## Options considered

Cap at Q_max in the formula; leave it uncapped and rely on capacity clipping (which applies after the action is validated, so it cannot prevent the raise).

## Decision

Everything in D-0096 stands. The order row is min(ceil((S_i - IP'_i)/case_pack), Q_max) cases when IP'_i <= s_i and IP'_i < S_i, otherwise none; capacity clipping then applies as for every arm.

## Why

The class must emit only valid actions. T2.9 checks that Q_max never binds before capacity on train or dev worlds (env_spec 6), so the cap should never bind in practice and changes no intended behaviour.

## How we would know it was wrong

The cap binds on any SKU-day in tuning or evaluation (then T2.9's Q_max check has failed, and the simulator side is investigated before G2 as env_spec 6 says).
