<!-- gate:G1 | reviewer: prof-or | verdict: pass | 2026-12-23T05:52:13Z | S-0001 -->
## Evidence checked
- The round-4 section of the package (`docs/review_packages/G1.md`, e1d04d5). `docs/review_responses/G1-round3-protocol.md` (B4, M7, M8, m8; the v1.5.3 and v1.5.4 tables) and `G1-round3-spec.md` (E1 to E17, D-0099, D-0100).
- `git diff 2d8b7f2 0aebf89 -- docs/RESEARCH_PROTOCOL.md`, every changed line. `git diff 9d48d23 0aebf89 -- docs/env_spec.md`, every changed line on count families, `soldout_hist`, `static_profit` and the Lerner test. `git diff 0aebf89 HEAD` on both documents is empty.
- `./h check`: 15 PASS, no FAIL.
- 4.10's new table "Reordering before a stockout", recomputed by hand (assumed values, not results):
  - non-perishable: CR = 0.25 / (0.25 + 0.25 x 0.75 / 365) = 0.99795, z = 2.87. sigma_L = 3 x 2 = 6, so s = 20 + 17.2 = 37.2. EOQ = sqrt(2 x 0.5 x 5 / (0.5 / 365)) = 60.4, so S = 97.6;
  - 5-day perishable: CR = 0.25 / (0.25 + 0.75 / 5 + 0.0005) = 0.624, z = 0.32. sigma_L = sqrt(10) x sqrt(2) = 4.47, so s = 21.4. q = min(EOQ = 85, mu x SL = 50) = 50. S = max(21.4, min(71.4, 1 x 10 x 6)) = 60.
  - Both rows match.
- The order rule. It orders only when IP' <= s and IP' < S. IP' is never negative, and s now carries mu_L plus safety stock, so neither example can wait for a stockout before reordering. With m_Q = 0, S = s, which is pure base-stock. The perishable cap now acts on S and never pushes it below s.
- S13 (7.5) and spec 14.3's `static_profit`. Gamma = max_j static_profit[j] - static_profit[5], at true parameters with stock not limiting. It depends on the world only. It is written only in naive's official episodes and is null elsewhere. It adds no privileged reader and no run, and its fixed sentence says it is not an estimate of how much of C2.1 came from pricing.
- D-0099. Dropping the hurdle form is right for the store, because a hurdle mean with a price-independent zero share breaks the Lerner tie for slow movers. The zero-inflated NB keeps E[D] = (1 - pi) lambda, proportional to lambda. No data are registered (C5: 0 files), so the candidate set changed before any data were read.
- D-0100's sold-out flag at zero opening stock. It removes the case where H* or `pto` would have read a stocked-out day as zero demand.
- The brief named the documents, responses and diffs, and I checked each against the committed text.

## Findings
- **B4, closed.** s_i = mu_L + (z + Δz) sigma_L carries the lead-time protection, and S_i = s_i + q_i. I verified the arithmetic above. The overstock trigger reads the new S as the order-up-to level, which is its intended meaning.
- **M7, closed.** S13 prints the per-SKU static-price gain in NS units on every test pair beside C2.1, with S10's split and a fixed sentence. With it, the fourth limit of H* (no static per-SKU price learning) is acceptable to me for H2's comparator. It is a property a store's own heuristic would share, it is stated before data, and its size will be visible.
- **M8, closed.** W_i is "after the estimated-withdrawal idea of Broekmeulen and van Donselaar (2009). The formula is ours". That matches related_work line 163 and what has been read.
- **m8, closed.** The protocol's stale citations now read "as carried by D-0102".
- [minor] m9. **S13's sentence.** It says a per-SKU static price "would gain about <SG>". It should add "with stock not limiting", as the record's definition does. With finite stock and spoilage, the realised static gain can be smaller.
- [minor] m10. **Capacity clips.** S_i now includes q_i, so the capacity clip may bind often on slow non-perishables. The clip rate is reported (D-0101), which is the right treatment. T3.1's review (mine) will read it beside the kept m_Q.
- [minor] m11. **W_i's horizon.** W_i looks over min(L+1, SL). Outdating within the new batch's own cycle is left to the m_cap cap. That is acceptable for a heuristic, and m_cap is tuned.

## Questions
None for this gate. m9 is at the author's discretion. m10 and m11 are for my T3.1 review.

## Verdict
pass. Protocol v1.5.4 (0aebf89) and env_spec (4ffc462) meet the G1 row for my remit: the environment spec and the protocol's arms, anchors, bounds and costs are complete, and a replenishment practitioner would take them seriously.
- `pto` is a stochastic, censoring-aware planner that prices and orders jointly.
- The heuristic is a textbook (s,S) or base-stock policy with shelf-life-aware protection on the reorder point, an outdating-adjusted inventory position and expiry-triggered markdowns. Its formulas and attempt-0 values are fixed before data.
- Naive replaces what left the shelf.
- The oracle is called a reference, and its quality is checked against exact DP in both price modes. Hindsight is a proven bound.
- Censoring parity holds for every arm.
- The declined cost sensitivities are now exact re-scorings, and the static-price gain the heuristic forgoes is measured beside H2.

The operating parameters remain assumptions with ranges until T2.5, as labelled. Hari's open items (T0.7 to T0.9, Q-020 and the others) are outside this verdict.
