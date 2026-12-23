<!-- gate:G1 | reviewer: prof-or | verdict: revise | 2026-12-23T05:21:35Z | S-0001 -->
## Evidence checked
- The round-3 section of the package (`docs/review_packages/G1.md`, b0615fe), `docs/review_responses/G1-round2-protocol.md` (prof-or section; v1.5.1 Y1, Y2 and the precision note) and `G1-round2-spec.md` (M6 row). D-0097 read in full.
- `docs/RESEARCH_PROTOCOL.md` at 2d8b7f2 (v1.5.1), section 4.10, every formula row, the safety-stock table and the theta table. `git diff 2d8b7f2 HEAD` on the protocol and spec is empty.
- `docs/env_spec.md` at 9d48d23, section 5.2, lines 520 to 527 (the new "Parity" bullet).
- `docs/related_work.md` at 945e057, line 163 (broekmeulen2009perishablebatch: "Not read ... I have not checked that attribution").
- `./h check`: 15 PASS, no FAIL.
- Arithmetic I redid, on the protocol's assumed values (d = 0, r = 0.25):
  - CR = g / (g + (1-g)/SL + r(1-g)/365) is 0.624 at g = 0.25 and SL = 5, so z = +0.32; and 0.803 at g = 0.45 and SL = 5, so z = +0.85;
  - at SL = 1 and g = 0.25, z = -0.67;
  - the 4.10 table is right.
- W_i: under FIFO with deterministic demand, the cumulative outdating through day k is max over j <= k of (E(j) - mu j)+. So W_i over k = 1..min(L+1, SL) is the right outdating projection.

## Findings
**Round-2 findings: closed.**
- **B2, closed.** The critical ratio now depends on shelf life, and Δz is additive in -2 to +2. A 5- to 7-day perishable holds positive safety stock at attempt 0, and any SKU with CR above about 0.02 can reach it under tuning.
- **B3's cap, closed.** The shelf-life cap on q now applies to perishables only.
- **M5, closed in substance.** The W_i row is a correct FIFO outdating projection, and it needs no action. The citation wording is the separate point M8 below.
- **M6, closed.** Spec 5.2's "Parity" bullet now matches 4.10: list plus a shared offset, with stock-triggered markdowns.
- **m5 and m6, closed.** Orders round up (ceil), and the low bias of mu_hat is stated as a limit. The Q_max cap (D-0097) is correct, since an order above Q_max is an invalid action.

**New in v1.5.1. I missed this in round 2: it was already in v1.4's formulas, and fixing the cap exposed it.**
- [blocking] **B4. H*'s reorder point lies a full reorder quantity below lead-time protection, so at attempt 0 most SKUs never re-order.**
  - 4.10 sets S_i = mu_L + (z + Δz) sigma_L and s_i = S_i - q_i. It orders only when IP'_i <= s_i.
  - In an (s,S) or (s,Q) policy the reorder point carries the protection: s = mu_L + z sigma_L, and S = s + q. Here the protection sits on S, and s lies q below it.
  - IP'_i is never negative: IP' = on_hand + pipeline - W, and W <= on_hand. So whenever q_i > S_i, s_i is negative, and the SKU never re-orders once its day-0 stock is gone. Where 0 <= s_i < q_i - z sigma_L, it re-orders only after a stockout of about (q - z sigma_L) / mu days in every cycle.
  - Arithmetic on assumed values, not results, at attempt 0 (m_Q = 1, Δz = 0):
    - Non-perishable: mu = 5, lead time 3, sigma about 3. Then mu_L = 20, z(0.998) sigma_L = 2.9 x 6 = 17, so S = 37. EOQ (order fee 0.5, holding 0.25 on a unit cost of 2) is about 60. So s = -23, and the SKU never re-orders.
    - Perishable: shelf life 5, lead time 1. S is about 2 mu + 0.32 sigma_L, and q = min(EOQ, 5 mu) = 5 mu. So s < 0, and again it never re-orders.
  - Tuning can escape by driving m_Q towards 0, which is pure base-stock. But then no value of theta gives both a batch larger than the safety stock and lead-time protection, which is what the (s,S) branch is for.
  - So the frozen class cannot express the textbook policy it names. Attempt 0, which the protocol fixes now, starts 30 attempts from a store that stops ordering.
  - What closes it: s_i = mu_L + (z(CR_i) + Δz[c]) sigma_L and S_i = s_i + q_i, with the perishable cap on S_i. Equivalently, keep S_i's formula as the reorder point and order up to it plus q_i. Show by arithmetic on the same assumed values that attempt 0 then re-orders before stock-out for both examples above.
- [major] **M7. The fourth limit (no static per-SKU price learning) is acceptable only if its size is printed beside H2.**
  - The argument is sound. No observed field at day 0 identifies a world's elasticity draw. Finding it needs price experimentation, which a store's heuristic does not do, and `pto` and `ppo` may learn it. So it is a property of the class, not sandbagging.
  - But the spec puts that static gain at "a few per cent" of profit at typical draws (up to about 9 to 14% at the truncation limits, env_spec 5.2's table). As a share of D, that can exceed delta = 0.05. So part of a C2.1 difference could be exactly this gain.
  - What closes it: register, as a reported quantity, the static-price gain on each test pair in NS units. It is computable from the true draws without any arm (as T2.4's corner check already computes it in profit). Print it beside C2.1 and in the fourth limit's sentence, so the reader can see how much of any H2 difference it could explain.
- [major] **M8. The W_i formula is attributed to a paper nobody has read.**
  - 4.10's W_i row says "This is the estimated-withdrawal ordering rule (Broekmeulen and van Donselaar 2009 ...)".
  - Neither I nor the scout has read that paper's formulas. My r1 and r2 said so, and related_work line 163 says "I have not checked that attribution".
  - The formula is the lab's own FIFO projection. Reword to "an outdating-adjusted inventory position, after the estimated-withdrawal idea of Broekmeulen and van Donselaar (2009); the formula is ours", or verify it from the full text.
  - The same row also still says "not yet in related_work", which 945e057 has made stale.
- [minor] m8. **The stale D-0096 citations.** The three D-0096 citations the package lists (spec 5.2 line 525, protocol 4.10 line 977, 16.5 line 2696) are accurate in content. Fix them with the above.

## Questions
1. (B4) What are s_i and S_i after the fix? Show by arithmetic on assumed values that at attempt 0 a non-perishable with EOQ above its lead-time demand, and a 5-day perishable, both re-order before stocking out.
2. (M7) Will the static-price gain on each test pair, in NS units, be registered and printed beside C2.1?
3. (M8) Will 4.10 reword the attribution, or will someone read the 2009 paper?

## Verdict
revise. B2, the cap part of B3, M5 and M6 are fixed correctly, and I checked the arithmetic. But in the committed class the reorder point sits a full reorder quantity below lead-time protection. With m_Q = 1 at attempt 0, the reorder point goes negative wherever the batch exceeds the order-up-to level, and those SKUs never re-order once their opening stock is gone. A heuristic frozen like this cannot be H2's comparator. The fix is one line. I should have caught it in round 2, since the same formula was there. I will pass when B4 is fixed in the committed protocol, with the arithmetic shown, and M7 and M8 are answered in writing.
