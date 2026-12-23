# Response to the G1 review, round 3: prof-or's findings (protocol v1.5.2)

Author: protocol-author. This answers `docs/reviews/gate-G1__prof-or__r3.md` (revise). The protocol
is now v1.5.2. It differs from v1.5.1, commit 2d8b7f2, the commit the other reviewers' passes name,
only by the edits below: `git diff 2d8b7f2 -- docs/RESEARCH_PROTOCOL.md` shows 51 lines added and 11
removed. It is uncommitted until the lead commits it.

- **Decision:** D-0098, superseding D-0097, covers B4 and M7.
- **No result numbers.** The arithmetic below uses assumed values, as prof-or's did.

## The changes

| Finding | What changed | Where |
|---|---|---|
| **B4** negative reorder point | **The reorder point now carries the lead-time protection:** `s_i = μ_L + (z(CR_i) + Δz[c]) · σ_L`.<br>**The order-up-to level is** `S_i = s_i + q_i`. For a perishable it is `max(s_i, min(s_i + q_i, m_cap · μ̂_i · (L_i + SL_i)))`, so the cap applies to `S` and never pushes it below `s`. `m_Q` = 0 gives `S = s`, pure base-stock.<br>`q_i` is unchanged: EOQ for non-perishables, `min(EOQ, μ̂ · SL)` for perishables, times `m_Q`. The order row is unchanged: `min(ceil((S - IP')/case_pack), Q_max)` when `IP' <= s` and `IP' < S` | 4.10, the formula table |
| B4, the arithmetic | New table, "Reordering before a stockout", on prof-or's assumed values (below) | 4.10 |
| **M7** size of the forgone static gain | **S13**, a secondary reference quantity. `Γ_{i,w}` is env_spec 5.2's "static gain over list" in money: best allowed grid price against list, using the true parameters, the free regime and stock not limiting. `SG(w,s) = Σ_i Γ_{i,w} / D(w,s)` on every test pair, reported as mean and range with S10's split. It is printed beside C2.1 with a fixed sentence, and says plainly that it is not an estimate of how much of C2.1 came from pricing. It reads no arm and decides nothing | 7.5 (S13), 4.10's fourth limit, 13.1 |
| **M8** attribution | The `W_i` row now says: "an outdating-adjusted inventory position, after the estimated-withdrawal idea of Broekmeulen and van Donselaar (2009). The formula is ours: nobody in the lab has read that paper's formulas". The stale "not yet in related_work" is gone | 4.10, the `W_i` row |
| m8 the stale D-0096 citations | The protocol's two now read "D-0096, as carried by D-0098" (4.10's static-price bullet and 16.5). The spec's line 525 is sim-engineer's | 4.10, 16.5 |
| Citations | The header's decision list, 4.10's opening line, the H2 prior and two register rows cite D-0098. There is a new register row for S13 | header, 1, 4.10, 15 |
| Status | v1.5.2 | header |

## Answers

**Q1 (B4).** After the fix, on the assumed values (attempt 0: `m_Q` = 1, `Δz` = 0; `g` = 0.25; order
fee 0.5, holding rate 0.25 and unit cost 2):

| SKU | `μ̂`, `σ̂`, `L`, `SL` | `μ_L`, `σ_L` | `s` | `q` | `S` | v1.5.1's `s` |
|---|---|---|---|---|---|---|
| non-perishable | 5, 3, 3, 0 | 20, 6.0 | 37.2 (`z` = 2.87) | 60.4 | 97.6 | -23.2 |
| 5-day perishable | 10, √10, 1, 5 | 20, 4.5 | 21.4 (`z` = 0.32) | 50 | 60 (cap) | -28.6 |

Both now reorder while the inventory position still exceeds expected lead-time demand, by their
safety stock (17.2 and 1.4 units).

**Q2 (M7).** Yes: S13, on every test pair in NS units, printed beside C2.1.

**Q3 (M8).** Reworded; nobody has read the paper. The formula is stated as the lab's own.

## Other places checked for s and S

- The only places in the protocol that define `s` or `S` are 4.10's formula table and its new
  arithmetic table.
- 4.10's earlier safety-stock table gives `z(CR)`, which now sits on `s`. Its sentence ("holds positive
  safety stock") stays true.
- The overstock trigger `IP_i > S_i + m_O · μ̂_i` now reads the larger `S`. Its meaning, stock above the
  order-up-to level, is unchanged.
- The m_cap row ("perishable cap on `S_i`") is correct as it stands.
- No other section derives `s` or `S`.
- The round-2 response's arithmetic (`S > μ_L` for 5- to 7-day items) is a record of round 2 and is
  not edited. Under v1.5.2 the same `z` values give `s > μ_L`.
