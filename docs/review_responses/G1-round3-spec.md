# G1 round 3: env spec edits (sim-engineer)

This file answers the coordinator's go-ahead on ledger seq 520, sent before G1 round 4.

- **Base.** `docs/env_spec.md` at 9d48d23, sha256 `e3cf35c29569a06b4bb2d14cd2a5f62cd7fab9887868fc449c36b89d612c6100`.
- **Checked against.** Protocol v1.5.2 at 9189e88, sha256 `9891ee47b8319387e1892efa06ede7f098c8a48a8d0e39fd545bb60c17b88a43`.
- **Result.** `docs/env_spec.md`, uncommitted, sha256 `2626e6214ade47c57e071f8cca0494800f41f3de46c6cd51abf4ed09f1ed795d`.

These edits void the spec's standing passes; the coordinator accepted that. Nothing else in the spec
changed. The protocol was not touched.

## Decisions

| Decision | What it changes |
|---|---|
| D-0099 (supersedes D-0093 in that part only) | The hurdle form leaves 5.3's candidate set, which drops from 36 to 24 specifications. Everything else in D-0093 stands |
| D-0100 | 14.3's `static_profit` field for protocol S13. The sold-out flag is 1 on a day that opens with no sellable stock |

**Why drop the hurdle rather than reparameterise it.** A hurdle parameterised by its overall mean
cannot work while its zero share is fixed. A positive count is at least 1, so the mean is at least
1 - pi. Any lambda(p) below that has no solution, and a slow mover reaches it after a modest price
rise. Letting price enter the zero share as well would add a second price-response parameter. Neither
the source rule nor the Lerner tie covers such a parameter. The zero-inflated NB keeps E[D] =
(1 - pi) lambda, proportional to lambda, and it already covers excess zeros.

## Every edit (line numbers in the new spec)

| # | Lines | Section | Edit | Item |
|---|---|---|---|---|
| E1 | 17-25 | header | G1 round 1 now names its commit, 2031a4e. Added a line for the v1.4, round-2 and v1.5 edits (9d48d23, its sha256 and their response files), and one for this version: this file, D-0099 and D-0100 | 1-3 |
| E2 | 61-63 | decision table | The D-0093 row reads "36, now 24 by D-0099". Rows added for D-0099 and D-0100 | 1, 2 |
| E3 | 238-246 | 5.1, count family | NB or the zero-inflated form, "between the two", with the ZINB mean (1 - pi) lambda. Both means are proportional to lambda. A bullet says why the hurdle is excluded, with hand-checkable arithmetic on assumed values: at k = 1 the mean given a sale is 1 + lambda, and 0.45 x 1.48 / (0.25 x 2) = 1.33 | 1 |
| E4 | 303 | 5.2 step 0 | "the other 35 candidates" becomes "the other 23" | 1 |
| E5 | 406-407 | 5.2, "What it gives" | Adds that the tie needs a mean proportional to lambda, which both candidates have | 1 |
| E6 | 556 | 5.3 heading | Cites D-0099 beside D-0093 | 1 |
| E7 | 561 | 5.3 preamble | "the 36 candidates" becomes "the 24 candidates" | 1 |
| E8 | 599-600 | 5.3 item 4 | The count family is NB or ZINB; the hurdle is not a candidate | 1 |
| E9 | 605 | 5.3 item 4 | "That is 24 specifications" | 1 |
| E10 | 617 | 5.3 item 6 | "all 24 scores" | 1 |
| E11 | 1314 | 15.1, P18 | "only if section 5.3 selects the zero-inflated form (D-0099)" | 1 |
| E12 | 1134-1147 | 14.3 | New per-SKU, once-per-episode field `static_profit[j]`, its formula, null outside [lo, hi], free-regime range, no inventory costs, and Gamma = max entry minus the entry at index 5. It is computed at reset and depends on the world alone. It **adds no reader of the privileged channel and no run**, and S13 reads it from naive's official test-world episodes | 2 |
| E13 | 1430-1432 | 16, item 7 | The Lerner test holds under both families, is read from `static_profit`, and is checked against a brute-force mean | 1, 2 |
| E14 | 855 | 10, `soldout_hist` | Defined as "sales equalled the sellable on-hand", including a day that opened with no sellable stock after arrivals | 3 |
| E15 | 861 | 10, prose | The flag and `stockout_sku_days` can also differ on a day with no stock and no demand | 3 |
| E16 | 1098-1099 | 14.2, rules text | The wrapper states the zero-stock case too, so language models get the same information as the array (parity) | 3 |
| E17 | 1417-1418 | 16, item 2 | A test pins the sold-out flag, including at zero opening stock | 3 |

Counted and listed candidates, all rechecked: 5.1, 5.2 step 0, 5.3 preamble and items 4 and 6, the
decision table and P18. Every "hurdle" left in the spec is in E3 or E8, and says it is excluded. The
parameter count (48 = DATA 14, CITED 0, ASSUMPTION 34) is unchanged: P18 stays DATA and is conditional.

## Protocol lines that must change to match (v1.5.2 at 9189e88; protocol-author)

| Line | Now | Needed |
|---|---|---|
| 297-299 | D-0093 "covers ... the calibration rules of env_spec 5.3" | Add D-0099: the candidate set without the hurdle form, superseding D-0093 in that part |
| 399 | "5.3 fixes all of these ... (D-0093; prof-stats G1 M3)" | "(D-0093, D-0099; ...)" |
| 1414-1417 | Gamma is env_spec 5.2's static gain over list in money, from true parameters | Name the source: env_spec 14.3's `static_profit` in naive's official test-world episodes, Gamma = max_j static_profit[j] - static_profit[5] (D-0100) |
| 1045-1054 | The `episodes.jsonl` fields are binding, and each is an aggregate | Carry `static_profit` per SKU, or Gamma per SKU, so S13 can read it. This is a per-SKU field, not an aggregate, so the sentence at 1045 needs an exception |
| 2619 | Calibration rules row: D-0093, D-0089 | Add D-0099 |
| 2699 | 16.1: "section 7 and 14.3 ... the episode totals (D-0046) \| 5.1" | Add 14.3's `static_profit` (D-0100), used in 5.1 and 7.5 |
| 2706 | 16.1: "section 5.3 ... candidates and criterion ... (D-0093)" | "(D-0093, D-0099)" |

Optional: line 1029 ("S13 (7.5) computes it ... from the true parameters") and line 2606 (the changes
row for S13) could cite D-0100. Line 994 ("list is each SKU's static optimum at the point estimate by
construction") is accurate again and could cite D-0099.

**No protocol change is needed for the sold-out clause.** The protocol's consumers already treat a
sold-out day as censored, so the clause matches them: 888 (`pto`), 921 and 1022 (H*'s estimation days)
and 1911 (the language-model message).

## Checks

- Re-read the full diff of `docs/env_spec.md` against 9d48d23 (`git diff`).
- Grepped the spec for "36", "35", "hurdle", "zero-inflated", "among the three", "static_profit",
  "D-0099" and "D-0100". Every hit is intended.
- E3's arithmetic can be checked by hand. At k = 1, NB(lambda) truncated at 0 has mean 1 + lambda.
  1.2^-4 = 0.482, so the 1.20 price earns 0.45 x 1.482 against 0.25 x 2 at list.
