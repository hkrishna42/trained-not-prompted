<!-- task:T1.6 | reviewer: prof-or | verdict: revise | 2026-12-23T03:34:25Z | S-0001 -->
## Evidence checked
- Commit 214b18f, as the brief names it.
  - `git show --stat 214b18f`: env_spec, the round-4 response and D-0069.
  - `git diff --stat 214b18f -- docs/env_spec.md` is empty, so I read the committed file.
  - The guard blocks `shasum`, so I could not recompute note seq 398's hash (6f2a25fb...).
- `git diff d5f7522 214b18f -- docs/env_spec.md`, every changed line:
  - section 5.2, steps 0 to 5 (the copula, the clamp, the exactness argument, the fixed criterion and standard-error method), the check before G2, and the first fixed sentence;
  - section 13 (the order of draws), P28, P27, P30, section 16 items 15 and 20, and L21, L25 and L26.
- `docs/review_responses/T1.6-round4.md` and D-0069, read in full. Ledger note seq 398 read.
- Protocol v1.2, read with `git show 74a7593:docs/RESEARCH_PROTOCOL.md`: 3.5 (lines 310 to 357), S10 (953 to 965), the G2 order check (1514) and the rival-explanation row (1629).
  - R1 to R6 are there.
  - It still cites D-0065. The response lists that as T1 to T3, for the reconciliation before the T1.9 freeze, as the brief says. I did not review those three protocol sentences.
- `./h check`: 15 PASS and no FAIL.
- The guard blocks `python` for reviewers, so the algebra below is by hand. It is not a result.
- On the brief: it asks me to look first at the exactness argument and at the loading. That steers where I look, not what I conclude.

## Findings

Closed from round 4:
- **B6, the construction.** The exactness argument in 5.2 step 4 is correct, and I checked each step:
  - z_i = w z_d + sqrt(1 - w^2) e_i, with z_d and e_i independent standard normals, is exactly N(0,1), so Phi(z_i) is exactly uniform;
  - step 3 is the correct inverse CDF of N(0, s_i^2) truncated to (-a, a), so each marginal is exact and strictly inside the limit, with no loop;
  - the map is increasing in z_i, so a department draw moves every member the same way, with no reversal and no conditional window.
  - This removes D-0065's cancellation. It is simpler than what it replaces, and section 16 item 20 tests it (goodness of fit, monotonicity in z_d, strict limit).
  - L25 now states the truncation compression correctly, and T2.4 reports the realised department spread.
- **M-F1.** The holdout criterion is fixed by decision before the first beta_tilde run and never reads a source count. Classification uses only the selected specification. s_i is fixed now as the marginal standard error from the selected model's own covariance (delta method, or the posterior SD), and the bootstrap is a diagnostic only. The fork is closed.
- **M-F2.** R1 to R6 are in v1.2.
- **m15.** Done.

- [blocking] B7. The loading w_i = min(1, s_d / s_i) is not the dependence the selected model implies, unless every item loads on its department with coefficient 1. Under the hierarchical fit the spec allows, it overstates the dependence.
  - **What the copula sets.** The latent correlation of two SKUs in one department is w_i w_j = s_d^2 / (s_i s_j). That equals the correlation of their estimation errors only if Cov(err_i, err_j) = s_d^2. That holds when err_i = err_d + eta_i with unit loading on the department error.
  - **What a partial-pooling fit gives.** A hierarchical (or empirical-Bayes) fit gives an item estimate of about lambda_i x own + (1 - lambda_i) x department. So err_i has a loading of about (1 - lambda_i) on err_d, and Cov(err_i, err_j) is about (1 - lambda_i)(1 - lambda_j) s_d^2.
  - **The size of the error.** The correct loading is then about (1 - lambda_i) s_d / s_i. min(1, s_d / s_i) overstates it by about 1 / (1 - lambda_i). That is largest for well-identified `data` SKUs, where lambda_i is near 1.
  - **Which way it biases.** Overstated dependence widens the between-world spread of department-level price response beyond what the calibration supports. The 36 train worlds are then more diverse than the data justify, which helps the trained policy transfer, and more shift levels are labelled "inside" the spread (protocol 3.5). That is the direction of H4.
  - That min(1, ·) is needed at all shows the expression is not a correlation in general.
  - The same formula is used for demand levels, in step 5.
  - **What closes it:** define w_i as the correlation between the item's and the department's log-elasticity estimates, Corr(ln|beta_tilde_i|, department pooled log elasticity), taken from the same covariance (or posterior draws) that already supplies s_i and s_d. It lies in [-1, 1] by construction. Say that it reduces to s_d / s_i exactly when the item's estimate loads on the department estimate with coefficient 1. A negative correlation should be floored at 0, or explained. Do the same for the level loading.
  - This is a definition, not a new mechanism. No other change is asked for.
- [minor] m16. The clamp's effect is not "less than 1e-11 on ln r" in general.
  - For small s_i, the truncation lies far out in the tail. Clamping u at 1e-12 then maps to z of about ±7.03, so ln r is about ±7.03 s_i instead of reaching ±a. At s_i = 0.05 that is about 0.351 against 0.366.
  - The clamp binds only when |z| > 7.03, with probability about 2e-12, so it is harmless. Restate the bound as such.
  - Also say that the implementation must evaluate the truncated quantile in a tail-stable way (log-space or erfc-based, for example `scipy.stats.truncnorm`). For small s_i, Phi(-a/s_i) underflows, and a naive evaluation loses precision.
- [minor] m17. Section 13 draws z_d and e_i "in a fixed order", by department and SKU. State the order, by department ID and SKU position, so that adding a variant or a small configuration cannot silently reorder the draws of the sealed worlds.

## Questions
1. B7: will w_i be defined as the fitted correlation of the item and department estimates, with s_d / s_i as its unit-loading special case? And the same for levels?

## Verdict
revise, on one definition. The copula is exact by the argument given, and it fixes B6 with less mechanism than before. M-F1 is closed. What remains is the loading.

As written, w_i = s_d / s_i assumes a unit loading on the department estimate that a partial-pooling fit does not have. That overstates within-department dependence, and so the train-world spread, in the direction that favours transfer. It freezes at G1 and is a one-line fix. Define w_i as the fitted item-department correlation, which reduces to s_d / s_i in the unit-loading case, and do the same for levels.

With that change alone I will pass T1.6. I am asking for nothing else, and m16 and m17 are at the author's discretion.
