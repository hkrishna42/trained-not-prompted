<!-- gate:G1 | reviewer: prof-or | verdict: pass | 2026-12-24T04:55:35Z | S-0001 -->
## Evidence checked
- **Read:**
  - docs/review_packages/G1.md, section "Rounds 5 to 9" (lines 223 on): protocol v1.6.3 and env_spec 1.3.5 at commit 0584c85;
  - docs/review_responses/G1-round9-lead.md;
  - docs/review_responses/G1-round8-protocol.md in full;
  - my round-8 report, docs/reviews/gate-G1__prof-or__r8.md;
  - D-0170 in full.
- **The diff:** `git diff b63b727 0584c85 -- docs/RESEARCH_PROTOCOL.md`. numstat 110 added and 47 removed, which matches the package. I read every changed hunk: header and changelog, 4.3, 5.1's preamble and validity row, 7.5's S8 bullet, 8.6, 10.10's rows for T2.6, T2.8 and T3.4, 11.2, 13.1, 13.5's two tails, the section-15 row and the 16.1 row.
- **Identity:** `git diff --numstat 0584c85 HEAD` and `git diff --numstat` (working tree), both run on the protocol and env_spec, are empty (HEAD 2916031). The uncommitted files are the ledger, the session logs and status.html.
- **`./h check`:** 16 PASS, no FAIL. C1: 874 events, chain intact. C2: 170 decisions. C3: 83 reviews. C4: 47 runs, outputs unchanged.
- **I checked the listed structural scales (4.3, lines 1001 to 1012) against env_spec:**
  - `price_range` index 7: section 6's price index is {0, ..., 7}, the 8 levels of P06's grid, so dividing by 7 maps the index onto [0, 1]. Correct.
  - `shelf_life` 30: P36's range has an upper end of 14 to 30, and env_spec line 316 says the longest book shelf life is 30. Book shelf life is the same item in every world (P37), and no shift or variant moves the book value (section 12, 12.1). Correct.
  - `day_of_year` 366: section 10 gives the values 1 to 366. Correct.
  - Unit counts by `capacity`: section 8 step 6 computes cap_i from the world's own prehistory, and the section-12 table says the demand-level shift is visible through "the stock and capacity computed from it". So 8.6's new clause (line 2368), that at the demand-level levels the scale is the shifted world's capacity, is what env_spec does.
  - Currency by `list_price`: the only store-level currency field is `order_fee`. It is at P32's default in every unshifted, unvaried world, so it is in `C` and held, never in `C_run`. So a per-SKU list price is defined for every currency field that can reach `C_run` (`list_price` and `unit_cost`).
  - Rates and indicators by 1: `holding_rate` and `disposal_rate` are in `C` by the same argument; `cal_events`, `cal_snap`, `soldout_hist`, `weekday`, `category` and `pricing_regime` are indicators or one-hots; `price_hist` is a multiplier. `lead_time` is book 1 everywhere (L20), so it is in `C`. So every field in env_spec 10's table either has a listed scale or cannot enter `C_run`.
- **The S8 check (line 1035):** under the constrained regime `pricing_regime` is 1 on every day, against a fixed value of 0, so `held_input_days` equals `days_run` (180). Anything less means the regime did not reach the held input. The rule is correct.
- **n1 (line 963):** the hold now covers every feature-map output in `C`, `pipeline` passed through or a feature built only from fixed fields (total stock on order). An inventory position, which also reads `on_hand`, is not held. This agrees with the feature rule at line 928 and with L20's "unless its designer builds an inventory position" argument. T3.4's test row now says the same.
- **n2, n3, n4:** "training seeds 100 to 109" at lines 1059 and 1064 and in 8.6; the scope sentence (line 941) reads "every use of the term in this protocol and in env_spec"; T2.6's row and 16.1's row cite env_spec 6 (P47), and 16.1's also cites env_spec 8.
- **Outside the signed documents:** the commit range b63b727..0584c85 also changes `analysis/margin_band_estimate.py` (commit 2039596, a `with open` refactor, "output unchanged"). The margin run R-20261224-034930-1bd26a recorded commit febda4b, and C4 passes.
- **Not checked:**
  - The sha256 values. The guard blocks `shasum` for board members, so I relied on git for content identity.
  - The other reviewers' round-9 reports. I have not read them.

## Findings
- [minor] **My round-8 minors are closed.**
  - n1 (line 963): the wording now follows the rule at line 928.
  - n2: the response confirms that the seeds are the training seeds, and the text now says so.
  - n3 (line 941) and n4 (the T2.6 and 16.1 rows) are fixed.
  - Both of my round-8 questions are answered in writing (G1-round8-protocol.md, "prof-or (pass): minors").
