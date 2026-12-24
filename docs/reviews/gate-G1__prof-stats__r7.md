<!-- gate:G1 | reviewer: prof-stats | verdict: revise | 2026-12-24T04:19:10Z | S-0001 -->
## Evidence checked
- The package `docs/review_packages/G1.md`. Its last section, "Rounds 5 to 7", names commit 7d5ac99. I also read the lead's cover note `docs/review_responses/G1-round7-lead.md`, all of `docs/review_responses/G1-round6-protocol.md`, and my r6 report `docs/reviews/gate-G1__prof-stats__r6.md`.
- Commit identity. `git log 9536045..7d5ac99` on the two documents shows the one commit, 7d5ac99. Blob ids at 7d5ac99 and at HEAD (7ab16ad) are identical: protocol f7e792f3, env_spec ad8de61f. `git diff --quiet HEAD` on both documents is clean. The guard blocked `shasum`, so I rely on git blob identity, not on the sha256 values the package quotes.
- I read both diffs in full: `git diff 9536045 7d5ac99`, protocol and env_spec.
- Decisions read in full: D-0159, D-0160, D-0161 and D-0163.
- Sections read in the current text:
  - protocol 4.3 (890 to 990), 5.1 (preamble and the validity row), 7.3, 7.5 (S8, S9), 8.3, 8.6, 8.9, 3.5's "Nominal operating parameters" (619 to 630), 10.10 (T2.4, T2.6, T2.8, T3.4, T3.6), 11.1, 11.2, 13.1, 13.5 and 15;
  - env_spec 4 (A = 61, P = 12), 5.1 (the floor bullet), 5.2 step 3 (g_i = 1/b_hat_i), 6 (the grid and P47), 10 (the observation) and L20.
- `./h check`: 16 PASS, no FAIL (C4: 40 runs, C6: 0 freezes).
- `./h run list`: 40 runs, every one `worlds=-`, none official. That is the count I saw in round 6, so no run was added, and no simulated outcome or M5 statistic existed when D-0159 to D-0163 were decided.
- About the brief: the cover note points to the artefacts and lists known weaknesses. It neither asks for nor hints at a verdict.

## Findings
My round-6 B1 is resolved in substance, and M1, m1, m2 and m3 are resolved. The delta adds no hypothesis, test, alpha, seed list or arm: H2 is still primary, and H4 still has k = 9 at 0.025/9.

What I checked against B1:
- **Path 1 is closed.** 4.3 now puts data-dependent inputs outside `C` by rule: list price, unit cost, capacity, the histories and the calendar. I also checked `price_range`. It is data-dependent (P19, P20), and env_spec 14.3 keeps the free range under either regime, so it is correctly outside `C`.
- **Path 2 is closed.** The action-dependent constants (`C_run`) are no longer held. So the hold adds no seed-dependent term to H2's `T_k`. They are counted instead (`untrained_input_days`), with a registered report and a fixed sentence.
- **The shared-layout claim for stock ages holds.** I checked it against env_spec 4. Bins 30 to 59 can be non-zero at non-perishable positions on nominal worlds, and bin 60 is reached only by non-perishables. So no `on_hand` bin is fixed at every position, and none is in `C`.
- **The listed members are right.** Store terms sit at nominal in every world outside the shift family (3.5, 619 to 621), and every book lead time is 1 day (L20). So `pipeline`, `lead_time`, `order_fee`, `holding_rate` and `disposal_rate` are rule-fixed, as listed.
- **The reach of the hold is now a checked statement.** `held_input_days` exists, T3.6 requires it to be 0 on dev, and the remedy and the `tier1-v1` consequence are fixed in 4.3.

The new problem is one level down.

