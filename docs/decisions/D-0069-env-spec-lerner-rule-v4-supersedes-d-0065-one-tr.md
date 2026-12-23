# D-0069: env spec Lerner rule v4 (supersedes D-0065): one truncation per SKU through a Gaussian copula with a shared department score; the classification specification and the standard-error method fixed before any source count

- Date: 2026-12-23T03:28:52Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0065

## Context

prof-or T1.6 r4. B6: D-0065 truncated the department part, then the item part inside what was left. That pushes each item against its department, and cancels a third to three quarters of the department shift at plausible standard errors (prof-or's hand arithmetic). M-F1: T2.4's choice of specification and of standard-error method can still move SKUs across s_max and the band. m15: s_max changes labels only. The lead asked for the simplest construction a reviewer can check by reading.

## Options considered

(a) one truncation of the total via a Gaussian copula: z_i = w_i z_d + sqrt(1 - w_i^2) e_i, then ln r_i = the truncated-normal quantile of Phi(z_i); (b) drop the department part and return to independent draws, stating M-E3's consequences in L25; (c) keep D-0065's sequential truncation, state the attenuation and measure it before G2; (d) give the department and item parts disjoint shares of the limit

## Decision

(a). The full rule, standing alone: (1) Book unit cost c = round(p_ref (1 - 1/b_hat), 2); grid prices round(p_ref M[k], 2); margin band P30 per shelf-life class (G1 defaults perishable 0.25 to 0.45, non-perishable 0.15 to 0.35); price-lift cap P25 = 8. (2) Before the first registered run that computes any beta_tilde: the band is fixed (G1 default, or a T2.5 decision from verified sources only), T2.4 fixes by decision its model-selection criterion on the time-split holdout, and the standard-error method is fixed now. s_i is the marginal standard error of ln abs(beta_tilde_i), department part included, from the selected model's own covariance (delta method, or the posterior SD for a Bayesian fit); s_d is the same for the department's pooled log elasticity. Classification uses the holdout-selected specification only; counts under the other specifications are reported beside it. A later change to the band is a protocol-12 deviation reported against the pre-registered counts. (3) Sources: data (negative, in band, s_i <= 0.5) DATA P11; weak (in band, s_i > 0.5) ASSUMPTION P27, drawn; edge_inelastic, edge_elastic, wrong_sign ASSUMPTION P27 at the band edge, r = 1. data and weak are simulated identically; s_max moves labels only. (4) Draw for data and weak SKUs: one standard normal z_d per department and world, one e_i per SKU and world; w_i = min(1, s_d / s_i); z_i = w_i z_d + sqrt(1 - w_i^2) e_i; ln r_i = s_i Phi^-1( Phi(-a/s_i) + Phi(z_i) (Phi(a/s_i) - Phi(-a/s_i)) ), a = ln(3)/3. Levels: the same, with a (store, department) score and a = ln(2)/3. (5) Corners are reduced by narrowing the draw limit; widening past the innermost shift levels widens the shift grid (protocol 3.5).

## Why

It can be checked by reading three facts. z_i is exactly standard normal, since its weights' squares sum to 1. Phi(z_i) is exactly uniform. The inverse-CDF step then gives each SKU exactly the truncated normal N(0, s_i^2) on (-a, a) that protocol 3.5 requires, strictly inside the limit, with no loop. SKUs of a department have score correlation w_i w_j, and the map is increasing, so the department shift moves every member the same way: nothing is pushed back. It is simpler than (c), which is the construction under review: one truncated step instead of two, and nothing to measure later. (b) is shorter by one line but brings back M-E3's collapse of store-level spread. (d) needs an arbitrary split of the limit. Fixing the selection criterion and the standard-error method before any count closes M-F1's fork.

## How we would know it was wrong

The realised between-world standard deviation of a department's mean ln r over the train worlds (reported by T2.4 from the draws, no simulation needed) is far below what s_d and the truncation imply; or T2.4 cannot produce s_d (then w = 0 and L25's independence consequences apply); or a diagnostic bootstrap shows the normal on log scale badly misdescribes the selected model's uncertainty.
