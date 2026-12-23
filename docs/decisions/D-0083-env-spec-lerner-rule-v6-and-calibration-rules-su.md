# D-0083: env spec Lerner rule v6 and calibration rules (supersedes D-0070): suspect stockout runs, the holdout, the candidate specifications and the selection criterion fixed before any data

- Date: 2026-12-23T04:20:41Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0070

## Context

G1 r1 prof-stats M3: three calibration choices that feed pre-registered quantities had no rule fixed before data: what a suspect stockout run is (it sets one width of protocol 8.2's envelope); which days form the time-split holdout; and the selection criterion (D-0070 left it to a T2.4 decision, 'for example the mean log predictive score'), which also chose the count family and so the specification that classifies elasticity sources, the 50% rule and S10.

## Options considered

(a) T2.4 fixes each by decision before its first read of M5 sales; (b) fix all three in the spec now, with the candidate set, so that T2.4 only applies them and records outcomes

## Decision

(b), in env_spec 5.3. The Lerner rule, standing alone: (1) c = round(p_ref (1 - 1/b_hat), 2); grid prices round(p_ref M[k], 2); margin band P30 per shelf-life class (G1 defaults perishable 0.25 to 0.45, non-perishable 0.15 to 0.35); price-lift cap P25 = 8. (2) Before the first beta_tilde run, the band is fixed: the G1 default, or a T2.5 decision from verified sources only. A later change is a protocol-12 deviation reported against the pre-registered counts. (3) Sources: data (in band, s_i <= 0.5) DATA P11; weak (in band, s_i > 0.5), drawn; edge_inelastic, edge_elastic, wrong_sign at the band edge with r = 1; all non-data ASSUMPTION P27; s_max moves labels only. (4) Draw: z_i = w_i z_d + sqrt(1 - w_i^2) e_i, w_i = max(0, fitted Corr(ln abs(beta_tilde_i), ln abs(beta_tilde_d))), 0 if none; ln r_i the truncated-normal inverse CDF at Phi(z_i), a = ln(3)/3, tail-stable; levels likewise with a = ln(2)/3; draw order as env_spec 13. (5) Calibration, fixed now. Only listed days (a price record) enter. A suspect stockout run is a run of zero-sales listed days of length at least max(7, ceil(ln(100)/mu_bar)), mu_bar being the item-store's mean daily sales over its listed fitting days. The primary fit drops suspect days; the fit keeping them is for protocol 8.2's envelope. The holdout is the dev window (days T-567 to T-388) of the train-and-dev stores: fit on earlier days, score on its listed non-suspect days, then refit the winner on all data to the last dev day. Candidates: NB, zero-inflated NB or hurdle NB; K_s 0, 1 or 2; events by type or by name; event leads 0 or 3 days: 36 in all, with level, trend, weekday, SNAP and department-pooled elasticity in every one. Criterion: mean log predictive probability of observed daily sales per holdout observation; the fewest-parameter specification within 0.001 nats of the best wins. Test-store fits use the selected specification without reselection. Standard errors and correlations come from the selected model's own covariance (delta method) or posterior draws. Classification uses the selected specification; the others' counts are reported.

## Why

(a) leaves three forks open until T2.4 and relies on ledger order. (b) closes them before any data exist, so no outcome can steer them. One criterion chooses everything, including the count family, so nothing is chosen by eye. A Poisson run-length threshold with a one-week floor is mechanical and the envelope carries its error.

## How we would know it was wrong

The Poisson threshold flags so many runs that the primary fit drops a large share of slow sellers' days (T2.4 reports the share); or no candidate fits the holdout acceptably (coverage far from nominal), so the fixed set is too narrow; or the 0.001-nat tie rule changes the selection in a way a sensitivity check shows to matter.
