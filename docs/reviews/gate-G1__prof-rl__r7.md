<!-- gate:G1 | reviewer: prof-rl | verdict: pass | 2026-12-24T04:21:34Z | S-0001 -->
## Evidence checked
- The brief names the package, my r6 report, the round-6 answers and the lead's round-7 cover note, and nothing else. The cover note lists known weaknesses (the redesign, the feature-map condition, the unsigned margin sentences, duties placed in existing rows) and does not argue for a verdict. I judged from the documents and the code.
- Commit identity: `git diff --stat 7d5ac99 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is empty, so the documents under review are those at 7d5ac99, the commit the package's last section names. I did not recompute the sha256 values (the guard does not allow board members to hash); I verified the commit only.
- Read in full: `git diff 9536045 7d5ac99 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` (protocol 4.3 held-input rule, 5.1 fields, 7.3, 7.5 S8/S9, 8.3, 8.6, 8.9, 10.10 rows T2.4/T2.6/T2.8/T3.4/T3.6, 11.1, 11.2, 13.1, 13.5, 15, 16.1; env_spec 5.1 and L20).
- D-0159 read in full, including options (a) to (g) and its wrong-if.
- docs/review_responses/G1-round6-protocol.md (all of it) and G1-round7-lead.md.
- Ground truth for the membership of `C`:
  - env_spec 10 (lines 1000-1048): `order_fee`, `holding_rate`, `disposal_rate`, `pricing_regime` are store-level 1-vectors; `lead_time`, `case_pack`, `shelf_life`, `price_range`, `list_price`, `on_hand` (N x A), `pipeline` (N x P) are per SKU.
  - env_spec 4 (lines 316-325): A = 61, bins 0..59 one age each, bin 60 "60 or older", reached only by non-perishables. So under any action sequence a non-perishable can fill every bin, and no `on_hand` bin is rule-fixed under the shared layout. That is the cover note's "age bins that hold stock" case, and the rule leaves them unheld, as it should.
  - env_spec line 1903 and protocol 3.5 (lines 619-621): no world randomises operating parameters, so P31/P32 (0.25), P45 (0) and P38 (1 day) are rule-fixed in every unshifted world. `list_price` is per store-window (data-dependent), `price_range` is chain-wide but varies across SKUs (L2), so neither enters `C` under the shared layout. That is the cover note's list-price case.
  - `src/storegym/env.py:34-87`: the observation dict matches env_spec 10, with each store term a raw 1-vector.
  - Protocol 4.1 line 705 and T3.4's acceptance (`./h task show T3.4`) register the shared per-SKU policy.
- `ls agents experiments`: neither exists, so no PPO code and no runner on main. D-0164 and D-0165 (T2.8, uncommitted) already name `held_input_days` and `untrained_input_days`.
- `./h check`: C0 to C15 all PASS. `./h run list --kind official`: empty, exit 0. The test seal is intact.
- `uv run pytest -q`: 217 passed, 53 failed. The same 53 as in r6: subprocess `ModuleNotFoundError` for `storegym` in my un-synced invocation (the locked, registered path rebuilds the package; the guard refused `uv run --locked`), plus tests/runner's 13, which fail because `experiments.evaluate` does not exist until T2.8 lands. This is not a G1 document issue, and I record it only so nobody reads it as a test result.

## Findings
- r6 blocking, cleared.
  - (a) `C` is defined after any fixed feature map and before any normaliser, and the hold acts on the un-normalised value (4.3). So `holding_rate`, `order_fee`, `lead_time` and the zeros are held exactly, and S9 cannot send them to the clip.
  - (b) The freeze check is two-sided against the rule's `C` for the frozen layout and feature map. The per-position half is handled by the layout clause.
  - (c) A mismatch, or a held-input day on any dev evaluation, is a recorded bug fix with the final seeds retrained before any test run, and the count is reported. This is written now (4.3; 10.10 T3.6).
  - The structural definition is stronger than what I asked for: it is a no-op on every unshifted world by construction, the same for every seed, and never blanks stock or a price.
- r6 major, answered.
  - `held_input_days` and `untrained_input_days` are 5.1 fields, built by T2.8 and T3.4 and checked at T3.6.
  - They are reported for dev, `tier1-v1`, each shift level and S9, with fixed sentences beside C2.1.
  - The dev-score wrong-if of D-0152 is replaced by `held_input_days` = 0 on dev. That argument is correct: identical network inputs give identical deterministic actions.
- [minor] **The 8.3, 8.6 and H4 condition reads the wrong record.** H4 (line ~452), 8.3 and 8.6 key the "stock on order through a feature" condition to "T3.4's record" of attempt 0's feature map. But 4.3 (line 960) lets a kept tuning attempt change the feature map or the layout. Dev worlds cannot see the difference (an inventory-position feature equals on-hand at nominal), so a kept attempt could add or drop one by noise. The record that selects 8.6's sentence should be the frozen configuration's, taken at T3.6, with T3.4's as attempt 0's. This is one clause.
- [minor] **"The hold acts on the raw value" is ambiguous** (4.3 and the T3.4 row). The intent, from 4.3's feature bullet and H4, is that the hold sits after the feature map, on its un-normalised outputs. Read literally, "raw" could put it on the observation, which would zero `pipeline` before an inventory position is built from it. T3.4's unit tests should pin the order: a feature built from `pipeline` sees the unheld value, and a passed-through `pipeline` is held.
- [minor] **`C_run` will contain seed-common, data-dependent members.**
  - Example: a `cal_events` column with no event in any train window's lookahead. It is constant over all 36 train worlds for every seed, and can move at nominal test, so inside H2.
  - It is counted and disclosed, which I accept. But its rationale differs from the seed-dependent members' rationale.
  - The C2.1 sentence's `<inputs>` should separate members common to all ten seeds from seed-specific ones.
  - 4.3 should state that `C_run` is pooled across positions under the shared layout, as it states for `C`.
- [minor] With a running normaliser, an input in `C_run` that moves goes to the clip. That is the frozen arm's real behaviour and is now measured. A reader will need T3.4's record of the normaliser's epsilon and clip to interpret `untrained_input_days`, so that record should be cited where the share is printed.
- No finding on the brief: it points to the artefacts and does not summarise in their place.

## Questions
1. When T3.6 freezes PPO, does it re-record whether any input that is not held carries stock on order, for the frozen feature map? And is that record, not T3.4's, the one 8.6 reads? (A written answer at T3.6 suffices. This does not block G1.)
2. Will T3.4's tests include the ordering case in the second minor (a feature map built from `pipeline`, with a held passthrough)?

## Verdict
pass. Every point of my round-6 blocking finding is met in the text at 7d5ac99:
- the held set is fixed by the spec's rules after the feature map and before the normaliser, so the non-zero store terms are held exactly;
- the freeze check is two-sided;
- a mismatch has a fixed remedy (retrain before any test run, count reported), written before the freeze.

My round-6 major is answered with two per-episode counts, owners in 10.10, and fixed reporting places and sentences. I checked membership against env_spec 4 and 10 and the code: the rule holds `pipeline`, `lead_time` and the four store terms, and correctly leaves stock-holding age bins, list prices and price ranges unheld under the registered shared layout. So it cannot touch tuning, the pilot, H1 or H2. The remaining items are minors for T3.4 and T3.6 to settle in their records. The seal is intact, `./h check` is clean, and no official run exists. I would put my name to this protocol pair as a pre-registration on the RL side.
