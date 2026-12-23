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

## v1.5.3

Answers sim-engineer's v1.5.2 cross-check (ledger note seq 520), its spec decisions D-0099 and D-0100,
and its spec-edit report (seq 526; the protocol-line table in `G1-round3-spec.md`).
`git diff 9189e88 -- docs/RESEARCH_PROTOCOL.md` (v1.5.2) shows: 53 insertions(+), 25 deletions(-).

| Item | What changed | Where | Decision |
|---|---|---|---|
| S13's route and formula | S13 reads `static_profit[j]` (env_spec 14.3, D-0100): per SKU, the expected window profit at each allowed grid index, at true parameters with stock not limiting, depending only on the world. It is read from `naive`'s official test episodes in `tier1-v1`. `Γ_{i,w} = max_j static_profit_i[j] - static_profit_i[5]`, which matches seq 526 item 2. S13 adds no reader of the privileged channel and no run | 7.5 (S13); 2; 4.10's fourth limit; 16.1 | D-0100 (spec); D-0102 |
| `episodes.jsonl` (5.1) | A new "reference" row holds `static_profit`, written only in `naive`'s official episodes and null in every other run, so no tuning author sees a true-parameter quantity. The aggregate sentence gains its one exception. The validity row gains `order_clips_by_class` (clipped SKU-days and SKU-days per shelf-life class), which the clip rate reads | 5.1 | D-0102 |
| Candidate count | The protocol never stated the count or named the hurdle family. Its two mentions of 36 are the 36 train worlds. So no number changed. Where it cites 5.3's candidates (2, 3.5, the 16.1 row for 5.3, the register's calibration row), it cites D-0099 beside D-0093, without restating the count (D-0043). 4.10's "by construction" line now cites D-0099 | 2, 3.5, 4.10, 15, 16.1 | D-0099 (spec) |
| H*'s capacity-clip rate | A reported quantity: the share of SKU-days on which the capacity clip reduced H*'s order, by shelf-life class, from `order_clips_by_class`. T3.1 reports it for every version the pilot runs; the paper prints the kept version's rate beside the kept `m_Q`. It changes nothing | 4.10, 5.1, 10.1, 10.10 (T3.1), 15 | D-0101 |
| H*'s estimation days (seq 526's doubt 3) | A sold-out day, including one that opened with no sellable stock, is never a demand observation. If fewer than 7 valid days remain in the last `w`, the window widens to all `H` days. If still fewer than 7, `μ̂`, `σ̂` and the weekday factors keep their last values from at least 7 days, within the episode. Day 0's prehistory gives `H` (at least 14) in-stock days (env_spec 8, P04), so the fallback is never circular. This replaces v1.5.2's "all `w` days are used", which would have counted stocked-out days as zero demand | 4.10 | D-0102, superseding D-0101 |
| Estimation-fallback counts | The validity row of 5.1 gains `estimation_fallbacks_by_class`, recorded for `heuristic` only. For each shelf-life class it counts the SKU-days on which the window widened to `H`, and those on which the last estimate was carried forward. T3.1 reports them in the pilot, beside the clip rate. This is the report D-0102 promises | 4.10, 5.1, 10.1, 10.10 (T3.1) | D-0102 |
| Citations | Header decision list, the H2 prior, 4.10's opening line, S13's line, the two "as carried by" citations, and four register rows now cite D-0102 | header, 1, 4.10, 7.5, 15, 16.5 | none |

- The spec's §14.3 flags order clips as well as price clips, so the clip rate needs no new mechanic.
- With the hurdle form gone, zero-inflated demand is proportional to `λ`, so 4.10's "list is the
  static optimum by construction" holds again for slow movers.
- sim-engineer's table of protocol lines is checked line by line:
  - 297–299, 399, 2619 and 2706: D-0099 cited;
  - 1414–1417: S13's source and formula;
  - 1045–1054: the 5.1 fields and the exception;
  - 2699: covered by the separate 16.1 row for 14.3's `static_profit`, now used in 5.1 and 7.5.

  The optional citations at 1029 (D-0100) and 994 (D-0099) are made. The S13 register row already
  cited D-0100.

## v1.5.4

Answers sim-engineer's final cross-check of the pair at 68ef3f3 (ledger notes seq 530 and 531).
`git diff 68ef3f3 -- docs/RESEARCH_PROTOCOL.md` shows: 16 insertions(+), 5 deletions(-).

| # | Where | Change | Decision |
|---|---|---|---|
| 1 | 4.10, the weekday-factors row | Where `ω_{i,v}` is undefined (no estimation day on weekday `v`, or mean sales of 0), it keeps its last defined value within the episode, or is 1 if it has none. This is a missing default inside D-0102's carry-forward rule, so the row cites D-0102 and no new decision is filed | D-0102 (cited) |
| 2 | 4.10, before the formula table | H* runs only on worlds with `H >= 7`, so the carry-forward always has a starting estimate. Official worlds have `H >= 14` (env_spec P04); a small configuration with `H < 7` is not used for H* | D-0102 (cited) |
| 3a | 2, the D-0100 entry | It now names D-0100's sold-out clause, which H*'s estimation days and `pto`'s censoring read | none |
| 3b | 5.1, the aggregate sentence | There are now two exceptions: `static_profit`, and `estimation_fallbacks_by_class`, which also reads `θ.w` from the arm's configuration for that run | none |

Status v1.5.4. Nothing else changed.
