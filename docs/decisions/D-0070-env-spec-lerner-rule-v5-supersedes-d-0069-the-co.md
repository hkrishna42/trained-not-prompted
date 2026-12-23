# D-0070: env spec Lerner rule v5 (supersedes D-0069): the copula loading is the fitted item-department correlation, floored at 0, and 0 when the fit gives none

- Date: 2026-12-23T03:35:49Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0069

## Context

prof-or T1.6 r5 B7: D-0069's loading w_i = min(1, s_d/s_i) equals the item's correlation with its department estimate only when the item loads on the department with coefficient 1. Under partial pooling (item estimate about lambda own + (1 - lambda) department) the loading is about (1 - lambda_i) s_d / s_i, so D-0069 overstates within-department dependence. That widens the train-world spread and labels more shift levels 'inside', in the direction that favours transfer (H4). The same holds for the level loading. m16: the clamp's stated effect was wrong for small s_i. m17: the order of draws must be stated.

## Options considered

(a) keep min(1, s_d/s_i); (b) w_i = the fitted correlation Corr(ln abs(beta_tilde_i), department pooled log elasticity) from the selected model's covariance or posterior draws, floored at 0, and 0 when the fit gives no such correlation; (c) estimate lambda_i and set w = (1 - lambda_i) s_d / s_i

## Decision

(b). The full rule, standing alone: (1) Book unit cost c = round(p_ref (1 - 1/b_hat), 2); grid prices round(p_ref M[k], 2); margin band P30 per shelf-life class (G1 defaults perishable 0.25 to 0.45, non-perishable 0.15 to 0.35); price-lift cap P25 = 8. (2) Fixed before the first registered beta_tilde run: the band (G1 default, or a T2.5 decision from verified sources only); T2.4's holdout model-selection criterion, by decision. The standard-error method is fixed: marginal standard errors and correlations come from the selected model's own covariance (delta method) or posterior draws. Classification uses the selected specification only. A later band change is a protocol-12 deviation reported against the pre-registered counts. (3) Sources: data (negative, in band, s_i <= 0.5) DATA P11; weak (in band, s_i > 0.5) ASSUMPTION P27, drawn; edge_inelastic, edge_elastic, wrong_sign ASSUMPTION P27 at the band edge, r = 1. s_max moves labels only. (4) Draw for data and weak SKUs: z_i = w_i z_d + sqrt(1 - w_i^2) e_i; w_i = max(0, Corr(ln abs(beta_tilde_i), ln abs(beta_tilde_d))) from that covariance; w_i = 0 when the fit gives no department estimate or no such correlation (independent draws, the conservative direction); ln r_i = the inverse CDF of N(0, s_i^2) truncated to (-a, a) at Phi(z_i), a = ln(3)/3, evaluated tail-stably. Under unit loading w_i reduces to s_d/s_i. Levels: the same, with the item-store level's fitted correlation with its (store, department) level, and a = ln(2)/3. The count of floored negative correlations is reported. (5) Order of draws: departments by dept_id ascending, then SKUs by position; levels by (store_id, dept_id), then item-stores by position. Shift and variant worlds use their base world's key, so their draws equal the base world's. (6) Corners are reduced by narrowing the draw limit; widening past the innermost shift levels widens the shift grid (protocol 3.5).

## Why

(a) overstates dependence in the direction of the hypothesis. (c) needs lambda_i, which not every model exposes, and is only an approximation of (b). (b) is a definition, read off the same covariance that already gives s_i and s_d. It lies in [-1, 1] by construction, reduces to s_d/s_i under unit loading, and gives exact pairwise latent correlations w_i w_j under a one-factor structure. Flooring at 0, and 0 when absent, errs towards less spread, against the hypothesis.

## How we would know it was wrong

Many fitted correlations are negative, so the floor is doing real work; or the realised between-world spread of a department's mean ln r, reported by T2.4, departs far from what the fitted covariance implies; or the item-item error correlations of the selected fit are far from w_i w_j (the structure is not one-factor).
