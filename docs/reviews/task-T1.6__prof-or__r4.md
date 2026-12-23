<!-- task:T1.6 | reviewer: prof-or | verdict: revise | 2026-12-23T03:27:23Z | S-0001 -->
## Evidence checked
- Commit d5f7522, as the corrected brief names it.
  - `git show --stat d5f7522`: docs/env_spec.md, docs/review_responses/T1.6-round3.md and D-0065.
  - `git diff --stat d5f7522 -- docs/env_spec.md` is empty, so the file I read is the committed one.
  - The guard blocks `shasum`, so I could not recompute note seq 378's hash (604a8f0b...).
  - The first brief said to use `git log -1`. The coordinator corrected that; I did not rely on it.
- `docs/review_responses/T1.6-round3.md`, read in full, including the R1 to R6 list for the protocol.
- `docs/env_spec.md` at d5f7522:
  - section 5.2 in full, steps 0 to 5, the counting rules, the three fixed sentences, the check before G2 and "What r = 1 means";
  - the P28 row, section 14.3 (source and r recorded per SKU), section 16 items 15 and 20, and L21, L25 and L26.
  - `git diff 4d08e27 d5f7522 -- docs/env_spec.md` for what changed.
- D-0065, read in full.
- Ledger, in `harness/ledger/events.jsonl`:
  - seq 373 (D-0065);
  - seq 374 and 375 (the "narrowed" note and its D-0063 to D-0065 correction);
  - seq 378 (round-4 evidence);
  - seq 381, the lead's dispatch rule: T2.4's elasticity fit is not dispatched before T2.5's band decision or a recorded G1-default decision, and the G2 auditor checks the order. I confirmed it exists and says this.
- Protocol v1.1 (9ec7374), section 3.5. R1 to R6 are not in it, as the response says.
- `./h check`: 15 PASS and no FAIL.
- I could not run code: the guard blocks `python` and `uv run` for reviewers. The arithmetic below is by hand, from the standard truncated-normal mean E = -s (phi(beta) - phi(alpha)) / (Phi(beta) - Phi(alpha)). It is not a result.
- On the brief: it asks me to look first at s_max and at the sequential truncation. That steers where I look, not what I conclude.

## Findings

Closed from round 3:
- **B5.** Step 0 fixes the classification band before the first beta_tilde run, from verified sources only. The run records the band and the decision's seq. The G2 auditor and the loader both check it. A later change is a protocol-12 deviation, reported against the pre-registered counts. Lead note seq 381 adds the dispatch order. This closes the forking path I raised.
- **M-E1.** r = 1 is kept and its consequences stated: the third fixed sentence, edge SKUs readable from book cost (section 11, L26), and results by source required for pricing claims.
- **M-E2.** s_max is in place, a new `weak` source counts against the 50%, and the fixed sentences give the counts separately.
- **m11 to m14.** Fixed.

- [blocking] B6. The sequential truncation undoes much of the department component it adds (M-E3).
  - **How the draw works.** Step 4 draws rho_d first. It then truncates the item part rho_i to (-a - rho_d, a - rho_d), with a = ln(3)/3 = 0.366.
  - **What goes wrong.** When rho_d is large, the item window is pushed to the opposite side, so E[rho_i | rho_d] has the opposite sign to rho_d. The department mean of ln r, which is what M-E3 needed, is pulled back towards zero. When the item standard deviation is about a or more, ln r tends towards uniform on (-a, a) whatever rho_d is.
  - **Hand arithmetic on assumed standard errors:**

    | s_d | s_i | item sd | rho_d | E[ln r given rho_d] | share of rho_d kept |
    |---|---|---|---|---|---|
    | 0.2 | 0.45 | 0.40 | 0.30 | 0.07 | about 24% |
    | 0.2 | 0.45 | 0.40 | 0.15 | 0.04 | about 25% |
    | 0.1 | 0.30 | 0.28 | 0.15 | 0.065 | about 44% |
    | 0.3 | 0.35 | 0.18 | 0.30 | 0.20 | about 65% |

  - So with s_i up to s_max = 0.5, and above it for `weak` SKUs, between a third and three quarters of the department shift is cancelled. The between-world spread of the department mean is shrunk by the same factor.
  - **What is then not true.** The response's claim that protocol 3.5's spread label "then reflects that uncertainty" does not hold. L25 implies that consequences (a) and (b) arise only in the s_d = 0 fallback, which is also wrong.
  - **What closes it** (either is acceptable):
    - (1) A construction that truncates once, or splits the limit. For example, map the combined standard normal score z = (s_d z_d + s_item z_i) / s_tot through the truncated quantile of the total, so the department part enters every item's score monotonically. Or give rho_d and rho_i fixed, disjoint shares of a, with no dependence between them.
    - (2) Keep the scheme. Then L25 must state the attenuation, and T2.4 must report the realised between-world standard deviation of the department mean of ln r against s_d. Protocol 3.5's spread label must also be read in that light.
  - This is structure that freezes at G1 and is cheap to change now, so I prefer (1).
