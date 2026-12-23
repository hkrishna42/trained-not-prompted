<!-- gate:G1 | reviewer: prof-or | verdict: revise | 2026-12-23T05:01:19Z | S-0001 -->
## Evidence checked
- Round-2 package `docs/review_packages/G1.md` ("Round 2" section, commit dfe28ad), the index `docs/review_responses/G1-round1.md`, and the answers in `G1-round1-protocol.md` (prof-or section; v1.4.1 and v1.4.2 notes) and `G1-round1-spec.md` (sections 3 and 4, P1 to P8). I also read `docs/related_work.md` lines 180 to 259 (class H*, Fadda et al. 2024), at HEAD; the brief names fa375d5.
- `docs/RESEARCH_PROTOCOL.md` v1.4.2 as committed at b011d10. I read 4.1, 4.5, 4.9, 4.10 (every formula and every row of the theta table), 5.6, 7.5 S12 and 10.1 in full. `git diff b011d10 HEAD` on the protocol and spec is empty.
- env_spec at b011d10: section 5.2's "Parity" bullet (line 524) and section 10's `shelf_life` field (line 824: "0 means non-perishable").
- `./h check`: 15 PASS, no FAIL.
- External, for M5: the TU/e profile of R. Broekmeulen, via search result text, names "the Estimated Withdrawal & Aging (EWA) inventory control policy for perishables" and says it makes "it possible to order right quantities at the right time to achieve the target service level with the lowest amount of waste". The full text of the 2009 paper returned 403, so I have not read EWA's formulas. What I ask for below is stated on its own terms, not as a quotation of that paper.
- On the brief: it states where each of my findings is answered ("Your B1 is answered by protocol 4.9"). I checked each one against the committed text.

## Findings
**Round-1 findings: closed.**
- **B1, closed.** 4.9 makes `pto` a stochastic rolling-horizon planner, re-solved daily, maximising expected profit under the forecast distribution, by sample-average approximation (SAA) or quantile plan. Prices are planned jointly with orders, and the forecast is censoring-aware. A certainty-equivalent plan is excluded "with or without a safety-stock term", and the paper name says "stochastic". The F = 14 calendar limit on the horizon (X1) is handled honestly. T3.2's text is governed by D-0081 until Q-024.
- **M1, closed.** 4.5: naive replaces sales plus write-offs, with the reason and its effect on D, delta and the 13.5 triggers stated.
- **M2, closed.** 10.1: the pilot runs only after T2.12 and the T2.9 probe, and before T3.5 and T3.6. Enforcement is at dispatch under D-0081, and that is recorded.
- **M3, closed.** 4.5 and 5.6:
  - `oracle` and `oracle-list` are checked against exact dynamic programming (DP) at T = 180 in both price modes, with the exact pricing share beside them;
  - PS is printed beside the oracle's NS_h;
  - "the reference planner" is the wording;
  - the normaliser rule is untouched.
- **M4, closed.** S12 re-scores every tier1-v1 episode exactly at pi_L = 0.5 and v_T = 0.5, with no new runs. It correctly says the anchors are re-scored, not re-planned, and drops NS_h there.
- **m2 and m3, closed.** "Ignoring inventory costs" is in 5.6, and D / J_oracle is reported.

**New in v1.4: class H* (4.10).** I was asked to check it against the literature. The class is the right one, but two of its frozen formulas break it. Under 4.10, changing a formula after attempt 0 is a deviation, so they must be right now.
- [blocking] **B2. H* cannot hold safety stock on any perishable SKU.**
  - 4.10 sets CR_i by "its one-day perishable form" whenever `shelf_life` > 0. That form is CR = g / (g + (1 - g)(1 + d)), which is at most g, and g lies in 0.25 to 0.45 on the perishable band (env_spec 5.2, 7.1). So z(CR_i) < 0 for every perishable.
  - S_i = mu_L + m_S[c] z(CR_i) sigma_L, with m_S in [0, 3]. A non-negative multiplier can shrink a negative z towards zero but never make it positive. So S_i <= mu_L for every perishable at every theta in range. At attempt 0, S_i = mu_L - 0.67 sigma_L at g = 0.25.
  - The claim "the tuned m_S absorbs the difference for longer shelf lives" is false as written. A 5- or 7-day item, Fadda's own setting, needs a service level well above 50%, and the class cannot reach it.
  - Env_spec L23 says the ranking rests on perishables, and the heuristic is one of H2's two classical arms. As frozen, it is weak by construction exactly where the ranking is decided, which is the outcome prof-advisor's B1 asked the class to prevent.
  - What closes it: a CR that reflects the shelf life, or a per-class safety factor whose range includes positive z (for example an additive z offset, or a tuned target service level per class), with attempt-0 values fixed now.
