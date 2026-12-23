# D-0093: env spec Lerner rule v7 (supersedes D-0083): the margin band is fixed before T2.4 reads any M5 sales, the same trigger as the calibration rules

- Date: 2026-12-23T04:51:30Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0083

## Context

v1.4 cross-check X3 (seq 483): D-0083 fixed the band 'before the first beta_tilde run', and let T2.5 replace the G1 default up to then. Protocol v1.4 10.1 binds 'T2.4 reads M5 sales only after the margin band P30 is recorded'. One rule had two triggers, and under the spec T2.5 could still change the band after T2.4 had read sales. env_spec 5.3's other calibration rules are already fixed before T2.4 reads any M5 sales.

## Options considered

(a) keep the later trigger (before the first elasticity run); (b) move it to before T2.4 reads any M5 sales, matching 5.3 and protocol 10.1

## Decision

(b). Everything else in D-0083 stands unchanged, restated here. (1) c = round(p_ref (1 - 1/b_hat), 2); grid prices round(p_ref M[k], 2); margin band P30 per shelf-life class (G1 defaults perishable 0.25 to 0.45, non-perishable 0.15 to 0.35); price-lift cap P25 = 8. (2) The band is fixed before T2.4 reads any M5 sales: the G1 default, or a T2.5 decision from verified sources only, recorded in the ledger before T2.4's first registered run that reads M5 sales. That run and every elasticity run record the band and the decision's seq (or 'G1 default'). The integrity-auditor checks the order at G2. A later change is a protocol-12 deviation reported against the pre-registered counts. (3) Sources: data (in band, s_i <= 0.5) DATA P11; weak (in band, s_i > 0.5), drawn; edge_inelastic, edge_elastic, wrong_sign at the band edge with r = 1; all non-data ASSUMPTION P27; s_max moves labels only. (4) Draw: z_i = w_i z_d + sqrt(1 - w_i^2) e_i, w_i = max(0, fitted Corr(ln abs(beta_tilde_i), ln abs(beta_tilde_d))), 0 if none; ln r_i the truncated-normal inverse CDF at Phi(z_i), a = ln(3)/3, tail-stable; levels likewise with a = ln(2)/3; draw order as env_spec 13. (5) Calibration, fixed now (env_spec 5.3): listed days only; suspect runs of at least max(7, ceil(ln(100)/mu_bar)) zero days, dropped in the primary fit and kept in the envelope fit; the holdout is the dev window (T-567 to T-388) of the train-and-dev stores; 36 candidates (NB, zero-inflated NB or hurdle NB x K_s 0, 1, 2 x events by type or name x leads 0 or 3); the criterion is the mean holdout log predictive probability, and the fewest-parameter specification within 0.001 nats wins; test-store fits use the selected specification without reselection; standard errors and correlations from the selected model's own covariance or posterior draws; classification uses the selected specification, and the others' counts are reported.

## Why

With (a), T2.5 could set the band after T2.4 had seen sales, and price variation in the sales data could inform it. (b) closes that path, gives the band the same trigger as every other calibration rule, and makes the spec and protocol 10.1 state one rule.

## How we would know it was wrong

The ledger shows a P30 record after T2.4's first run that reads M5 sales, without a deviation record.