- [minor] **The structural scales are right for the store, and they add information to no arm.**
  - Each scale is a design constant (7, 30, 366, 1) or a field the policy already observes in that world (capacity, list price).
  - Capacity is a function of the visible prehistory (env_spec 8 step 6). It bounds on-hand and sales through the inventory-position cap (section 3, step 4), so a unit-count move enters at about one unit of scale at most.
  - The capacity is the world's own, so at the demand-level levels the scale moves with the level. That is the sensible direction for an operations reader: an extra 10 units means less in a store that sells twice as much.
- [minor] **The dev-checkpoint evaluator (D-0170 (a)) is sound for the questions I own.**
  - At checkpoint k it uses only training observations up to k, so no checkpoint reads the future.
  - The last checkpoint is the frozen arm, so the flatness curve, the pilot's attempt-0 score and the tuning scores come from one rule.
  - The evaluator changes nothing in any baseline, the oracle, the cost terms or the order of events.
- [minor] **`clip_input_days` beside C2.1 may fire on routine clipping, not only on new values.**
  - Take a normaliser that divides by a running spread and a clip of 10 (Stable-Baselines3's `VecNormalize` default). A calendar indicator that is on about one day a year has a spread near 0.05, so on its event days it sits at the clip in training as well as at test. Those event days are exactly where a store manager builds stock before a holiday.
  - The C2.1 sentence (line 1066) would then say that "the policies' response rests on a clipped input" on days when the policies were trained on that same clipped value.
  - The dev share, reported beside it (line 1062), is the in-distribution reference that tells new clipping from routine clipping. Printing the dev share inside or beside that sentence would let a reader make the comparison without the appendix.
  - This over-discloses; it biases no comparison. It is the author's call.
- [minor] **"After the normaliser" is ambiguous for an input in `C_run`.** An input in `C_run` enters by the substitution and bypasses the normaliser's clip (line 1011), so it should never count in `clip_input_days`. T3.4's constructed-episode test could pin that case.
- [minor] **The package's "only diff" holds for the signed documents only.** The same commit range also edits `analysis/margin_band_estimate.py` after its cited run (run commit febda4b, edit 2039596). The edit is a file-handle refactor that cannot change the output, and the run records its own commit, so provenance is intact. A reader who reruns the script at the signed commit runs a file that differs by two lines from the one the run used. Saying so in the package costs one line.
- [minor] **No change to the store, the costs, the baselines, the bounds or censoring.**
  - The diff leaves alone: the order of events, every cost parameter and its range, H*'s and `pto`'s definitions, the oracle's information and its brute-force checks, the observation's contents, and 13.5's margin sets.
  - 13.5's tails are reworded (adv r8 m4). They still state no direction, which agrees with my round-6 arithmetic on the Lerner tie.
  - The required clip constrains how attempt 0 is built, not what it sees. Clipping a normalised input is standard practice and gives no arm extra information.
  - So the bound argument and the censoring parity I accepted in earlier rounds still hold.
- [minor] **On the brief.** The package now calls 0584c85 "the commit under review" and says Hari signs only once all five reviewers pass. The cover note's known-weaknesses list points me to places to look. Neither presumes a verdict or stands in for the evidence. I judged from the diff, env_spec and D-0170.

## Questions
1. (clip sentence) Will the C2.1 clip-input sentence carry the dev evaluations' clip-input share, so that a reader can tell clipping new at test from clipping that training also saw? A yes or no in the next response file is enough. This does not block the gate.
2. (`C_run` and the clip) Confirm that an input in `C_run`, which enters by the substitution, is never counted in `clip_input_days`, and that T3.4's constructed-episode test covers this case. A one-line answer, carried into T3.4's brief, is enough.

## Verdict
pass. The round-9 diff stays inside 4.3 and the places that cite it. It closes my four round-8 minors and answers both of my questions. I checked every structural scale it lists against env_spec: the price-index scale of 7 matches the 8-level grid, 30 is P36's top, 366 is `day_of_year`'s range, and capacity and list price are fields the policy already observes, with capacity computed from the world's own prehistory and therefore moving with the demand-level shift, as 8.6 now says. The dev-checkpoint evaluator reads no future observation. `clip_input_days` is a disclosure that adds information to no arm. Nothing in the diff touches the order of events, the costs and their ranges, H*, `pto`, the oracle's bound or censoring parity. My two new items are wording and reporting minors. I would put my name to protocol v1.6.3 with env_spec 1.3.5 at commit 0584c85 on the questions I own.