- [major] M-F1. The classification can still be moved through T2.4's own choices. The response raises this itself.
  - **Specification choices.** Pooling, shrinkage, and with or without suspect stockout days all move beta_tilde and s_i, and so the 50% count. Step 0 makes the counts under every specification visible, and D-0065's wrong-if names the risk. Visibility detects it; it does not prevent it.
  - **The standard-error method.** P28 allows "delta method, or the bootstrap SD, as T2.4 records". Which method is used moves SKUs across s_max.
  - **What closes it:** one sentence in step 0. The specification used for classification is the one T2.4 selects by its holdout criterion, and the standard-error method is fixed before any source count is computed. The 50% test is run on that specification, with the other counts reported beside it.
  - **Which standard error.** Also say that s_i is the total (marginal) standard error of the item's log elasticity, including the department part, as in a hierarchical posterior. Otherwise s_i^2 - s_d^2 is not the item-specific variance.
- [major] M-F2. Carried to G1: R1 to R6 are not in protocol v1.1.
  - Results by source must be split three ways: `data`, `weak` and edge.
  - The source counts and the three fixed sentences go in 13.1.
  - Step 0 becomes a G2 check.
  - "Raising" becomes "narrowing" in 3.5.
  - The spread label must be stated for both the s_d > 0 and s_d = 0 cases, adjusted for B6.
  - These do not block T1.6, but G1 must not pass without them in the committed v1.2.
- [minor] m15. s_max = 0.5 (t of about 2) is a sound, conventional choice, and it is fixed in advance.
  - It changes only labels: `data` and `weak` SKUs are simulated identically. So s_max cannot distort the dynamics, only the 50% count and the sentence. Say so in step 2.
  - At s_i = 0.5 the truncated mass is about 46% (1 - (Phi(0.73) - Phi(-0.73))). A `data` SKU near s_max is therefore drawn almost uniformly across the limits. That is acceptable, and the fixed sentence reports it.
  - Under department pooling or shrinkage, an item can pass s_max mainly by borrowing from its department. The first fixed sentence should say "pooled within department where T2.4 pools", so that "calibrated to the data" does not imply item-level identification.

## Questions
1. B6: will you change the construction (1), or keep it and state the attenuation, with T2.4 reporting the realised department spread (2)?
2. M-F1: is the classification specification the holdout-selected one, and is the standard-error method fixed before any source count is computed?
3. M-F1: is s_i the marginal standard error, department part included?

## Verdict
revise. B5 is closed properly: the band is fixed before any estimate exists, the ledger can prove the order, and the lead's dispatch rule backs it. M-E1 and M-E2 are answered well. s_max = 0.5 is a defensible precision limit, fixed in advance, and it affects only labels.

The one thing I cannot pass is the sequential truncation (B6). As written, it cancels a third to three quarters of the department shift in the regime the data will probably put us in. So the fix for M-E3 does much less than the spec and the response say, and it freezes at G1.

Change the construction, or state and measure the attenuation. Then add the one-sentence rule fixing T2.4's classification specification and standard-error method in advance (M-F1). With those, I expect to pass T1.6. G1 still needs R1 to R6 in the committed protocol.