- [blocking] **B3. The (s,S) branch cannot work for non-perishables.**
  - The reorder gap is q_i = m_Q min(EOQ, mu_hat max(shelf_life, 1)). For a non-perishable `shelf_life` = 0 (env_spec 10), so the cap is mu_hat x 1. The gap is therefore at most m_Q mu_hat, two days of demand at m_Q's range end.
  - The (s,S) branch exists for SKUs where the order fee matters. Those are the non-perishable slow and medium movers, and their EOQ runs to many days.
  - Arithmetic on assumed values, not results: K = 0.5, holding rate 0.25 on a unit cost of 2, mu = 5 a day. EOQ is about 60 units, 12 days. The cap forces an order line every one to two days, which is about 0.5 a day in fees against about 0.08 a day at EOQ.
  - Case packs larger than the cap soften this, but the formula still removes the policy's reason for existing.
  - What closes it: apply the shelf-life cap to perishables only. For example, take EOQ alone when `shelf_life` = 0.
- [major] **M5. Units that will expire unsold are counted as available.**
  - IP_i counts every on-hand unit, including units that will expire before they can sell under FIFO.
  - 4.10 drops my m1 as "age-aware withdrawal ... env_spec 6 has no action that removes stock". That misreads it. I meant Estimated Withdrawal and Aging, an ordering rule, not a physical withdrawal. It needs only `on_hand` by age and mu_hat: subtract from IP the units projected to expire unsold within lead time plus one day, then order up to S.
  - Without it, base-stock on a FIFO perishable with case packs counts doomed units as cover. It then re-orders only after the write-off, and stocks out for the lead time. This is the store type (FIFO, case packs, positive lead time, grocery) that rule was built for.
  - Answer in writing before the freeze: add it as a formula row, which needs no extra theta, or give the argument for leaving it out.
- [major] **M6. The frozen pair disagree on the heuristic's static price.** Env_spec 5.2's "Parity" bullet (line 524) says "The heuristic's price rule can hold any allowed grid level as a static per-SKU price (protocol 4.1, T3.1)". H* has only a shared offset b. One of the two documents must change before the freeze.
- [minor] m5. **Order rounding.** The order is max(1, round((S_i - IP_i) / case_pack)) whenever IP_i <= s_i. With m_Q = 0 that orders a full case even when IP_i is a fraction of a unit below S_i. The usual (R, s, nQ) rule orders the smallest n with IP + nQ >= S, that is ceil. State which one is intended.
- [minor] m6. **Dropping sold-out days.** Dropping sold-out days from mu_hat removes censoring but biases the rate low, because sold-out days are high-demand days. That is acceptable and standard. Say so in 4.10's limits.
- [minor] m7. **The three wording items.** The three wording items the package lists (13.1 line 2301, 4.9's restated F, the register row title) are as described. Fix them with the above.

## Questions
1. (B2) What form of CR or safety factor will H* use for perishables? Show by arithmetic that the frozen range lets S_i exceed mu_L for a 5- to 7-day item at g = 0.25 to 0.45.
2. (B3) Will the q_i cap be restricted to perishables?
3. (M5) Will the outdating-adjusted inventory position be added? If not, what is the written argument that it cannot change H2's ranking on perishables?
4. (M6) Which document changes: the spec's per-SKU parity sentence, or H*'s price base?

## Verdict
revise. Every round-1 finding of mine is closed in the committed text. `pto` is now a planner a practitioner would recognise, the naive anchor is sound, the pilot comes after the freeze, the oracle's quality is checked in both price modes, and the cost re-scorings are registered. But the new heuristic class freezes two formula errors that make it weak by construction on the very SKUs the ranking rests on. First, no perishable can carry safety stock at any tuned value. Second, the (s,S) branch is capped at two days of demand for non-perishables. Each is a one-line fix now and a deviation after attempt 0. I will pass when B2 and B3 are fixed in the committed protocol, and M5 and M6 are answered in writing.