- [major] M1. **"Unshifted, unvaried world" decides which inputs are in `C` and when a fixed consequence fires beside C2.1. It is never defined, and S8 falls on the wrong side of the literal reading.**
  - The term is used six times: 4.3 at 900, 920 and 944; 7.5 at 1771 and 1786; and 10.10's T2.6 row. Neither the protocol nor env_spec, nor D-0159, defines it.
  - **What S8's episodes look like in the record.** S8 runs every frozen tier-1 arm "on `P_test` under the constrained regime, inside campaign `tier1-v1`" (7.5). In 5.1's record those episodes have `world_family` = test, `shift_family`/`shift_level` = null and `variant` = null. Only `pricing_regime` in the outcome block marks them. So by every identity field they are episodes on unshifted, unvaried test worlds.
  - **Consequence 1: the membership rule contradicts the membership list.** 4.3's condition requires an input to be fixed "on every observation ... of every unshifted, unvaried world (train, dev and test)". Read literally, `pricing_regime` (1 in S8) fails that condition and is not in `C`. Yet 4.3, 7.5 and 8.6 list it as a member. T2.6 and T3.4 are told to derive `C` "mechanically" from the rule. Derived literally, `pricing_regime` is left unheld, and S8 gets round 5's normaliser artefact back.
  - **Consequence 2: the fixed bug consequence fires by design.** Under the intended reading, `pricing_regime` is held at 0, so every PPO episode of S8 has `held_input_days` > 0, inside `tier1-v1`, on test worlds. 4.3 (944 to 953) then calls that a bug, puts the fixed "an input that the design fixes differed" sentence beside C2.1, and lists a deviation. That would happen by design, not by error.
  - **The untrained-input sentence has the same scoping gap.** It is triggered by "non-zero in `tier1-v1`", which includes S8. C2.1 is computed on `P_test` under the free regime only (259, 1659). Constrained-regime clipping also pushes PPO into states its training never produced, so pooling S8 episodes could make the sentence beside C2.1 describe episodes C2.1 does not use.
  - **What would resolve it.** One definition in 4.3, carried into D-0159's record by a ledger note or decision. "Unshifted, unvaried" means no shift level, no S9 variant and the free pricing regime. Both C2.1 sentences, and the `tier1-v1` share, are computed on C2.1's own episodes (`P_test`, free regime). S8's shares are reported with S8. This is a text change before the freeze. After the freeze it is a deviation.
- [minor] m1. **The order of the hold and the feature map is stated only by implication.** `C` is defined on inputs "after attempt 0's fixed feature map". But 4.3 and T3.4's row say the hold acts "on the raw value", and "raw" could be read as the raw observation field.
  - If the hold were applied before the map, an inventory-position feature would be built from the held, empty `pipeline`. 8.6's sentence "The policies also read stock on order through `<feature>`" would then be false, and the lean would not shrink.
  - Say "on the feature map's outputs, before any normaliser" in 4.3 and in T3.4's row.
- [minor] m2. **The untrained-input share should also be reported per training seed.** `C_run` is a property of each seed's policy, so a pooled share can hide one seed that carries most of it. Print the 10 per-seed values beside the pooled share where it goes beside C2.1, and in the appendix for each shift level. This is descriptive and moves no test.
- Checked and sound:
  - D-0161's double count (8.6). Its excluded set is fixed by the frozen layout and feature map before any test run, so it is not a post-hoc choice. It adds no test.
  - 7.3's extended few-seeds warning, which conditions on the 6 dev worlds.
  - env_spec 5.1's statement of which k each report uses, with T2.4's row: k_hat for selection and the holdout score, the floored k for every report of the simulator's demand, the floored item-stores' score under k_min, and the 5% counted under the selected specification.
  - 8.9's side-by-side rows with "not decided, nothing changes".
  - D-0160's unsigned margin sentences. I checked the Lerner reading against env_spec 5.2 step 3 (g_i = 1/b_hat_i). D-0160 quotes the margin run's g_hi row from its `result.json`, and that run is registered (R-20261224-034930-1bd26a), so this is not a hand-typed result.

## Questions
1. M1: where is "unshifted, unvaried world" defined? If nowhere, will 4.3 define it to exclude the constrained regime, so that `pricing_regime` is in `C` by the rule itself and not only by the list?
2. M1: are 4.3's two fixed sentences beside C2.1, and the reported `tier1-v1` share, computed on C2.1's episodes only (`P_test`, free regime), with S8's counts reported under S8?
3. m1: does the hold act on the feature map's outputs, so that a built inventory position reads the true `pipeline`?

## Verdict
revise. The structural held set clears both paths of my round-6 B1. Data-dependent inputs are outside `C` by rule. Action-dependent constants are counted, not held, so H2 carries no seed-dependent handicap from the hold. The hold's reach is now a registered check with a fixed remedy. My round-6 M1 and minors are fixed in the text. The commit is clean, and no world-loading or official run exists. One gap remains (M1). The term that decides both what `C` contains and when a fixed consequence goes beside the primary comparison is undefined. Read literally, it removes `pricing_regime` from `C`, and it makes S8's PPO episodes in `tier1-v1` trigger the "bug" sentence and a deviation beside C2.1 by design. It is a one-sentence fix now and a deviation after the freeze, so I will not sign 7d5ac99 with it open. I will pass when 4.3 defines the term (or the answer shows where it is already defined) and scopes the C2.1 sentences to C2.1's episodes, with nothing else changed. m1 and m2 are at the author's discretion.
