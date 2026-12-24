# Research protocol (pre-registration)

**Status: v1.6.5, candidate for G1.** Written by protocol-author in T1.5 from draft v0, on 23 December
2026 (UTC). v1.5.4 (commit 0aebf89, sha256 `cec5dff0…77522558`) is the version G1 round 4 reviewed;
v1.5.5 (commit 6f3d3e4, sha256 `99fbc5d6…6e63e943`) the one prof-or's T1.10 round 1 reviewed;
v1.5.6 (commit 2b2f130, sha256 `9424b0d7…ab08657e`) the one its round 2 reviewed; v1.5.7 (commit
7227984, sha256 `793705ec…26335a40`) the one it passed in round 3; v1.5.8 (commit 87ba328, sha256
`35874cd9…405f1e65`) the base of v1.5.9; v1.5.9 (commit 69ec3d9, sha256 `f9691604…53edddff`) the one
G1 round 5 reviewed, and the base of v1.6.0; v1.6.0 (commit c91e845, unchanged at 9536045, sha256
`3579f6de…a631e816`) the one G1 round 6 reviewed, and the base of v1.6.1; v1.6.1 (commit 7d5ac99,
sha256 `65fae542…2dff6ab9`) the one G1 round 7 reviewed, and the base of v1.6.2; v1.6.2 (commit
b63b727, sha256 `c3723c2e…24da93f2`) the one G1 round 8 reviewed, and the base of v1.6.3; v1.6.3
(commit 0584c85, sha256 `7cb59764…8b2f0ff8`) the one G1 round 9 reviewed, and the base of v1.6.4;
v1.6.4 (commit 2ba498c, sha256 `5c9084db…01223773`) the one G1 round 10 reviewed, and the base of
v1.6.5.

- Revised after T1.5's review rounds 1 and 2 (`docs/review_responses/T1.5-round1.md` and
  `T1.5-round2.md`).
- Reconciled with the T1.7 decisions and env_spec round 5
  (`docs/review_responses/T1.5-reconciliation.md`).
- Revised after G1 round 1 (`docs/review_responses/G1-round1-protocol.md`), including the heuristic
  arm's class H* (4.10), from literature-scout's survey for prof-advisor G1 B1.
- Revised after G1 round 2 (`docs/review_responses/G1-round2-protocol.md`): H*'s formulas, PPO's
  attempt-0 hash rule, and the wording items. This is the version the board reviews in round 3.
- Revised by T1.10 as v1.5.5, after prof-or's T2.5 round-1 review
  (`docs/review_responses/T2.5-round1.md`, D-0112): every assumption range run or not run (13.1),
  lead time's reason and envelope (8.1, 8.2), the store realism checks (10.1, 13.5), the case-pack
  share check in four cells (10.10). The changelog below lists every edit.
- Revised by T1.10 round 2 as v1.5.6, after prof-or's T1.10 round-1 review
  (`docs/review_responses/T1.10-round1.md`): calibration-envelope labels per class (8.2, 8.6), the
  gross-profit search ordered before T2.4 (10.1, 10.10), and the 4.10 example's lead time.
- Revised by T1.10 round 3 as v1.5.7, after prof-or's T1.10 round-2 review
  (`docs/review_responses/T1.10-round2.md`): the envelope label for a class whose range has separate
  endpoints, with the unit-cost and shelf-life labels (8.2), and P38's CITED label (8.2, 13.1).
- v1.5.8, after prof-or's T1.10 round-3 minors (`docs/review_responses/T1.10-round3.md`): the
  envelope's ranges are closed (8.2); D-0125's partial supersession of D-0120 is spelled out.
- v1.5.9, before G1 round 5 (`docs/review_responses/G1-pre-r5-9.7.md`): what the practice arm's
  end-of-episode summary shows, who sees it and when (9.7, D-0149), with its duties (10.10), its
  forking-path row (11.1) and its point of the spec (16.1).
- v1.6.0, after G1 round 5 (`docs/review_responses/G1-round5-protocol.md`). It is material.
  - PPO holds inputs that never varied in training at their training values (4.3, D-0152).
  - H4's lead-time direction keeps its confirmatory status, with its built-in lean stated (D-0153).
  - H2's prior is tilted by the 1-day lead times, and the scope says that no world has books showing
    a longer one (D-0154).
  - The envelope label reads "the assumed range" for the three T2.5-range families (D-0155).
  - The practice summary's reach is corrected (D-0156).
  - The dispersion floor's duties are added (D-0157).
  - The realism figures carry intervals, and the counts and minors are fixed.
  - No M5 value was read for any of it (D-0151).
- v1.6.1, after G1 round 6 (`docs/review_responses/G1-round6-protocol.md`).
  - The held set is structural, held before any normaliser, the same for every seed, and a no-op on
    every unshifted, unvaried world. Inputs one run's training left constant are counted, not held,
    and the consequences are fixed (4.3, D-0159, superseding D-0152).
  - The margin sentences state no direction (13.5, D-0160, superseding D-0158).
  - H4's summary counts are given with and without lead time (8.6, D-0161).
  - H3 replicates Shen's question, not his conditions (D-0162).
  - S8's and S9's purpose for the trained policies is stated (7.5).
  - The minors are fixed.
  - No M5 value was read for any of it (D-0151).
- v1.6.2, after G1 round 7 (`docs/review_responses/G1-round7-protocol.md`), in 4.3 and the places
  that cite it.
  - "Unshifted, unvaried" is defined: no shift, no S9 variant, the free regime. The tier1-v1 shares
    and sentences read C2.1's own episodes, and S8 is reported with S8 (D-0167).
  - An input in `C_run` enters at a structural scale. The untrained-input share is stated to bound
    frequency, not effect, and single inputs, not combinations (D-0168).
  - Wording minors are fixed.
  - No M5 value was read for any of it (D-0151).
- v1.6.3, after G1 round 8 (`docs/review_responses/G1-round8-protocol.md`), in 4.3 and the places
  that cite it (D-0170, which supersedes D-0168 in its wording "never from data" only).
  - One evaluator applies at every dev checkpoint and in both cross-check implementations.
  - Rarely-varied inputs are disclosed and covered by a clip-input count.
  - Each field's structural scale is listed.
  - The minors are fixed.
  - No M5 value was read for any of it (D-0151).
- v1.6.4, after G1 round 9 (`docs/review_responses/G1-round9-protocol.md`), in 4.3 and the places
  that cite it (D-0172, which supersedes D-0170 in the clip count's unit, wording and scope only).
  - The clip count is kept per field, as input-days.
  - It is read against the dev share and stated as an upper bound, not a measure.
  - Every attempt's normaliser clips, and no evaluation updates it.
  - The S8 check is routed to 10.6.
  - The minors are fixed.
  - No M5 value was read for any of it (D-0151).
- v1.6.5, after G1 round 10 (`docs/review_responses/G1-round10-protocol.md`), in 4.3 and the places
  that cite it.
  - The reference is the frozen arm's share on S7's dev pairs, read descriptively, because dev is
    not in-distribution (D-0174).
  - The clip fields bound only how often a rarely-varied input was clipped, and are silent inside the
    clip, whose value is at most 10 and printed (D-0175).
  - The S8 check is routed by cause, and follows 10.6 in full for the observation (D-0176).
  - `price_clips` and `order_clips` are env_spec 6's clips only. The wrapper's set-down to Q_max is
    counted as `order_qmax_setdowns` (9.4, 5.1, 5.5; D-0178, from prof-or's T2.3b r3 review).
  - No M5 value was read for any of it (D-0151).
- Reviewed by prof-stats and prof-rl (T1.5), and next by the G1 board, which Hari signs.

**The pre-registration is the commit Hari signs at G1** (D-0080). Nothing in this document or in
`docs/env_spec.md` changes between the five G1 reviewers' passes and that signature. T1.9 then freezes
both at that commit (`./h freeze add protocol`) and tags it `prereg-v1`. Three records carry the
signed commit's full hash (D-0094):

- a note Hari makes immediately before `./h gate pass G1`;
- T1.9's task evidence;
- the tag `prereg-v1`.

The harness's gate and freeze events do not themselves carry the hash. The integrity-auditor checks
that the three agree, and that `git diff` between the signed commit and `prereg-v1` is empty for this
document and `docs/env_spec.md`. Before the freeze a change is an ordinary edit with review. After it,
every change or departure follows section 12.

How to read it:

- "Must" is binding. Numbers in this document are design constants, not results. Every result comes
  from a registered run.
- Where a value cannot be known yet (a training budget before the pilot, a cost tier before the cost
  pilot), the document gives the rule that fixes it, the task that applies the rule, and the evidence
  the rule may read. The rule never reads a test-world or shift-world result.
- Section 15 lists every value draft v0 marked as a default or as open, and what it is now and why.
  Section 16 reconciles this protocol with `docs/env_spec.md` (T1.6), including what env_spec must
  still change. Section 14 says which parts depend on the calibration data source (Q-020).
- Decisions in force for this protocol, as section 15 lists them item by item:
  - from G1 round 1:
    - D-0084, superseding D-0063, and D-0091, superseding D-0084 (the bite check's timing);
    - D-0085, superseding D-0059;
    - D-0086 (`pto`), and D-0102 (the heuristic class), superseding D-0101, and through it D-0098,
      D-0097, D-0096 and D-0092;
    - D-0087, superseding D-0060;
    - D-0095, superseding D-0088, which superseded D-0066;
    - D-0089, superseding D-0068;
    - D-0090, superseding D-0077;
  - from round 2, unchanged: D-0064;
  - the lead's decisions that the protocol implements: D-0071, D-0072, D-0073, D-0074, D-0076,
    D-0079, D-0080 and D-0081;
  - from T1.10: D-0113 to D-0118; from its round 2, D-0120 to D-0122; from its round 3, D-0125
    and D-0127; from its follow-up, D-0129 and D-0130. D-0125 supersedes D-0120 only in how a
    class's envelope end is read when its range has separate endpoints. The rest of D-0120 is in
    force (ledger note, T1.10);
  - before G1 round 5: D-0149 (the practice summary), which relies on D-0134 (env_spec 14.5);
  - from G1 round 5: D-0152 to D-0157. D-0155 supersedes D-0120 and D-0125 in the envelope label's
    wording only (ledger note, T1.8). D-0156 corrects D-0149's first reason and keeps its choice. The
    lead's D-0103 (`static_profit`) and D-0151 (no M5 value read before T1.9) bind T2.8, T3.7, T6.0
    and every edit before the freeze;
  - from G1 round 6: D-0159 (superseding D-0152), D-0160 (superseding D-0158), and D-0161 to
    D-0163. D-0159's set "E" is written `C_run` here, because `E` is PPO's store-day budget (ledger
    note, T1.8);
  - from G1 round 7: D-0167 (superseding D-0159 in the scope of "unshifted, unvaried" only) and
    D-0168;
  - from G1 round 8: D-0170 (superseding D-0168 in its wording "never from data" only). A ledger
    note under T1.8 corrects D-0167's context: T2.8 runs on scratch worlds existed when it was filed;
  - from G1 round 9: D-0172 (superseding D-0170 in the clip count's unit, wording and scope only);
  - from G1 round 10: D-0174 and D-0175 (each superseding D-0172 in one part: the reference and its
    reading; the wording and the clip's bound), D-0176, and D-0178 (the clip counts and the
    set-down). The lead's D-0177 binds T4.5's runner to produce and check the summary's eight counts.

  Each later decision supersedes or amends its predecessor and carries forward what it does not
  change. The chain goes back to D-0037 to D-0044.

**Changelog.** v1.5.5 to v1.6.1 change these sections and nothing else. v1.5.5 answers prof-or's
T2.5 round-1 review (`docs/reviews/task-T2.5__prof-or__r1.md`), v1.5.6 prof-or's T1.10 round-1
review (`docs/reviews/task-T1.10__prof-or__r1.md`), v1.5.7 its round-2 review
(`docs/reviews/task-T1.10__prof-or__r2.md`), v1.5.8 the minors of its round-3 pass
(`docs/reviews/task-T1.10__prof-or__r3.md`), v1.5.9 the lead's pre-round-5 item on 9.7 (ledger
seq 675). v1.6.0 answers the G1 round-5 reports (`docs/reviews/gate-G1__*__r5.md`; "rl", "stats",
"adv", "or" and "aud" below) and test-engineer's T2.3 round-1 major 2 (`T2.3 te`). v1.6.1 answers
the G1 round-6 reports (`docs/reviews/gate-G1__*__r6.md`; "r6" below), and v1.6.2 the round-7
reports ("r7"), v1.6.3 the round-8 reports ("r8"), v1.6.4 the round-9 reports ("r9"), and v1.6.5
the round-10 reports ("r10").

| Version | Section | Change | Finding | Decision |
|---|---|---|---|---|
| v1.5.5 | header | version, this changelog, the T1.10 decisions | | |
| v1.5.5 | 5.1, operations | new fields `spoiled_units_by_class`, `received_units_by_class` | M5 | D-0118 |
| v1.5.5 | 7.5, S9 | the P42 variant is its perishable value | M1 | D-0114 |
| v1.5.5 | 8.1 | lead time's missing down direction, with a reason that holds for every class | M3 | D-0116 |
| v1.5.5 | 8.2 | the envelope's end over shelf-life classes; the arithmetic for lead time at the new values | M3 | D-0116 |
| v1.5.5 | 10.1 | the pilot also gives the store realism quantities, and always triggers 13.5's realism sentences | M4, M5 | D-0117, D-0118 |
| v1.5.5 | 10.10 | T2.5's row loses the share check; new T2.5a row (four cells, pack and cover report); T3.3a's row gains the realism checks | M1, M2, question 6 | D-0114, D-0115 |
| v1.5.5 | 11.1 | two forking paths closed: which ranges count as tested, and the realism comparison | B1, M4, M5 | D-0113, D-0117, D-0118 |
| v1.5.5 | 13.1 | the realism checks always reported; the not-run list replaced by a table of every assumption range | B1, question 1 | D-0113 |
| v1.5.5 | 13.5 | new rule: store realism, margin and spoilage; the preamble names it | M4, M5, questions 4, 5 | D-0117, D-0118 |
| v1.5.5 | 15 | four register rows | B1, M2 to M5 | D-0113, D-0115 to D-0118 |
| v1.5.5 | 16.1 | a row for env_spec's P37, P38 and P42 rules | M1 to M3 | D-0114 to D-0116 |
| v1.5.6 | header | version, the round-2 decisions, these rows | | |
| v1.5.6 | 4.10, "Reordering before a stockout" | the example's L = 3 is a world shifted by +2 | T1.10 r1 m-d | |
| v1.5.6 | 8.2 | the largest distance over classes sets the extension only; each level is labelled per class, "inside" only if inside for every class; lead-time arithmetic by class | T1.10 r1 MA | D-0120 |
| v1.5.6 | 8.6, labels | the envelope label is the per-class one of 8.2 | T1.10 r1 MA | D-0120 |
| v1.5.6 | 10.1, orderings | T2.4 reads M5 sales only after T2.5's gross-profit decision too | T1.10 r1 m-b | D-0122 |
| v1.5.6 | 10.10, T2.5 | the gross-profit search and its closing decision are T2.5's | T1.10 r1 m-b | D-0122 |
| v1.5.6 | 13.5, margin | with no verified figure, the set is the two Census rows | T1.10 r1 m-b | D-0122 |
| v1.5.6 | 15 | one register row | T1.10 r1 MA | D-0120 |
| v1.5.7 | header | version, the round-3 decisions, these rows | | |
| v1.5.7 | 8.2, envelope | the extension's widest distance also runs over each class's endpoints; P38 keeps its range though CITED | T1.10 r2 MC, m-g | D-0125, D-0127 |
| v1.5.7 | 8.2, the label | the per-endpoint rule; "beyond" with no class named when beyond for every class; the unit-cost and shelf-life labels at the G1 values | T1.10 r2 MC | D-0125 |
| v1.5.7 | 13.1, P38 row | CITED since D-0124, its range kept | T1.10 r2 m-g | D-0127 |
| v1.5.7 | 15 | one register row | T1.10 r2 MC | D-0125 |
| v1.5.8 | header | version; D-0129, D-0130 in force; D-0125's partial supersession of D-0120 spelled out | T1.10 r3 m-j | |
| v1.5.8 | 8.2, the label | ranges are closed: a value on a range end is inside | T1.10 r3 m-h | D-0129 |
| v1.5.8 | 15 | the D-0125 register row names what of D-0120 it supersedes | T1.10 r3 m-j | |
| v1.5.9 | header | version; D-0149 in force; these rows | lead, seq 675 | |
| v1.5.9 | 9.7 | episode e is played with playbook e - 1; the reflection reads that episode's summary and the playbook only; what the summary shows, its relation to J, who sees it, and why | lead, seq 675; T2.2 spec r1 doubts | D-0149 |
| v1.5.9 | 10.10 | rows for T2.7 and T4.5 | lead, seq 675 | D-0149 |
| v1.5.9 | 11.1 | one forking path closed: what the practice reflection sees | lead, seq 675 | D-0149 |
| v1.5.9 | 16.1 | one row: env_spec 14.2's end-of-episode summary | lead, seq 675 | D-0149 |
| v1.6.0 | header | version; v1.5.9's commit and hash; the round-5 decisions in force; these rows | | |
| v1.6.0 | 1, scope | every book lead time is one day; no world's books show a longer one | adv M1 | D-0154 |
| v1.6.0 | 1, H2 prior | tilted towards H* on the order side by the 1-day regime; Fadda's lead-time-1 setting; the RL figures' lead times not recorded | adv M1 | D-0154 |
| v1.6.0 | 1, H3 | two exploratory candidate reasons for a null; what C3.1 cannot separate, and the SKU-label count; the comparison with what Shen's practising agent saw | stats M2, m6; adv m1, m4 | D-0156 |
| v1.6.0 | 1, H4 | the lead-time direction's built-in lean, kept confirmatory | rl major | D-0153 |
| v1.6.0 | 3.5, world table | shift levels: 28 before the extension rule, 30 at the G1 values | or m13; stats m2 | |
| v1.6.0 | 4.1, control 3 | audit item: `train=True` on a small configuration copied from a dev or sealed world | rl minor | |
| v1.6.0 | 4.3 | inputs constant in training held at their training value; where it acts; outside tuning; checked at the freeze | rl blocking | D-0152 |
| v1.6.0 | 4.7 | T3.9 lists every window's end date first; `ppo`'s train-window dates reported separately | rl minor | |
| v1.6.0 | 6, test seeds row | the level count | or m13; stats m2 | |
| v1.6.0 | 7.1 | `shift-v1`'s expected row count, read from T2.6's and 8.7's decisions | stats m2; or m13 | |
| v1.6.0 | 7.5, S8, S9 | PPO holds `pricing_regime` and the S9 store terms; 8.6's sentence beside its results | rl blocking | D-0152 |
| v1.6.0 | 7.5, S13 | the sentence says "with stock not limiting" | or m9 | |
| v1.6.0 | 8.1 | the level count before and after the extension rule | or m13; stats m2 | |
| v1.6.0 | 8.2, the envelope and the label | the envelope is statistical for elasticity and demand level and an assumed range for the other three; the label reads "the statistical calibration envelope" for elasticity and demand level, "the assumed range" for lead time, shelf life and unit cost; seven labels rest on closed ranges | stats M1, m1; or m12 | D-0155 |
| v1.6.0 | 8.3 | the groups say what the observation shows, not what each arm reads | rl blocking | D-0152 |
| v1.6.0 | 8.6 | the sentence for a shift that reaches the trained policies only through inputs constant in training; the label bullet's wording | rl blocking, major; stats M1 | D-0152, D-0153, D-0155 |
| v1.6.0 | 8.9 | the lead-time bite check also at +4 | stats m3 | D-0153 |
| v1.6.0 | 9.7 | what the summary's profit allows and does not; the playbook read at its freeze | stats M2; rl minor | D-0156 |
| v1.6.0 | 10.1 | the realism quantities with their intervals | stats M3 | |
| v1.6.0 | 10.10 | rows T2.4 (dispersion floor count), T2.6 (the list of inputs constant in training; the level count), T3.4, T3.6, T4.5, T6.0; a new row for D-0103's `static_profit` rule | rl blocking, minors; aud r4 M4, r5; T2.3 te | D-0152, D-0156, D-0157, D-0103 |
| v1.6.0 | 11.1 | one forking path closed: inputs constant in training | rl blocking | D-0152 |
| v1.6.0 | 11.2 | two rows: inputs a trained policy never saw vary; a built-in lead-time decline | rl blocking, major | D-0152, D-0153 |
| v1.6.0 | 13.1 | the realism figures' intervals; the dispersion-floor count; two limitations | stats M3; adv M1; rl blocking; T2.3 te | D-0154, D-0152, D-0157 |
| v1.6.0 | 13.5, store realism | intervals and the point-estimate rule; the band's role in the sentence; D-0123's addition and its caveat; the set's description | stats M3, m4; adv m2 | D-0117, D-0118, D-0123 |
| v1.6.0 | 15 | six register rows, one of them for D-0149 | stats m5; round 5 | D-0149, D-0152 to D-0156 |
| v1.6.0 | 16.1 | three rows: env_spec L20, the inputs that shifts and variants move, 14.3's `static_profit` rule | round 5; aud M4 | D-0152 to D-0154, D-0103 |
| v1.6.1 | header | version; v1.6.0's commit and hash; the round-6 decisions in force; these rows | | |
| v1.6.1 | 1, H3 | Shen's question, not his conditions; three exploratory candidate reasons, practice conditions first; the memo cited | adv r6 M-B | D-0162 |
| v1.6.1 | 1, H4 lean | conditional on how stock on order reaches the network; counts with and without lead time | adv r6 M-A; rl r6 minor | D-0159, D-0161 |
| v1.6.1 | 4.3 | the held set made structural, after the fixed feature map and before any normaliser; its members at the G1 values; `C_run` and two per-episode counts; fixed consequences; a two-sided freeze check | rl, stats, or r6 blocking; rl r6 major | D-0159 |
| v1.6.1 | 5.1 | preamble's third exception; fields `held_input_days`, `untrained_input_days` | rl r6 major; stats, or r6 blocking | D-0159 |
| v1.6.1 | 7.3 | the few-seeds warning covers the pilot's intervals | stats r6 m1 | |
| v1.6.1 | 7.5, S8, S9 | what S8 and S9 measure for the trained policies; the case-pack variant is seen | or r6 M1 | D-0159 |
| v1.6.1 | 8.3 | lead time marked "visible at day 0 to the heuristic" wherever the groups are reported | adv r6 M-A; stats r6 M1 | D-0161 |
| v1.6.1 | 8.6 | counts given twice; the untrained-input share beside each curve; the held-input sentence's condition from the structural `C` | adv r6 M-A; stats r6 M1; or r6 B1 | D-0159, D-0161 |
| v1.6.1 | 8.9 | the +4 and +6 rows are side by side, with no threshold | stats r6 m3 | |
| v1.6.1 | 10.10 | rows T2.4 (holdout under the floor), T2.8 (the runner writes the two counts), T2.6 (the list as the rules fix it), T3.4 (the hold, `C_run`, counts, tests, the feature-map record), T3.6 (the two-sided check and its remedy) | r6 blocking; stats r6 m2 | D-0159, D-0163 |
| v1.6.1 | 11.1, 11.2 | the forking-path row restated; one rival-explanation row restated, one added | r6 blocking | D-0159 |
| v1.6.1 | 13.1 | the held-input limitation restated, with the untrained-input share | r6 blocking | D-0159 |
| v1.6.1 | 13.5 | "above" and "below" tails state no direction, and why | adv r6 B1; or r6 B2 | D-0160 |
| v1.6.1 | 15 | one row restated, three added | r6 | D-0159 to D-0162 |
| v1.6.1 | 16.1 | one row restated, one added (the dispersion floor) | r6 | D-0159, D-0163 |
| v1.6.2 | header | version; v1.6.1's commit and hash; the round-7 decisions in force; these rows | | |
| v1.6.2 | 1, H4 lean | reads T3.6's record of the frozen configuration | adv r7 m2; rl r7 minor | |
| v1.6.2 | 4.3 | "unshifted, unvaried" defined; the hold on the feature map's outputs, with a built feature reading the unheld `pipeline`; "never hides stock ... on any unshifted, unvaried world"; T3.6 re-records the feature map; `C_run` pooled across positions; its structural scale; the tier1-v1 consequences on C2.1's episodes, S8 reported with S8; the share per seed, what it does not measure, the records printed with it; `<inputs>` split by seed | or r7 B1, M1, m1; stats r7 M1, m1, m2; adv r7 m1, m2; rl r7 minors | D-0167, D-0168 |
| v1.6.2 | 7.5, S8 | S8 is varied for 4.3's rule; its counts are reported with S8 | or r7 B1; stats r7 M1 | D-0167 |
| v1.6.2 | 8.3, 8.6 | read T3.6's record of the frozen configuration; the share's statements and records beside each curve, per seed in the appendix | adv r7 m2; rl r7 minors; or r7 m1 | D-0168 |
| v1.6.2 | 10.10 | rows T2.6 (the definition), T3.4 (the hold's order, structural scales, the ordering test, the recorded constants), T3.6 (the frozen configuration's record) | rl r7 minors; stats r7 m1; or r7 M1 | D-0167, D-0168 |
| v1.6.2 | 11.2 | both held-input rows scoped and restated | or r7 B1, M1 | D-0167, D-0168 |
| v1.6.2 | 13.1 | the untrained-input limitation: frequency, not effect; single inputs, not combinations | or r7 M1, m1 | D-0168 |
| v1.6.2 | 13.5 | the tails tie the margin to the book price response, in env_spec 5.2's order; "Why no direction" names the book elasticity | adv r7 m3; or r7 m2 | |
| v1.6.3 | header | version; v1.6.2's commit and hash; the round-8 decision in force; these rows | | |
| v1.6.3 | 4.3 | the term's scope is every use in this protocol and env_spec; only outputs in `C` are held, the feature map running on the unheld observation; the structural scale listed per field and never a spread estimated on training observations; one evaluator at every dev checkpoint and in both cross-check implementations; rarely-varied inputs and `clip_input_days`; the S8 check; seeds labelled; the clip-input sentence beside C2.1; the arm includes the hold, the substitution and the normaliser | rl r8 majors, minors; or r8 n1, n2, n3; stats r8 m1, m2, m4; adv r8 m2, m3 | D-0170 |
| v1.6.3 | 5.1 | preamble and field: `clip_input_days` | rl r8 major | D-0170 |
| v1.6.3 | 7.5, S8 | S8's clip-input share reported with S8 | rl r8 major | D-0170 |
| v1.6.3 | 8.6 | the clip-input share beside each curve; training seeds 100 to 109; the substitution's units move with the demand level | rl r8 major, minor; stats r8 m1 | D-0170 |
| v1.6.3 | 10.10 | rows T2.6 (env_spec 6, P47), T2.8 (the clip count), T3.4 (the checkpoint evaluator for both implementations, the listed scales, the tests, the required clip) | rl r8 majors; or r8 n4; stats r8 m4 | D-0170 |
| v1.6.3 | 11.2 | the untrained-input row covers rarely-varied inputs and the clip count; seeds labelled | rl r8 major; stats r8 m1 | D-0170 |
| v1.6.3 | 13.1 | rarely-varied inputs and the clip-input share | rl r8 major | D-0170 |
| v1.6.3 | 13.5 | the tails say the book price responses differ from those the tie would give at a US grocer's margins | adv r8 m4 | |
| v1.6.3 | 15 | the held-input row's definition, scales, counts and decisions | adv r8 m1; stats r8 m2 | D-0167, D-0168, D-0170 |
| v1.6.3 | 16.1 | the row cites env_spec 6 (P47) and 8 (capacity) | or r8 n4 | D-0167, D-0170 |
| v1.6.4 | header | version; v1.6.3's commit and hash; the round-9 decision in force; these rows | | |
| v1.6.4 | 4.3 | `order_fee` and `lead_time` are held, so they need no scale; inputs in `C_run` never count as clipped; the base term "at `k`"; the two clip fields, counting and not measuring; every attempt's normaliser clips, and no evaluation updates it; the S8 check routed to 10.6, with a pre-G2 test and a fixed sentence; per-field shares; the dev share as reference beside both C2.1 sentences; T3.6 confirms the clip | adv r9 M1, M2, m1 to m3; rl r9 major, minors; stats r9 m1, m3; or r9 | D-0172 |
| v1.6.4 | 5.1 | the preamble's "evaluated checkpoint's"; the field `clip_input_days_by_field`; inputs in `C_run` excluded from the clip count | stats r9 m2; adv r9 M1; or r9 | D-0172 |
| v1.6.4 | 8.6 | the dev share beside each curve; per-field clip shares in the appendix; "an upper bound" | adv r9 M2; rl r9 minor | D-0172 |
| v1.6.4 | 10.10 | rows T2.8 (the per-field field), T3.4 (tests: `C_run` never clipped, the normaliser never updated, four counts; every attempt clips), T3.6 (confirms the clip and the frozen statistics) | adv r9 M1; rl r9 major, minor; or r9 | D-0172 |
| v1.6.4 | 11.2 | the untrained-input row: per-field input-days, an upper bound, read against the dev share | adv r9 M2 | D-0172 |
| v1.6.4 | 13.1 | "counts clipping ... an upper bound ... does not measure it" | adv r9 M2; stats r9 m1 | D-0172 |
| v1.6.4 | 15 | the held-input row's clip count, the clip requirement and decisions | r9 | D-0172 |
| v1.6.5 | header | version; v1.6.4's commit and hash; the round-10 decisions in force; these rows | | |
| v1.6.5 | 4.3 | the clip fields bound how often a rarely-varied input was clipped, silent inside the clip; every attempt's clip at most 10, tested and checked at the freeze; the S8 check routed by cause, 10.6 in full for the observation, with two fixed sentences; the shares reported for the pilot and S7's dev runs; the reference named (the frozen arm on S7's dev pairs, never the pilot), what dev is (calendar inputs included), a descriptive reading with no threshold, and its lean; the C2.1 clip sentence prints the clip and the inside-clip silence | all four r10; aud r10 Q2, Q3 | D-0174, D-0175, D-0176 |
| v1.6.5 | 8.6 | the curve's reference named and read descriptively; the clip in T3.6's printed record; the narrower wording | adv r10 B; stats r10 M1 | D-0174, D-0175 |
| v1.6.5 | 10.10 | rows T3.4 (the clip's bound and its test), T3.6 (checks the bound), T4.5 (the runner produces and tests the eight summary counts; the clip counts equal the info flags; the set-down is tested against the parser's log) | rl r10 major; or T2.3b r4 | D-0175, D-0177, D-0178 |
| v1.6.5 | 11.2 | the untrained-input row: the clip's bound, the inside-clip silence, the named reference | r10 | D-0174, D-0175 |
| v1.6.5 | 13.1 | the clip-input limitation: the reference, the clip, the inside-clip silence | adv r10 B; stats r10 m1 | D-0174, D-0175 |
| v1.6.5 | 15 | the held-input row's wording, clip bound, reference and decisions | r10 | D-0174 to D-0176 |
| v1.6.5 | 5.1 | `price_clips` and `order_clips` defined as env_spec 6's clips; new field `order_qmax_setdowns` | or T2.3b r3 major 1 | D-0178 |
| v1.6.5 | 5.5 | the set-downs reported for arms that call a model | or T2.3b r3 major 1 | D-0178 |
| v1.6.5 | 9.4 | the clip counts' definition; a row for an order above Q_max | or T2.3b r3 major 1 | D-0178 |

## 0. Notation

| Symbol | Meaning |
|---|---|
| `a`, `w`, `s`, `k` | arm, world, evaluation seed, training seed (PPO and other trained arms only) |
| pair `(w,s)` | a world and an evaluation seed. Every arm faces the same demand shocks on a pair (env_spec sections 5 and 13) |
| `J(a,w,s)` | episode profit: field `profit` of the episode record (section 5.1). For PPO, `J(ppo,k,w,s)` |
| `D(w,s)` | `J(oracle,w,s) - J(naive,w,s)`, the normalising gap |
| `NS(a,w,s)` | `(J(a,w,s) - J(naive,w,s)) / D(w,s)`. Not clipped. Undefined when `D(w,s) <= 0` (section 5.4) |
| `P` | a set of pairs. `P_test`: the 12 test worlds with seeds 0 to 9 (120 pairs). `P_LLM`: the language-model subset (section 6, cut by 9.6). `P_shift(f,m)`: the 12 test worlds moved to level `m` of family `f`, with the shift seeds (section 8.7) |
| `NS̄(a,p)` | the arm's score on pair `p`. For PPO and other trained arms, the mean over their training seeds of `NS(a,k,w,s)`; for every other arm, `NS(a,w,s)` |
| `d_p(a,b)` | the paired difference `NS̄(a,p) - NS̄(b,p)` |
| `Δ̄(a,b;P)` | the mean of `d_p(a,b)` over the pairs in `P`. **The confirmatory statistic** (7.2) |
| `IQM(a;P)` | `scipy.stats.trim_mean(x, 0.25)`, where `x` holds `NS̄(a,p)` for every pair in `P`. The per-arm summary; descriptive (7.3) |
| `α` | the one-sided error rate of a confirmatory test: 0.025 divided by the number of comparisons `k` in its family (7.5) |
| interval at `α` | the two-sided `1 - 2α` interval obtained by inverting the confirmatory test (7.2) |
| `δ` | 0.05 NS units, the smallest difference of interest (section 7.6) |

## 1. Research questions and hypotheses

| RQ (PLAN.md sec. 2) | Status in `docs/related_work.md` (T1.2) | Hypothesis |
|---|---|---|
| RQ1. How much of the naive-to-oracle gap do trained policies close, compared with prompted frontier language models and tuned OR heuristics? | Partly done. New only as the three-way comparison with logged budgets. Joint pricing and ordering is itself long studied in OR, and is not claimed as new (4.10). Budgets are matched between the trained and classical arms; the language-model arms' smaller budget is stated (4.8) | H2 (primary), H1 |
| RQ2. Does practice, or writing the policy as code, change the picture compared with prompting day by day? | **Done as worded** (shen2026vendingprograms, arXiv 2612.10154) | H3 |
| RQ3. How does each arm's advantage change as the test simulator is shifted, and where is the break-even against the tuned heuristic? | Partly done. New as a graded sweep with per-level results that locates a break-even, with LLM arms | H4 |
| RQ4 (stretch). Can a small open model, RL-fine-tuned in the simulator, beat its untrained self and larger prompted models? | Partly done | H5 |

Each hypothesis states its claim, its comparisons, the pairs it uses, when it is supported and what
counts against it. Support always means a pre-registered test that rejects in the stated direction
(7.2), which is the same as its interval at `α` excluding the null value on that side: zero, or `δ`
for H4's condition 3. For H4 there is also the size gate of condition 1 (`Δ̄(C2.1) >= δ`). The gate
only makes support harder, so it leaves error control unchanged.
Support for a hypothesis does not rule out explanations other than the one it names; section 11.2
lists the rivals and the check for each.

### Scope of every confirmatory claim

Every confirmatory claim is about **these frozen arms, the ten trained policies among them, on these
held-out test store-windows**:

- of the same 50-item assortment, with item identity known to every arm (env_spec D-0047);
- sharing the chain-wide elasticity estimates fitted on train stores (env_spec 5.2);
- in a store whose every book lead time is one day: no world in the study has books that show a
  longer one, and the lead-time levels of H4 lengthen only the true lead time (env_spec L20; D-0154);
- in the simulator the trained policy was trained in.

The test worlds are new in store, window and the store-level demand draw, and in nothing else
(section 11.2). No sentence claims anything about the training procedure as such, beyond these
policies, because no test with a checked error rate supports it (7.2; D-0062, as carried by D-0077). No sentence claims
anything about stores outside the test set: three test stores support no such interval (7.2).

### H2 (primary; RQ1): trained beats tuned

- **Primary** (D-0071, with its reasoning corrected in D-0079). H2 is the primary hypothesis.
  - It has 120 pairs, matched attempts and store-days, and an open prior in both directions (below),
    and it anchors H4.
  - Support for H1 is the expected result, since prompted LLMs trailing rules in store simulators is
    established. It therefore tests the least.
  - The choice was made at T1.7, before any result existed, so it is not a forking path.
  - The reporting order (7.5, 13) and the title rule (13.4) follow H2.
- **Claim.** These trained policies (`ppo`) close more of the gap than each tuned classical arm.
- **Comparisons.** `Δ̄(ppo, heuristic; P_test)` (C2.1) and `Δ̄(ppo, pto; P_test)` (C2.2). `k = 2`,
  so `α = 0.0125` per one-sided test.
- **Supported against an arm** if the one-sided test "`ppo` ahead" rejects at `α`. **H2 is supported**
  if it is supported against both arms (13.2).
- **Counts against.** If neither one-sided test rejects, no difference is established. If the test
  "the classical arm ahead" rejects at `α`, then "the tuned `<arm>` beats these trained policies".
  That is a headline finding, reported as section 13.2 prescribes, and it bears on the title rule
  (13.4).
- **Practically equivalent** if both one-sided equivalence tests reject at `α` (7.6).
- **What it can detect** (prof-stats G1 M1). Before T3.7, H2's minimum detectable difference and the
  power of its equivalence test at `δ` are recorded from dev runs (7.8). The paper prints them next
  to H2, and in 13.2's not-distinguished sentence.
- **C2.1 is also H4's nominal comparison** (8.4). It is computed once, here, and H4 reads its
  classification.
- **Headroom.** The Phase 2 pilot (10.1, D-0073) shows on dev worlds, before any tuning, how much of
  the gap a lightly tuned heuristic already closes. Its result changes the framing only, never the
  design (13.5).
- **Prior: open in both directions, tilted towards H* on the order side by the 1-day lead times**
  (D-0079, D-0102; prof-advisor G1 B2; D-0154, prof-advisor G1 r5 M1). This corrects v1.3, which
  misread the closest benchmark. The figures are the published paper's, per cent of its oracle's
  profit, not results of this study (related_work, RQ1).
  - **The 1-day regime.** Every lead time in this store is 1 day (env_spec P38, D-0116), so no order
    is outstanding at any observation, and the ordering problem is close to a perishable newsvendor
    with carry-over (env_spec L20). That is Fadda et al. 2024's setting (lead time 1, shelf life 5 or
    7; related_work, the Fadda row, full text). There, base-stock with an age-threshold discount, the
    source of class H* (4.10), is best of six policies. It is the closest evidence for this store,
    and it favours H*.
  - **What the RL-side figures below do not say about it.** related_work does not record the lead
    times behind gym-invmgmt's Tables 4 and 5 or behind DeepStock's results. They are therefore not
    cited here as evidence about a store with 1-day lead times.
  - The trained policy's room over H* then rests on perishables, pricing and capacity (env_spec L20,
    L23), not on planning a pipeline.
  - **gym-invmgmt has to be read matched on information.** It is inventory only, with fixed prices.
  - **Arms not told the demand parameters** are what our `heuristic`, `pto` and `ppo` know. Among them,
    blind RL scores about 58 to 64 (Table 5 and Sec. 4.4), overlapping the blind heuristics at 56 to
    61 ((s,S) 61, Echelon base-stock 58, newsvendor 56; Table 4). The blind stochastic planner leads at
    66. The blind certainty-equivalent planner trails at 49, which is one reason `pto` is no longer
    certainty-equivalent (4.9).
  - **Arms told the demand parameters:** the best RL (73 to 75) is 3 to 5 points above the best
    informed heuristics (70 to 72; Tables 4 and 5).
  - **The informed stochastic planner MSSP-I, at 95, is the analogue of our model-oracle,** not of
    `heuristic` or `pto`. The paper describes no tuning for its heuristics.
  - **In the field,** simulator-trained deep RL beats incumbent ordering systems (DeepStock, ORPR,
    Madeka et al.; related_work, RQ1).
  - **In the classical perishables literature,** base-stock with a list price or a threshold discount
    is reported near-optimal, or best among simple policies. Li et al. 2009, Feng et al. 2020 and
    Bernstein et al. 2016 are read from abstracts; Fadda et al. 2024 was read in full. Class H* (4.10)
    is that policy.
  - **So a tuned heuristic of class H* could tie or beat `ppo` here,** and both directions are
    findings.
  - StoreBench's RL-trained model below a rule checklist is a fine-tuned language model. It bears on
    H5, not on H2.

### H1 (confirmatory, secondary family; RQ1): trained beats prompted

- **Secondary family** (D-0071). H1 stays confirmatory, at its own `α`, and is reported after H2.
- **Claim.** These trained policies (`ppo`, its 10 frozen seeds averaged per pair) close more of the
  naive-to-oracle gap than each prompted language-model arm, on the test worlds.
- **Comparisons.** `Δ̄(ppo, llm-X; P_LLM)` for every prompted arm `llm-X` that runs (two or three
  models, named at G1 under D-0006 and D-0015).
- **Test.** The paired sign-flip test of 7.2, one-sided, at `α = 0.025` for each model.
- **Supported** if the test rejects for every model. This is an intersection-union rule: H1 holds only
  if it holds against each model, so no multiplicity adjustment is needed.
- **Counts against.** A model for which the test does not reject (not supported against that model).
  A model for which the opposite one-sided test rejects at 0.025 is ahead of these trained policies,
  and the paper says so with the model ID and date.
- **Why "each" and not "the best".** Choosing the best model after seeing test scores is a forking
  path. Requiring the trained policies to beat each model is the same claim, with no choice left.
- **What it can detect.** Before any test run, T4.4 records H1's minimum detectable difference at the
  cost step reached (7.8). The paper prints it next to H1. A "not supported" with a large MDE is "not
  distinguished", never "equal".
- **Its test's known lean.** Right skew from a model's failures makes H1's test conservative, and the
  opposite test, "the model ahead", somewhat liberal (7.2). The paper says so next to H1.
- **Budgets.** The prompted arms' tuning budget is smaller than PPO's. Section 4.8 states exactly
  what is matched and what is not, and the paper prints that table next to H1.
- Novelty: that prompted LLMs fall short of rules in store simulators is established (related_work,
  RQ1). H1 is new only as part of the three-way comparison.

### H3 (confirmatory; RQ2 as PLAN.md words it, reported as a replication): practice and policy-as-code

- **Claim.** This practice arm (one frozen playbook) and these policy-as-code arms (one frozen policy
  file each) close more of the gap than the same model prompted day by day.
- **Comparisons**, all on `P_LLM`: `Δ̄(llm-A-practice, llm-A)`, `Δ̄(pac-A, llm-A)`, and
  `Δ̄(pac-B, llm-B)` if pac-B runs. `k` = the number of these that run (2 or 3); `α = 0.025/k`.
- **Supported** for a comparison if the one-sided "improves" test rejects at `α`. **Counts against**:
  it does not reject, or the opposite test rejects.
- **When it becomes descriptive.** At six pairs (cost step 6, 9.6) the smallest attainable p-value is
  1/64, above `α`, so H3 cannot be supported. H3 is also the third item in the scope cuts (10.9,
  D-0076). In either case it is reported as descriptive only, and labelled so.
- **Reported as a replication** (D-0072). RQ2 as worded was answered, in a vending business, by
  shen2026vendingprograms (arXiv 2612.10154; related_work, RQ2 section).
  - There, practice lifts a cold agent, and whether a written program beats the same model playing
    live depends on the model that wrote it.
  - **H3 replicates Shen's question, not his conditions** (D-0162; prof-advisor G1 r6 M-B;
    `docs/H3_practice_feedback_comparison.md`).
    - It asks the question in a different business: a grocery store with joint pricing and ordering,
      scored on held-out stores and windows.
    - It asks it under a weaker practice signal. Shen's practising author is a stronger model with
      coding tools, which gets dozens of scored runs on fixed seeds of one business, can experiment,
      and freezes its best-scoring candidate. Ours is one reflection call of the same model, after six
      one-shot summaries from six different dev stores, with no score, no experiment and no keep rule
      (9.7).
    - It asks it under a harder transfer: held-out stores and windows, where Shen uses held-out
      seeds of the same business.
    - The paper presents it as a short replication paragraph, cites Shen as having answered the
      question, and shows the memo's table or names its rows.
  - If practice or code does not help here, the paper contrasts the result with Shen's. It names
    three candidate reasons, each labelled exploratory, in this order (D-0156, D-0162; prof-stats G1
    r5 M2):
    - for C3.1, the practice conditions. They include the summary's design: its profit compares SKUs
      and cost terms within one episode, but not playbooks across practice episodes, which run on
      different dev stores (9.7);
    - the harder transfer;
    - the change of business.
  - **What C3.1 cannot separate** (D-0156; prof-advisor G1 r5 m1, prof-stats G1 r5 m6). The summary
    gives per-SKU sales, sold-out shares, prices and profit from the dev worlds, and SKU labels are
    stable across worlds (D-0047). This is observed information, not leakage. A playbook can carry
    it into the test worlds, as PPO carries item knowledge from train worlds. So C3.1 cannot tell a
    better strategy from remembered dev-world item facts. Beside C3.1 the paper reports the number of
    distinct SKU labels (S01 to S50) that the frozen playbook names, counted at its freeze (10.10,
    T6.0). It is descriptive.
  - **What each practising agent saw** (prof-advisor G1 r5 m4). The replication paragraph sets 9.7's
    practice signal beside what Shen's practising agent saw. 9.7's signal is book-value profit and
    per-SKU accounting, with no score and no per-day trace. literature-scout recorded Shen's side in
    `docs/H3_practice_feedback_comparison.md`. It is read from shen2026vendingprograms, and from the
    benchmark's source at commit 08c5a42, which the memo marks as not confirmed to be the one Shen
    ran.
- **Wording.** RQ2 stays as PLAN.md words it (D-0072).
- **The narrower question stays secondary** (D-0072). The comparisons that would answer
  related_work's narrower RQ2 question are pre-registered as secondary set S2 (section 7.5). They are
  not promoted to confirmatory: on 6 to 24 pairs they would add low-powered tests and dilute the
  paper.

### H4 (confirmatory; RQ3): the break-even under shift

- **Unit.** A family-direction `(f,d)`: one shift family moved in one direction. There are nine in
  H4 (section 8.1). `k = 9`, so `α = 0.025/9` per test.
- **Curve.** `A_j = Δ̄(ppo, heuristic; P_shift(f, m_j))` for `j = 0` (no shift) to `J`, the
  outermost level (8.4). The reference arm is `heuristic`, as RQ3 words it. The same analysis
  against `pto` is secondary (S4).
- **H4a: does the advantage change with shift?** This part is direction-free, and independent of
  C2.1 (prof-advisor G1 M1, D-0084).
  - For each family-direction, the sign-flip test of 7.2 is applied to the per-pair slopes `γ_p`
    (8.4) in both directions, each at `α = 0.025/9`.
  - If the lower test rejects, **"the trained policies' advantage over the tuned heuristic declines
    as `<family>` moves `<direction>`"**. If the upper test rejects, **"...rises"**. If neither does,
    no change was established.
  - H4a needs no nominal advantage, so it gives RQ3's first half, "how each arm's advantage changes",
    a confirmatory answer even when H2 fails or is not distinguished.
  - The "declines" side of H4a is the same test as H4's condition 2 below. H4a adds only the "rises"
    side. Across the 9 family-directions, the rate of any false directional slope claim is at most
    0.025 in each direction.
- **H4b: the break-even.** The rest of this section is RQ3's second half, conditional on a nominal
  advantage. "H4" without a letter means H4b where the two differ.
- **What support means.** H4 is supported for a family-direction when the advantage existed at a
  practical size, declined, and **fell below `δ`** by the outermost level. That is the testable
  meaning of "the advantage has gone". It is **not** a claim that the advantage reached zero. That is
  read from the curve, a description (category B, 8.5). The paper never words H4's support as "reached
  zero" (prof-stats N-M3).
- **Supported for `(f,d)`** if all three hold:
  1. **the advantage exists without shift, at a practical size:** H2 supports `ppo` against
     `heuristic` (C2.1), and C2.1's estimate `Δ̄` is at least `δ`. This is the only nominal test; H4
     has no second one (8.4);
  2. **it declines:** the one-sided test that the per-pair slope is negative (8.4) rejects at `α`;
  3. **it has fallen below the smallest difference of interest by the outermost level:** the
     one-sided test that `A_J < δ` (8.4) rejects at `α`.

  The three tests are an intersection-union block for each family-direction, so no adjustment is
  made inside it. The `k = 9` adjustment covers the nine family-directions.
- **If C2.1 is supported but its estimate is below `δ`,** H4 cannot be supported for any
  family-direction: an advantage that was never of practical size cannot "fall below" it. The paper
  prints "the nominal advantage was itself below `δ`", and reports the curves and categories
  descriptively.
- **Counts against**, for a family-direction:
  - condition 1 fails: no advantage of practical size at zero shift, so H4's question does not arise;
    categories R or U apply where C2.1 is not supported (8.5);
  - condition 2 fails: the advantage did not decline;
  - condition 3 fails: the advantage was not shown to fall below `δ` within the range. This is
    category N if the curve stays above zero, reported with the sentence fixed in 8.6.
- **Locations are descriptive.** Where the point-estimate curve crosses zero (category B, 8.5) is an
  estimate with an interval. It is never a condition for support.
- **Summary.** The paper reports how many of the nine family-directions are supported, and how many
  fall in each category. It makes no claim that "H4 holds overall" beyond those counts.
- **Prior.** In pricing and inventory, a policy built on a moderately wrong model often loses little.
  The nearest retail precedent tested two levels per family and found no break-even (related_work,
  RQ3 section and sec. 5, item 4). "No break-even within the pre-registered range" is therefore a
  likely and acceptable outcome. Its wording is fixed in 8.6.
- **The lead-time direction leans towards support by design, and stays confirmatory** (D-0153;
  prof-rl G1 r5).
  - Every book and true lead time in training is 1 day, so no order is outstanding at any training
    observation (env_spec L20).
  - The trained policies hold the `pipeline` inputs at their fixed, empty value (4.3), so they
    cannot have learned to count stock on order. H* counts it by formula (4.10). If the frozen
    configuration's fixed feature map builds an inventory position from `pipeline`, the policies
    read stock on order through it and the lean is smaller. T3.6's record of the frozen
    configuration says which (4.3, D-0159).
  - So part of any decline along lead time is built into the design, before any data.
  - H4's summary counts are given with and without lead time up (8.6, D-0161).
  - It stays confirmatory because RQ3 asks how wrong the simulator can be before its trained policy
    stops paying, and a simulator with a wrong lead time yields exactly such a policy. H1 is kept
    confirmatory with an expected result on the same ground.
  - 8.6 prints the lean beside the result.

### H5 (stretch; RQ4): the fine-tuned small model

- Runs only if G4 keeps the tier (D-0011). It is the first item in the scope cuts (10.9, D-0076). If
  the tier is dropped, the paper says "not run" and gives the decision ID.
- **Claim.** This fine-tuned small model (one trained adapter) closes more of the gap than its
  untrained base, and than each prompted model.
- **Comparisons**, on `P_LLM`: `Δ̄(sft-small, sft-base)`, and `Δ̄(sft-small, llm-X)` for each prompted
  model (an intersection-union block, counted once). `k = 2`, so `α = 0.0125`.
- **Supported** if both reject. **Counts against**: either does not.
- **At six pairs** it cannot be supported (smallest p-value 1/64), and it is reported as descriptive.
- Disclosure: this tier is trained after the tier-1 and LLM test results exist (10.1). The paper says
  so next to every H5 number.

### Exploratory work

Anything not listed in section 7.5 is exploratory. Its file names start with `exploratory_`, its table
and figure captions say "exploratory", and it never appears in the abstract.

## 2. Environment

`docs/env_spec.md` (T1.6) defines the store and is frozen with this protocol. Under D-0043 it owns how
the simulator works: the order of events, state, observation, action validity and clipping, costs and
accounting. This protocol cites it and does not restate it. The experiment uses 50 SKUs and 180-day
episodes (env_spec P01, P02).

This protocol adopts the spec's decisions where they touch the experiment:

- D-0046, which superseded D-0031 (accounting, truncation at day 180, no day index or episode length
  observed);
- D-0047 (fixed SKU positions);
- D-0032 option (c) (shifts change true values from the first prehistory day; section 8.3 explains why
  option (b) is not needed);
- D-0033 (**no cash floor**; section 5.3);
- D-0034 (the per-SKU fallback, which section 9.4 completes with call-level rules);
- D-0035 (independent SKUs);
- D-0093, which superseded D-0083, and through it D-0070, D-0045, D-0065 and D-0069. It covers
  margins tied to elasticities, the Lerner rule in full, the elasticity sources, the draw, the
  calibration rules of env_spec 5.3, and the margin band's trigger;
- D-0099, which superseded D-0093 in 5.3's candidate set only (the hurdle form is excluded);
- D-0100 (the episode record's per-SKU static profit at each grid index, which S13 reads; and the
  sold-out flag set to 1 on a day that opens with no sellable stock, which H*'s estimation days and
  `pto`'s censoring read);
- D-0082 (the world loader: a sealed world loads only for a run declaring its family; shifted train
  and dev worlds keep their base family);
- D-0036 (labels at G1, values at G2).

Section 16 lists the points where env_spec must still change to match this protocol. They are resolved
before the freeze.

## 3. Data, stores, SKUs, windows and worlds

The rules below are written for M5, and each has a general form. Whether M5 can be used is open under
Q-020 (D-0026). Section 14 says what changes if Hari chooses a fallback.

### 3.1 Hash ordering

Several rules below pick items "in hash order". For a label `L` and an ID `x`, `h(L,x)` is the SHA-256
of the UTF-8 string `prereg-v1|L|x`, written as lowercase hexadecimal. Items are sorted by `h`
ascending. Any analyst can reproduce the order with any tool. No random number generator is involved,
so no library version can change it.

### 3.2 Stores

Group the stores in the registered data by state. M5 has 10 stores in 3 states (Competitors' Guide, as
quoted in `docs/data_licence_memo.md` sec. 3). Within each state, sort the stores by `h(store, id)`.

- **Test:** the first store of each state.
- **Reserve:** the second store of the state with the most stores. Ties go to the state code that
  comes first alphabetically.
- **Train and dev:** every other store.

For M5 this gives 3 test stores, 1 reserve store and 6 train-and-dev stores. T2.6 writes the
assignment, the hashes and the per-state counts into its run output. T2.1 checks the per-state counts
against the guide.

### 3.3 Windows

Number the days of the data 1 to `T`. Windows are 180 days long, do not overlap, and are placed
backwards from the last day:

| Period | Days | M5 (`T` = 1,941) |
|---|---|---|
| test window 1 | `T-359` to `T-180` | 1,582 to 1,761 |
| test window 2 | `T-179` to `T` | 1,762 to 1,941 |
| gap (unused) | `T-387` to `T-360` | 1,554 to 1,581 |
| dev window | `T-567` to `T-388` | 1,374 to 1,553 |
| gap (unused) | `T-595` to `T-568` | 1,346 to 1,373 |
| train window `i` (`i` = 0, 1, ...) | `T-775-180i` to `T-596-180i`, while the start is after day `7 R_ref` | 6 windows: 1,166-1,345, 986-1,165, 806-985, 626-805, 446-625, 266-445 |

- `T` = 1,941 is the history length the guide states (memo sec. 3). T2.1 confirms it. If the data
  differ, the rule is applied to the real `T`.
- `R_ref` = 26 weeks is env_spec's regular-price window (P08). Each window needs `R_ref` weeks of real
  prices before it, for the list price (env_spec P12), and a 28-day prehistory (env_spec section 8),
  which `R_ref` covers. The M5 window 86-265 fails this, so M5 has six train windows.
- The 28-day gaps keep the dev and test conditions (trend level, season) from sitting next to the
  periods they are compared with.

### 3.4 SKUs

The same 50 items are used in every world. They are chosen by this rule, which never looks at model
fit, price variation or sales in a test window:

1. **Category:** Foods. The simulator is a grocery store with perishables, so shelf life and spoilage
   are meaningful for these items.
2. **Listed throughout:** the item has a price record in every week that overlaps the span from
   `7 R_ref` days before the earliest train window to day `T` (M5: days 84 to 1,941), in every store
   except the reserve. This covers every window and the `R_ref` weeks before it, which env_spec needs
   for the list price (P12) and the prehistory (section 8). For test stores only the presence of a
   price record is read, never sales.
3. **Sold often enough:** on the train windows of the six train-and-dev stores, pooled, at least 10% of
   item-store-days have non-zero sales.
4. **Strata:** rank the eligible items by total unit sales over those train windows and stores, and
   split the ranked list into five groups of equal size (`numpy.array_split`, highest volume first).
5. **Pick:** from each group take the 10 items with the smallest `h(sku, item_id)`.

The strata keep slow and intermittent sellers in the store, as a real grocery assortment has them; the
top 50 sellers alone would be an easier store for every arm. If fewer than 50 items are eligible, all
are used and the shortfall is a deviation (section 12).

**Positions.** The 50 chosen items are sorted by `h(sku, item_id)`, and the `i`-th item is SKU
position `i` in every world. env_spec fixes positions across worlds this way (section 10, D-0047).

### 3.5 Worlds

A world is a store, a 180-day window and a parameter draw.

| Family | Stores | Windows | Draws per store and window | Count | Used for |
|---|---|---|---|---|---|
| train | 6 train-and-dev | the 6 train windows | 1 | 36 | PPO training; inner optimisation of the classical arms |
| dev | 6 train-and-dev | the dev window | 1 | 6 | tuning, prompts, practice, pilots |
| test | 3 test | the 2 test windows | 2 | 12 | one official campaign per arm |
| shift | the 12 test worlds with one family moved | as test | as test | 12 per level: 28 levels before 8.2's extension rule, 30 at the G1 values (360 worlds), as T2.6's extension decision records (8.1, 8.2) | transfer study |

- **A parameter draw** is one draw from the calibration's stated uncertainty in that store-window's
  demand parameters (env_spec section 15.1, as T2.4 defines it), seeded from the world key as env_spec
  section 13 says. For elasticity, the draw is env_spec 5.2 step 4's ratio `r` on the chain-wide
  estimate (D-0093, which superseded D-0083, and through it D-0070, D-0065 and D-0052). In short,
  and the spec governs: `data` and `weak` SKUs are drawn, by one truncation per SKU through a
  shared department score; band-edge and wrong-sign SKUs have `r = 1`.
- **What the draw reads.**
  - **It comes from the one specification selected by env_spec 5.3's criterion,** among 5.3's
    candidates, on 5.3's holdout. 5.3 fixes all of these before T2.4 reads any M5 sales (D-0093,
    and D-0099 for the candidate set; prof-stats G1 M3). They are:
    - the rule for suspect stockout runs;
    - the holdout days;
    - the candidate specifications, including the count family;
    - the criterion.

    T2.4 chooses none of them. Its decision only records what the rule produced.
  - Its standard errors and correlations are env_spec 5.2 step 1's: the selected model's own
    covariance or posterior draws.
  - The fits with and without suspect stockout days, and the unpooled fit, are 5.3's second fits.
    They do not enter the draw. They enter the calibration envelope of 8.2.
- **The margin band is fixed before T2.4 reads any M5 sales.** env_spec 5.2 step 0 states the rule
  and governs (D-0093, D-0043). It covers which band classifies, what T2.5 may use to replace the G1
  default, what each run records, and the G2 check. The protocol adds only two things:
  - P30 is never on section 12's list of values that are not deviations;
  - the lead enforces the order at dispatch (10.1).
- **Nominal operating parameters.** Costs, lead times, shelf lives and case packs (env_spec section
  15.3, T2.5) sit at their nominal values in every world outside the shift family. No world
  randomises them.
- **The spread rule.** Train, dev and test worlds must vary each shift family less widely than the
  innermost shift level. Otherwise the transfer study would measure interpolation, not transfer
  (env_spec section 12).
  - For each SKU, a draw's elasticity ratio `r` must lie strictly inside `(3^(-1/3), 3^(1/3))`, and
    its demand level strictly inside `(2^(-1/3), 2^(1/3))`.
  - How a draw lands inside these limits is env_spec 5.2 step 4's, with no redraw. T2.6 records each
    item's truncated probability mass. The paper reports it as the share of the calibration's
    uncertainty that the nominal worlds leave out, beside env_spec 5.2's third fixed sentence (13.1).
  - The other three families do not vary outside shift worlds.
- **The limits are tied to the innermost shift levels** (env_spec 5.2, D-0093).
  - **If corners are too frequent, the lever is to narrow the limits,** never to raise them. Narrowing
    keeps them inside the innermost shift levels.
  - Widening would answer only a truncated mass judged too large. The limits already sit at the
    innermost levels, as open intervals, so any widening rescales the whole shift grid in that family
    by the same factor (8.2).
  - Either change is a decision under this protocol, made before G2.
- **The spread label.** Stores and windows also differ in level, and that heterogeneity is real.
  - T2.6 labels each shift level "inside" or "outside" the train-world spread. For elasticity and
    demand level, it compares the shifted test world's mean over SKUs of `log|β_i|` (or of `α_i`)
    with the range of the same statistic over the 36 train worlds.
  - Lead time, shelf life and unit cost are always outside.
  - The paper reports every RQ3 result with this label.
- **What the elasticity label means depends on env_spec 5.2's two cases** (D-0093). The paper says
  which case held.
  - **With a department correlation (the loading `w_i > 0`):** the draws of one department move
    together, so the train worlds' mean `log|β|` varies by department-level uncertainty. Two more
    points follow from env_spec 5.2:
    - each SKU's truncation compresses the department shift and never reverses it;
    - the loading is the fitted item-department correlation, so the train-world spread is what the fit
      supports, and no more.

    "Inside the spread" then means a shift no larger than the department-wide misestimates the train
    worlds already contain. The label is read beside T2.4's realised between-world standard deviation
    of each department's mean `ln r`.
  - **When the fit gives no department correlation (`w = 0`):** the draws are independent across SKUs
    and largely cancel in a 50-SKU mean, so the train range is narrow. Nearly every elasticity level is
    then "outside", and the label says little about how far a level lies from what training saw. The
    paper says so beside the label.
- **Leakage rules:**
  - L1. Parameters of train and dev worlds are estimated only from train-and-dev stores' data up to
    the last day of the dev window.
  - L2. **Chain-wide quantities** are estimated only from train-and-dev stores' data, as L1 says, and
    apply to every world, test worlds included, as env_spec defines them. These are the elasticity
    point estimate (env_spec 5.2, step 1), the price bounds (P19, P20) and the case-pack statistic
    (P22). **Item-store quantities of test worlds** (level, trend, seasonal, weekday, event and SNAP
    effects, dispersion) may be estimated from test stores' own data up to day `T`. They are used only
    to build test and shift worlds. Any pooling inside such a fit stays within the test stores. **No
    test-store data enters a chain-wide quantity or a train or dev parameter.** The consequence for
    what "held out" means is stated in 11.2.
  - L3. No training run, tuning loop, prompt, practice episode or policy file reads test-store data,
    test-window data, or a test-world or shift-world configuration.
  - L4. The reserve store is not used at all (3.6).
- **The split test (T2.6)** is a unit test over the world configurations and the calibration run's
  recorded inputs. It asserts that:
  1. test and shift worlds share no store-window and no parameter draw with train and dev worlds;
  2. the dev window and every train window are disjoint, and every window keeps the gaps of 3.3;
  3. the reserve store appears in no world and in no calibration input;
  4. every train and dev parameter, and every chain-wide quantity, was fitted only on train-and-dev
     stores' rows dated on or before the last dev day (L1, L2);
  5. the SKU rule (3.4) read no sales row of a test store or of the reserve store;
  6. no draw lies outside the spread rule's limits.

  Test and shift configurations are sealed at G2.

### 3.6 The reserve store

The reserve store's data are not fitted, plotted, summarised or used in any run before G7. After G7, a
reviewer-requested check may use it only through a decision that Hari approves, and every result from
it is labelled post hoc.

## 4. Arms, budgets, seeds and world lists

### 4.1 The arms

The table gives every arm's tuning budget, training or inner budget, campaign, pairs and the number of
test episodes. Campaign names are fixed: `tier1-v1`, `llm-v1` and `shift-v1`, plus `sft-v1` for the
stretch tier.

| Arm | What it is | Tuning budget on dev | Training or inner budget | Test campaign and pairs | Test episodes |
|---|---|---|---|---|---|
| `naive` | list price every day; one-for-one replenishment in whole cases (4.5) | 0 | 0 | `tier1-v1`, `P_test` | 120 |
| `heuristic` | class H* (T3.1): base-stock or (s,S) ordering on the inventory position, with markdowns triggered by expiring stock and an optional overstock trigger. Per-SKU values are formulas of observed fields; 30 attempts tune at most 15 shared parameters. Defined in full in 4.10 | 30 attempts | at most `E` store-days per attempt, train worlds only | `tier1-v1`, `P_test` | 120 |
| `pto` | a predict-then-optimise planner (T3.2): a rolling-horizon plan, re-solved every day, that maximises expected profit against the forecast distribution of demand, with prices (markdowns included) and orders planned jointly, and a censoring-aware forecast. Defined in full in 4.9 | 30 attempts | at most `E` store-days per attempt, train worlds only | `tier1-v1`, `P_test` | 120 |
| `ppo` | single-file PPO, shared per-SKU policy (T3.4) | 30 attempts | `E` store-days per training run, train worlds only | `tier1-v1`, `P_test`, 10 seeds | 1,200 |
| `pac-A` (`pac-B`) | model A (B) writes `agents/pac/policy.py` in a scripted loop (9.8); no model calls at test | 30 iterations | none | `tier1-v1`, `P_test` | 120 each |
| `llm-A`, `llm-B` (`llm-C`) | prompted model, one call per simulated day (9.3) | baseline plus 8 attempts | none | `llm-v1`, `P_LLM` | `|P_LLM|` each |
| `llm-A-practice` | `llm-A`'s frozen prompt plus a playbook written over 6 practice episodes (9.7) | 0 | 6 dev practice episodes | `llm-v1`, `P_LLM` | `|P_LLM|` |
| `sft-small`, `sft-base` (stretch) | an open model of 8B parameters or fewer, LoRA with GRPO (T5.1), and its untrained base | at most 8 dev configurations (4.6) | GPU spend within the cap | `sft-v1`, `P_LLM` | `|P_LLM|` each |
| `oracle` | the model-oracle (T3.3): a reference policy that knows the world's true parameters, the day and the horizon, but not the future shocks. Not a bound on full-size worlds (4.5) | none | none | `tier1-v1`, `P_test` | 120 |
| `hindsight` | the hindsight bound (T3.3): knows the episode's shocks; its reported value is the solver's proven bound (4.5) | none | none | `tier1-v1`, `P_test` | 120 |
| `oracle-list` | the list-price oracle (T3.3; D-0073): the model-oracle with every price held at list, so only its orders are planned. A reference, used only for the pricing share (5.6) | none | none | `tier1-v1`, `P_test`; and the dev pilot (10.1) | 120 |
| `ppo-ref` | the frozen PPO configuration retrained inside a shifted family (8.8) | 0 | `E` store-days per run | `shift-v1` | section 8.8 |

Arms in parentheses run only if the cost rule (9.6) keeps them and, for `llm-C` and `pac-B`, if Hari
names enough models at G1.

**Campaigns and the test-world count.** A retry under 10.4 is another run inside the same campaign.
The harness counts test-world campaigns per arm, not runs (`tools/harness.py`, the official-run check
and check C14). Shift worlds are a separate world family (`--worlds shift`), outside the test-world
count. Both are therefore within the one-campaign rule.

- **"One official evaluation per arm"** (PLAN.md section 4) means one pre-registered campaign per arm
  and world family. Inside `tier1-v1` an arm has its free-regime runs, its S8 constrained-regime runs,
  and any 10.4 retries. The paper states the runs per arm (prof-rl G1 minor).
- **What tells a retry from a second look** is the uniqueness key of 7.1 (prof-rl G1 M3).

**The seal on test, shift and variant worlds** is not fully enforced by the harness (prof-rl r2,
prof-rl G1 B1).

- C14 flags non-official runs only when they declare `--worlds test`. No check or policy entry covers
  `--worlds shift`.
- The harness's test-world checks key on the declared `--worlds`. So an official run that declares
  another family, or none, is not counted as a test evaluation, even if it loads a test world.
- Storing the configurations under the frozen test-worlds paths would not change that, because C14
  reads the world family a run declares, not the files it loads.
- Closing this inside the harness needs a change to `tools/harness.py`: C14 treating `shift` like
  `test`, and counting official runs by the world family they load. That is Hari's to make. The lead
  puts the question to him before G2.

Until then, three controls hold the seal, and the paper reports the third:

1. **The loader refuses** (env_spec 14.7, D-0082; prof-rl G1 B1).
   - A test world loads only when the run kind is `official` and `HARNESS_WORLDS` is `test`.
   - A shift or variant world loads only when the kind is `official` and `HARNESS_WORLDS` is `shift`.
   - Train and dev worlds, shifted or not, load for runs declared `train` or `dev`.

   env_spec 16 item 16 tests it, and T2.2 tests:
   - an official run declared `--worlds dev`, or with `--worlds` omitted, that tries to load a test
     or shift world, and is refused;
   - that an arm's own process cannot set or change the variables the loader reads. The arm runs as a
     separate process (4.7), and the runner, which holds the simulator (env_spec 14.5), sets the
     loader's view before the arm starts;
   - that a scratch run outside `./h run exec` cannot load a test, shift or variant world.
2. **The files are frozen.** Test, shift and variant configurations are under the `test-worlds`
   freeze (T2.12), so check C6 fails if any of them changes.
3. **A named audit.** The integrity-auditor lists from the ledger and the run folders:
   - every run with `worlds = shift` whose kind is not `official`;
   - every non-official run whose configuration hash matches a sealed test, shift or variant
     configuration;
   - **every run, of any kind, whose episode records show a `declared_worlds` that does not match
     the `world_family` loaded, as env_spec 14.7 defines a match** (prof-rl G1 B1; env_spec 14.3
     carries both fields);
   - every run whose episode records carry a shift factor on a train or dev base, other than
     `ppo-ref`'s training and the bite check of 8.9 (8.8);
   - every run that built an arm view with `train=True` on a small configuration (env_spec 14.5,
     14.6) whose parameters are copied from a dev, test, shift or variant world, found by comparing
     its configuration with theirs (prof-rl G1 r5 minor). 4.3's "train worlds only" forbids it, and
     the view's own refusal does not catch it.

   The audit runs at each `./h freeze add arm:*`, before T3.7, before T6.1, and again before G6.
   A leak into tuning would happen before an arm freezes, so the freeze-time audit catches it before
   any test result exists. Each list must be empty. The paper reports the counts. A non-empty list is
   a deviation (section 12), and the affected arm's tuning is examined for leakage.

### 4.2 Tuning attempts

A tuning attempt is one registered `tune` run in a `lab-autoresearch` loop.

- **Attempt 0** is the arm as first written, before any dev evaluation of it. Attempts 1 to `N` make
  one change each, to the arm's one editable file only.
- **The evaluator** for every arm without model calls is `experiments/evaluate.py`. It is read-only
  during the loops. It plays the 6 dev worlds with dev seeds 1000 to 1004, full length (30 episodes).
  Its metric is the mean NS over those episodes, using naive and oracle runs on the same dev pairs.
  Language-model arms use the evaluator in 9.5.
- **The keep rule** compares attempt `i` with the version currently kept, on the evaluator's own
  pairs. Let `d_e` be the paired difference in NS on evaluator episode `e`, and `m_i` the mean of the
  `d_e`. Attempt `i` is kept if and only if `m_i > c`, where `c` is the noise threshold for that arm:

  | Arm | `c` | Why |
  |---|---|---|
  | `heuristic`, `pto`, `pac` | `2 · sd(d_e) / √30`, from the attempt's own 30 paired differences | the comparison is paired on the same shocks. What can mislead is an improvement specific to these 30 episodes, and its standard error is on exactly this scale |
  | `ppo` | `2 · sqrt( sd(d_e)² / 30 + 2 σ̂²_train )`, where `σ̂²_train` is the sample variance of the three pilot seeds' dev scores (T3.5) | two training runs differ by training noise even with the same seed and a small change; `2σ²_train` is the variance of that difference |
  | `llm-*` prompts | 0 | 9.5 |

  A classical arm whose inner fitting uses randomness fixes the fitting seed at 0 for every attempt.
  It then also adds `2 σ̂²_fit`, from three fits of the attempt-0 file (by the hash below) with
  fitting seeds 0, 1 and 2, exactly as PPO adds its training term.

  This replaces the noise band of the `lab-autoresearch` skill for this experiment. The skill's band
  was the range of three evaluations on different seed sets, which is not on the scale of the paired
  comparison it gates.
- **The full budget is used.** An arm stops before `N` only if:
  1. three attempts in a row crash for the same reason; or
  2. the score looks implausible: a dev score above 1, an improvement of more than 0.25 over the kept
     score in one attempt, or `NS_h` above 0.95 on any dev pair.

  The second case triggers a red-team audit, not a discard. The loop resumes with the remaining
  attempts once the audit closes; a simulator bug found by the audit is handled under 10.6.
- A crash counts as an attempt. Unused attempts are reported.
- For `heuristic`, attempts 1 to 5 run in the Phase 2 pilot (10.1). They count towards its 30, and
  its loop in T3.6 continues from attempt 6.
- A tuning attempt may change only the arm's editable file. It never changes the evaluator, the world
  sets, `E` or the keep rule.
- **Attempt 0 is fixed by hash** (prof-rl G1 r2 B3, D-0095).
  - For every arm, the attempt-0 file is committed, and its SHA-256 recorded in a decision, before
    that arm's first dev-world run that writes a score. For `heuristic` that run is in the pilot
    (T3.3a), and for `ppo` it is T3.5's pilot (4.3).
  - Every dev-world run of attempt 0 records that hash, including the three fits behind `σ̂²_fit`.
  - The integrity-auditor's audit at each arm's freeze checks that the arm's attempt-0 runs carry the
    recorded hash.
- **Before attempt 0, no arm is scored on dev worlds** (prof-rl G1 B2; option (a)). This keeps the
  30-attempt budget, and the H2 headline "under equal, logged tuning budgets", true.
  - **Development uses train worlds** and env_spec 14.6's small configurations. PPO trains on train
    worlds, but its T3.5 pilot scores dev checkpoints (4.3). That pilot is not development: it is the
    first evaluation of PPO's attempt 0, fixed by hash before it starts (above; 4.3).
  - **A dev-world run before attempt 0 is plumbing only.** It may show its author whether the code
    runs, how fast, and whether it crashes. It computes no NS and no profit-based score, and its
    `result.json` holds no score field.
  - **The cost pilot** (T4.3) runs on a train world, not a dev world, for the same reason (9.6).
  - **T2.8's sanity ladder** (random, naive and a simple base-stock policy) runs on train worlds for
    the same reason. Under D-0081 the protocol governs T2.8's text, which says dev worlds. Until Q-024,
    its text should become "...run on train worlds through registered runs and rank in that order".
  - **The integrity-auditor checks this at each arm's freeze.** The audit lists every dev-world run
    of that arm, and of its author, made before the arm's attempt 0. It confirms that none of them
    wrote a score. A run that did is a deviation (section 12), and the arm's tuning record says so.
  - **Every pre-attempt run is reported.** Each is a registered run, and the budgets table (13.1)
    reports their count and store-days by kind and world family, next to the tuning attempts.

### 4.3 Equal simulator budgets, and PPO specifics

- **Store-day:** one simulated day of one store, all SKUs. It is the unit of simulator budget for
  every arm.
- **`E`, the per-attempt training budget,** is fixed at T3.5, before the pilot, from measured
  throughput only. It is the largest budget for which one training run of PPO's attempt-0
  configuration finishes within 8 hours on the machine recorded in the T3.5 decision, rounded down to
  a multiple of 10,000 store-days. Thirty sequential attempts then fit in 10 days.
- **Flatness.** During training, dev NS is evaluated at 20 evenly spaced checkpoints on seeds
  1000-1004. Let `Δ_flat` be the mean of a seed's last 5 checkpoints minus the mean of the 5 before
  them.
  - The curve is **flat** if `|Δ_flat| < δ/2`. It is **not flat (rising)** if `Δ_flat >= δ/2`, and
    **not flat (falling)** if `Δ_flat <= -δ/2`.
  - **Why `δ/2`.** The threshold is about the curve's own drift. A curve that moves less than half
    the smallest difference of interest over the last quarter of training cannot change any
    comparison's practical conclusion by continuing. The between-seed range is a different quantity,
    and it was the wrong scale for this.
  - If any of the three pilot seeds is **not flat (rising)** at `E`, `E` is doubled once, without a
    further check. A falling seed does not change `E`: more training does not cure a collapse. It is
    reported as an instability.
  - The paper calls PPO "converged" only if all 10 final seeds are flat. Otherwise it says how many
    were rising, flat and falling.
- **PPO's T3.5 pilot is the first evaluation of its attempt 0** (prof-rl G1 r2 B3, D-0095). The pilot
  scores dev worlds, so attempt 0 is fixed before it, under 4.2's hash rule:
  - **What runs.** T3.5 trains the attempt-0 file, whose hash was recorded before T3.5's first run, at
    training seeds 0, 1 and 2 (section 6), with the dev checkpoints above.
  - **It runs once.** A rerun is allowed only for an infrastructure failure under 10.4, with its
    prior ledger note. A poor or puzzling curve is never a reason.
  - **T3.6's attempt 0 is that file, by hash.** Its dev score is the pilot's seed-0 run. If the
    flatness rule doubled `E`, its dev score is instead a fresh seed-0 run of the same file at the
    doubled `E`.
  - **Nothing changes between them.** Between T3.5 and T3.6's attempt 0 the configuration does not
    change. Any change is attempt 1, under 4.2's rules.
  - **The audit checks it.** At PPO's freeze, the integrity-auditor checks that T3.5's runs and T3.6's
    attempt 0 carry the hash recorded before T3.5.
- **Parity.** `heuristic` and `pto` may use up to `E` store-days per attempt on train worlds for their
  own parameter fitting, and record the count in `result.json` as `store_days_used`. That fitting goes
  through env_spec's arm view (14.5): observations and rewards only, no episode record and no
  privileged channel, exactly as PPO trains. Dev worlds reach any arm only through the evaluator.
- **PPO training:**
  - train worlds only, with no extra parameter draws and no shifted parameters. A policy trained with
    domain randomisation would be a different study;
  - the policy is feed-forward over the current observation, unless a kept tuning attempt makes it
    recurrent. The frozen configuration records which, and 4.8 reports it;
  - tuning attempts use training seed 0;
  - **the final policy is the frozen configuration trained with seeds 100 to 109 (`K` = 10)** at
    budget `E`. These seeds are new, so the final policy carries no selection on the tuning seed's
    luck. `K` is fixed rather than set by a rule: a standard deviation from three pilot seeds is too
    imprecise to decide it, and the attempt-0 configuration it would read is not the tuned one;
  - the frozen arm is all 10 final checkpoints, as they stand at the end of training. There is no
    checkpoint selection and no early stopping;
  - at evaluation the policy takes its deterministic action (the mode), unless a kept tuning attempt
    changed this. The frozen configuration records which.
- **Inputs that the design fixes are held at their fixed value** (D-0159, which supersedes D-0152;
  prof-rl, prof-stats and prof-or G1 r6 blocking).
  - **"Unshifted, unvaried" means three things here** (D-0167, which supersedes D-0159 in this term's
    scope only; prof-or G1 r7 B1, prof-stats G1 r7 M1): no shift level, no S9 variant, and the free
    pricing regime. S8's constrained-regime episodes are therefore varied for this rule, although
    they run on unshifted test worlds. Every use of the term in this protocol and in env_spec means
    this (prof-or G1 r8 n3, prof-stats G1 r8 m2).
  - **The held set `C`.** `C` is defined by env_spec's rules, not by what a run happened to see:
    - **What counts as an input.** A network input is taken after attempt 0's fixed, non-learned
      feature map, if it has one, and before any normaliser or learned layer.
    - **The condition.** The input is in `C` if env_spec's rules fix it at one value on every
      observation, for every action sequence, of every world the run trains on, and of every
      unshifted, unvaried world (train, dev and test).
    - **Features.** An input built only from such fixed fields is fixed. An input that reads any
      other field is not.
    - **Layouts.** Under the shared per-SKU layout that 4.1 registers, a per-SKU input is in `C`
      only if the rules fix it at the same value at every SKU position. T2.6's list (10.10) records,
      per field, SKU position and bin, what the rules fix, so `C` follows mechanically for any layout.
  - **At the G1 values**, under the shared per-SKU layout with no feature map, `C` is:
    - every `pipeline` bin, empty at every observation when lead times are 1 day (env_spec L20);
    - `lead_time`;
    - `order_fee`, `holding_rate`, `disposal_rate` and `pricing_regime`.

    Inputs that depend on the data or on the actions are never in `C`: list price, unit cost,
    capacity, the histories, the calendar, and stock by age wherever the rules let it vary.
  - **The hold.** At every evaluation, each input in `C` is set to its fixed value. The hold acts on
    the feature map's un-normalised outputs, before any normaliser, so a normaliser's statistics never
    see a held input move. The feature map runs on the unheld observation. Only its outputs in `C`
    are held: `pipeline` passed through, or a feature built only from fixed fields, such as total
    stock on order. A feature that also reads an unheld field, such as an inventory position, is not
    held (prof-rl, prof-stats G1 r7 minors; prof-or G1 r8 n1).
  - **Why.** An input that is constant in training gives its first-layer weights no gradient, and a
    normaliser's statistics no spread. When it then moves, its effect on the action is set by the
    initialisation, a normaliser's epsilon or its clip, not by training. No dev score can show this.
    Held at its fixed value, it has no effect. `C` holds only what the design fixes, so it is the same
    for every seed, and it never hides stock or a price on any unshifted, unvaried world. At the
    lead-time levels it does hide the stock on order, by design (below; prof-advisor G1 r7 m1).
  - **Where it acts.** By construction it acts on no unshifted, unvaried world, so neither tuning,
    nor the pilot, nor H1 and H2 can see it. At the G1 values it acts where the design moves an input
    in `C`:
    - the lead-time levels (`pipeline`);
    - S8 (`pricing_regime`);
    - S9's holding-rate, order-fee and disposal variants.
  - **What else counts.** Longer shelf lives and S9's case-pack variant move no input in `C` under the
    shared layout, because stock ages and `case_pack` vary across positions. They would under a
    layout that reads inputs per position. `ppo-ref` trains on shifted worlds, so its `C` leaves out
    what its training moves, such as `pipeline` at lead time +6.
  - **Stock on order through a feature.** If attempt 0's feature map builds an input from `pipeline`
    that varies in training, such as an inventory position, the network can read stock on order
    through it, as H*'s formula does (4.8, 4.10). T3.4 records whether attempt 0's map does. T3.6
    records it again for the frozen configuration, since a kept tuning attempt may change the map.
    T3.6's record is the one that 8.3, 8.6 and H4 read (10.10; prof-advisor G1 r7 m2, prof-rl G1 r7
    minor).
  - **Inputs that one run's training never moved.** These are a property of the frozen policies,
    not of the design, so they are recorded and counted, not held.
    - The trainer records, per run, the set `C_run` of inputs outside `C` that took exactly one value
      over the run's training observations. Under the shared layout, it is pooled across SKU
      positions, as `C` is.
    - For each PPO episode the runner writes `held_input_days`: days on which an input in `C`
      differs from its fixed value.
    - It also writes `untrained_input_days`: days on which an input in `C_run` differs from its training
      value. Both are in 5.1.
    - **How an input in `C_run` enters the network when it moves** (D-0168, D-0170; prof-or G1 r7
      M1). It enters as the normalised value it had at the end of training, plus `(x − x_train) / s`.
      Here `x_train` is its single training value, and `s` is its structural scale.
      - `s` is never a spread estimated on training observations. Attempt 0's hashed file fixes it
        per field from env_spec 10's units (prof-rl, prof-stats G1 r8):
        - a count of units: the SKU's `capacity` as its observation shows it. env_spec 8 computes
          that value from each world's own prehistory, so it is observed, not estimated in training;
        - a currency field: the SKU's observed `list_price`;
        - an indicator, a one-hot entry, a price multiplier, a rate or a season term: 1;
        - `day_of_year`: 366;
        - `shelf_life`: 30 days, P36's top;
        - a `price_range` index: 7;
        - a feature-map output: the scale the file derives from its inputs' scales;
        - `order_fee` and `lead_time` need no scale. Both are in `C` by rule (above), so they never
          enter `C_run` (prof-stats, prof-advisor G1 r9 m3).
      - So epsilon and the clip never act on such a move, and an input in `C_run` never counts in
        either clip field of 5.1 (prof-or, prof-advisor G1 r9). At `x = x_train` the input is exactly
        what the network saw in training.
      - **At a dev checkpoint during training** (D-0170; prof-rl G1 r8 major). This covers 4.3's 20
        flatness checkpoints, the T3.5 pilot's, and every tuning attempt's. At checkpoint `k` the
        evaluator holds `C` as always, and takes `C_run` and `x_train` over the training observations
        up to `k`. It uses the normaliser as it stands at `k`, with the same scales. The
        substitution's base term is then the normalised value at `k` (prof-rl G1 r9 minor).
        - The final checkpoint's evaluator is therefore the frozen arm's, and every point of a curve
          comes from one rule.
        - T3.4's cross-check wraps the single-file PPO and the library PPO in this same evaluator.
      - **Inputs that varied rarely in training** took two or more values, so they are outside
        `C_run`. They are neither rescaled nor counted as untrained, and a move then meets their
        small estimated spread. So the runner also writes two clip fields (5.1; D-0172):
        - `clip_input_days`: days on which any network input outside `C` and `C_run`, after the
          normaliser, sits at the normaliser's clip;
        - `clip_input_days_by_field`: for each env_spec 10 field, and each feature-map output, the
          clipped input-days and the input-days.

        These count clipping. A rarely-varied input that is clipped is one cause, and clipping of
        inputs that varied often is another. So they give an upper bound on how often a rarely-varied
        input was clipped. A move that stays inside the clip is not counted, so the fields are silent
        on it, and they do not measure the artefact (D-0175; prof-advisor G1 r10 B, prof-stats G1 r10
        m1, prof-or G1 r10).
        - **Every attempt clips, at most at 10** (prof-rl G1 r9 major, r10 major; D-0175). Any tuning
          attempt's normaliser, attempt 0's included, that divides by a spread estimated from
          training must clip, at no more than 10 normalised units. T3.4 and T3.6 record its clip,
          T3.4 tests the bound, and T3.6's freeze check confirms it for the frozen configuration.
        - **No evaluation updates the normaliser** (prof-rl G1 r9 minor). At every checkpoint, pilot,
          cross-check and official run, the normaliser's statistics stay as they stand at `k`, or at
          the end of training. A library normaliser that would update by default is set not to, and
          T3.4 tests this on both implementations.
      - How the other inputs outside `C` are normalised is attempt 0's choice, with its constants in
        the hashed file.
      - T3.4 records the scales and the normaliser's constants (its epsilon and clip), and T3.6
        records them again for the frozen configuration.
  - **Consequences, fixed now.** In `tier1-v1`, the shares and the sentences beside C2.1 are computed
    on C2.1's own episodes only: `P_test`, the free regime, evaluation seeds 0 to 9 (D-0167). In S8,
    PPO's held-input days are expected on every day, by design. They are reported with S8, with S8's
    untrained-input and clip-input shares.
    - **The S8 check** (prof-advisor G1 r8 m2, r9 m1; D-0176; prof-or, prof-stats G1 r10). A PPO
      episode in S8 whose `held_input_days` is below its days means the constrained regime failed to
      reach the held input. That has three possible causes, each with its own route.
      - **The observation.** Before G2, test-engineer's T2.3d test checks, on a constrained-regime
        small configuration, that every observation's `pricing_regime` is 1. If that test, or a check
        of S8's recorded observations, shows the observation at fault, it is a simulator bug under
        10.6, which applies in full: every official run is redone, and tuning made under the faulty
        version is stale unless 10.6's reviewed decision says otherwise. The paper reports: "In `<n>`
        of S8's episodes the observation did not show the constrained regime on every day; the
        simulator was fixed under 10.6 and every official run was redone (`<decision>`)."
      - **The feature map's mapping, or the runner.** Otherwise the fault is fixed under this
        section's recorded-bug-fix rule, reported with S8 and listed as a deviation. S8's comparisons
        stay those of the frozen arm. The paper reports: "In `<n>` of PPO's S8 episodes the held
        regime input did not register the constrained regime on every day, through a fault in `<the
        feature map | the runner>`; S8's comparisons are those of the frozen arm (`<decision>`)."
    - **A held-input day on an unshifted, unvaried world is a bug** (in T2.6's list, the feature
      map's mapping or the runner).
      - Found before any test run, it is fixed under this section's recorded-bug-fix rule: a ledger
        note names the commit and the bug before the rerun. Every affected PPO run is then rerun from
        the fixed code, and the number of such events is reported.
      - Found in `tier1-v1`, it is reported beside C2.1 with this sentence: "On `<share>` of their
        test observations, an input that the design fixes differed from its fixed value
        (`<inputs>`); the trained policies did not see the difference." It is listed as a deviation,
        and H2's test stays the test of the frozen arm.
    - **The untrained-input and clip-input shares** (`untrained_input_days` and `clip_input_days`
      over episode days) are reported for the T3.5 pilot, S7's dev runs, `tier1-v1`, each shift level,
      S8 and S9. Each is pooled, and is also given for each training seed, 100 to 109 (prof-stats G1 r7
      m2, r8 m1). The clip-input share is also given per field, as input-days, from
      `clip_input_days_by_field`.
    - **The reference, and how it is read** (D-0174, which supersedes D-0172 in this part; all four
      professors and the integrity-auditor, G1 r10).
      - **The source.** `<dev share>` is always the frozen arm's share on S7's dev pairs: the 6 dev
        worlds, evaluation seeds 1000 to 1004, training seeds 100 to 109, pooled and per training
        seed. The same frozen checkpoints, normaliser and clip run there as at test. The T3.5 pilot's
        shares come from attempt 0, perhaps under another normaliser, so they are reported with the
        pilot and are never the reference.
      - **What dev is.** The dev worlds are the train stores on a later, disjoint window with a new
        parameter draw (3.3, 3.5), so they are not in-distribution, and the dev share can itself hold
        the artefact. That holds for the calendar inputs too: the disjoint dev window can move a
        calendar input that training never or rarely moved, and the per-field breakdown shows which
        fields carry the clipping.
      - **The reading is descriptive.** A test share near the dev share means no more clipping at
        test than on that held-out window. It does not separate the artefact from clipping training
        saw. The excess over it is clipping that the new store and window, or the shift level, added.
        No threshold is set. The paper prints both shares with the per-seed range, and draws no
        conclusion beyond that.
      - **It may lean low.** The dev pairs are the ones tuning selected on, so the dev share may be
        lower than a fresh window's (prof-or G1 r10). The comparison then errs towards reporting test
        clipping as excess, and it favours no arm.
      - The dev shares are printed beside the C2.1 sentences and beside each curve.
    - **What the share does and does not measure** (D-0168; prof-or G1 r7 M1, m1). It bounds how
      often an untrained input moved, not how much the action changed. Each move reaches the network
      at its structural scale, but through weights that training did not shape. It detects new values
      of single inputs, not new combinations: perishable stock older than its book shelf life, under
      the shared layout, is a new combination of inputs that each varied, so it adds nothing to the
      share. It also misses inputs that varied rarely in training. For them the clip-input share
      gives an upper bound on how often such an input was clipped, and it is silent on moves that
      stay inside the clip (D-0175).
      Wherever the share is printed, these statements, the clip-input share and T3.6's record of the
      scales and the normaliser (its epsilon and clip) are printed with it (prof-rl G1 r7 minor, r8
      major).
    - **Beside C2.1.** When the share is non-zero on C2.1's episodes, this sentence goes beside C2.1,
      with the values for training seeds 100 to 109: "On `<share>` of their test observations, an
      input that never varied in a policy's own training took a new value (`<inputs>`); the
      policies' response to it was not trained (on the dev worlds: `<dev share>`)." `<inputs>` names
      separately the inputs in every seed's `C_run`, such as a calendar column that no train window
      holds, and those in only some seeds' `C_run` (prof-rl G1 r7 minor). Nothing else follows.
    - **The clip-input share beside C2.1** (D-0170, D-0172, D-0174, D-0175). When it is non-zero on
      C2.1's episodes, this sentence goes beside C2.1, with the values for training seeds 100 to 109:
      "On `<share>` of their test observations, a normalised input sat at the normaliser's clip of
      `<clip>` (`<inputs>`); on the dev worlds the share was `<dev share>`. This counts clipping that
      training may also have seen, and is an upper bound on how often a rarely-varied input was
      clipped; moves inside the clip are not counted."
      - `<clip>` is the frozen configuration's clip, from T3.6's record.
      - `<inputs>` lists the fields of `clip_input_days_by_field` whose share is non-zero on C2.1's
        episodes, each with its input-day share there and on the dev worlds.
      - Nothing else follows.
  - **Outside tuning.** The rule is part of attempt 0's file and its hash (4.2), and no tuning attempt
    may change it. A kept attempt that changes the feature map or the layout changes `C`, by the same
    rule.
  - **Checked at the freeze, both ways** (10.10, T3.6).
    - Each frozen checkpoint's held set must equal the rule's `C` for the frozen feature map and
      layout, and its `C_run` is recorded.
    - T3.6 also records the frozen configuration's layout, its feature map, whether any input that is
      not held carries stock on order, the structural scales and the normaliser's constants.
    - It confirms that the frozen normaliser clips, at no more than 10 normalised units, if it divides
      by a spread estimated from training, and that no evaluation updates it (D-0172, D-0175).
    - A mismatch is a recorded bug fix: the final seeds are retrained before any test run, and the
      count of such events is reported.
  - **What it means for the results.** The trained policies meet such a shift only through its
    effect on inputs that are not held. 8.6 says so beside every affected result. `ppo-ref` (8.8)
    trains with the input varying, so its transfer gap shows what that would have given.
  - **Part of the arm** (prof-rl G1 r8 minor). The hold, the structural-scale substitution and the
    normaliser are part of the frozen arm. The paper's method section describes `ppo` as the network
    behind them, never as the bare network.
- **The library cross-check of T3.4** (prof-rl G1 M4). Its agreement rule is fixed now, before T3.4
  starts:
  - **The library:** Stable-Baselines3 PPO. It is not yet a dependency: T3.4 adds and pins it in
    `uv.lock` before the check, and records the version in T3.4's run.
  - **The reduced environment:** an env_spec 14.6 small configuration on train worlds, with 5 SKUs
    and 60-day episodes.
  - **Matched settings:** both implementations use PPO's attempt-0 hyperparameters and the same
    training budget in store-days.
  - **Seeds:** 10 training seeds per implementation.
  - **The metric:** each seed's final mean episode NS over 20 evaluation episodes. The anchors are
    `naive` and an exactly solved oracle on the reduced configuration. Per-seed learning curves are
    shown beside it.
  - **Agreement:** the two implementations agree if a Welch two-sided 90% interval for the difference
    in mean final NS lies inside `(-δ, δ)`. That is TOST at 0.05.
  - **Failure:** if they do not agree, T3.4 is not passed. The single-file PPO is debugged.
  - **A rerun needs a recorded bug fix** (prof-rl G1 r2 minor). Before a rerun starts, a ledger note
    must name the commit and the bug it fixes. The rerun then starts from scratch with new training
    seeds. A bare reseed is not allowed, since a chance pass has probability up to 0.05 per attempt.
    The number of attempts is reported beside the passing one.

  Under D-0081 the protocol governs T3.4's text, which says only "agrees within noise". Until Q-024,
  that text should name this rule.

### 4.4 Language-model arms

Sections 9.1 to 9.8 give the rules: models, information parity, context policy, fallbacks, prompt
tuning, the cost rule, practice and policy-as-code.

### 4.5 Anchors and bounds

- **`naive`.** The price is the list price (grid index 5, env_spec section 6) every day. Ordering
  replaces whatever left the shelf, in whole cases, as a store system with perpetual inventory does:
  - each SKU keeps a count `u`, which starts at 0;
  - on each day `t >= 1`, before ordering, `u` grows by day `t-1`'s sales plus day `t-1`'s
    write-offs, in units. On day 0 it does not grow, because env_spec's initial pipeline already
    replaces the prehistory's demand (section 8);
  - the order is `n = floor(u / case_pack)` cases, and then `u` falls by `n * case_pack`;
  - capacity clipping applies as for every arm.

  The arm is deterministic and has no tuning.
- **Why write-offs are replaced** (prof-or G1 M1, D-0085).
  - v1.3 replaced sales only. A spoiled unit then left the inventory position and was never
    re-ordered, so on perishable SKUs naive decayed towards chronic stockouts. That inflated the gap
    `D` with a defect no store has.
  - With write-offs replaced, naive holds its initial inventory position and keeps spoiling at that
    position's rate. Its profit on perishables is higher than under v1.3's rule, so `D` is smaller
    there, and every NS on perishable-heavy pairs is lower than under v1.3's anchor.
  - The sign of every paired difference is unaffected. The size of `D`, what `δ` means in profit, and
    the framing triggers of 13.5 are affected. That is why the rule is fixed now, before any data.
- **`oracle`** is a reference policy, not a bound. It knows the world's true parameters, the day and
  the horizon, but not the shocks (env_spec 14.4). On full-size worlds its dynamic programme cannot be
  solved exactly, so it is a strong planner with privileged knowledge. It is an upper bound in
  expectation only where it is solved exactly. The paper never calls its value a bound, and calls it
  "the reference planner".
- **Evidence of the oracle's quality** (prof-or G1 M3). T3.3 reports, before the oracle becomes the
  normaliser:
  - the optimality gap of `oracle` and of `oracle-list` against exact dynamic programming, on the
    largest single-SKU instances it can solve exactly: short shelf life, short lead time, the full
    `T` = 180, with prices free and with prices at list;
  - the pricing share on those instances computed exactly, next to the planner's own (5.6).

  These read no compared arm's score, so they create no forking path. They do not change the
  normaliser rule of 5.4. They decide how the paper words what the oracle is (5.4, 13.5).
- **`hindsight`** is an upper bound on every arm's profit on the same pair. Its reported value must be
  the solver's proven bound (env_spec 14.4): the proven optimum, or a dual bound. An incumbent
  solution without a proven bound is not reported as `hindsight`. An arm above it on any pair is a bug
  (10.6).
- **`oracle-list`** is the model-oracle with every price held at list (grid index 5), so only its
  orders are planned (D-0073). Like `oracle`, it is a reference policy, not a bound. T3.3 builds it from
  the same planner, with the same privileged knowledge, so that the two differ only in whether prices
  may move. The planner's shortfall may still differ between the two action spaces, which is why its
  quality is checked in both price modes (above).
- All three reach the true parameters, and for `hindsight` the shocks, only through env_spec's
  privileged channel. Each has a written argument for what it is, and a brute-force check on tiny
  instances (T3.3).

### 4.6 The stretch tier's budget

The T5.1 design memo fixes, before any GPU run: the base model; the number of training seeds (at least
1, reported); and the dev configurations to try (at most 8, each a registered run, the final one chosen
by dev score only). Spend stays within the GPU cap (D-0005). The memo is frozen with
`arm:sft-small`. Evaluation uses `P_LLM`, the context policy in 9.3 and the fallbacks in 9.4, through
the same harness as the prompted arms.

### 4.7 A fresh arm for every episode

Every world's pairs share that world's parameter draw. An arm that carried anything from one test
episode to the next could learn a test world's true parameters from its earlier episodes on it. The
same carry-over would also break the independence of pairs that the confirmatory test assumes (7.2).

- **The rule.** Every episode, in every kind of run, starts from the arm's frozen files, loaded afresh
  in a new operating-system process. No object, module-level variable, file, cache or connection
  passes from one episode to another. The arm's process may write only to a temporary directory that
  is deleted when the episode ends.
- **For each kind of arm:**
  - learned weights are read-only;
  - within-episode state, such as `pto`'s online estimate, a heuristic's counters or policy-as-code
    variables, starts empty each episode;
  - language-model notes start empty (9.3), and no conversation, cached reply or provider-side session
    carries over (D-0015 turns off prompt retention).
- **The check.** The episode runner (`experiments/evaluate.py`) has an order-invariance test, written
  by test-engineer before the runner, test-first:
  - for each arm without model calls, run one dev world's episodes in two different orders;
  - compare each episode's record hash between the two orders. They must match exactly;
  - a static check confirms that the runner starts a new process for each episode.

  The test passing is a precondition of T3.6, T3.7 and T4.7.
- **No end-game.** The episode length and the day index are not observation fields (env_spec 11,
  item 5, D-0046). But the calendar date, and with it the year, is observable (D-0053). Section 3.3
  publishes every window exactly, so on any world the date reveals the days remaining. The dev
  windows matter most: the tuning loops optimise against them, and a keep rule would keep an
  end-of-window run-down without anyone having designed it (prof-rl r2). Therefore:
  - no arm's design or state may use a count of days since reset to change behaviour near the end;
  - no arm, and no designer, may key behaviour to the calendar dates on which **any** published window
    ends: train, dev or test (3.3). This applies to every arm, `pac` and the language-model arms
    included;
  - **T3.9 runs the checks for every arm.** It compares each arm's actions in the last 14 days of each
    window with its mid-episode actions. It also compares its actions on every window-end date (train,
    dev and test) with its actions on the same calendar dates where they fall mid-episode in other
    windows. Any difference is reported as a finding.
  - **The dates are named first** (prof-rl G1 r5 minor). Before it compares, T3.9's run output lists
    every train, dev and test window's end date, computed from 3.3's day numbers and the calendar
    T2.1 registers. For `ppo`, whose input includes `day_of_year` as a single scalar (env_spec 10,
    D-0135), it reports the comparison on the train windows' end dates separately.
  - **For the language-model arms,** T4.8 applies the same comparison to their test episodes, from
    their trajectories.
  - **The prompt loop can keep what the probe gate lets through** (prof-rl r3). T2.9's gate (below)
    uses the classical threshold, but prompt attempts are kept with `c` = 0, so a smaller end-game gain
    could still be kept by prompt tuning. T4.8 therefore also compares, for each prompted model, the
    end-of-window behaviour of every kept prompt with attempt 0's on the evaluator's dev episodes, and
    reports any end-game the loop kept.
- **The end-game probe before G2** (T2.9, D-0053). The red team's scripted stock-up and run-down
  policies are run on the dev evaluator's 30 dev episodes as well as on train worlds.
  - If the probe's mean paired gain over the same policy without its end-game exceeds the classical
    keep threshold `2 · sd(d_e) / √30` computed on the probe's own paired differences, a tuning loop
    could find and keep it. That is then a simulator finding, fixed before G2 under D-0053's wrong-if:
    a change to the terminal valuation, or to the window design, by decision and board review.
  - No tuning loop starts until T2.9 reports the probe below that threshold.

### 4.8 What is and is not matched for H1 and H2

The paper prints this table next to H1 and H2, with the realised numbers filled in from the ledger.

| | `heuristic`, `pto` | `ppo` | `pac-A` | `llm-*` prompted | `llm-A-practice` |
|---|---|---|---|---|---|
| Tuning attempts | 30 | 30 | 30 iterations | 8, plus the baseline | 0 (6 practice episodes) |
| Dev episodes per attempt | 30 | 30 | 30 | 2 (1 after cut 5) | none |
| Keep rule | paired, `2·SE` | paired, `2·SE` plus training noise | paired, `2·SE` | any paired improvement (`c` = 0), then the fresh-dev guard against attempt 0 | none |
| Simulator use for fitting | at most `E` store-days per attempt | `E` store-days per attempt | none | none | none |
| What the designer may know | env_spec in full, including the demand model's form (5.1) | the same | the same, through its prompt | the same, through its prompt | the same |
| Observation at test | env_spec 10 | the same | the same | the same, as text | the same, as text |
| Within-episode memory | its own state, reset each episode | none beyond the observation, unless recurrent (4.3) | its own state, reset each episode | notes, at most 2,000 tokens | notes, plus the frozen playbook |

- **Matched:**
  - dev worlds only, with the same NS metric;
  - every arm frozen before any test run;
  - the same observation, through the same arm view;
  - the same designer knowledge (below);
  - the same test pairs for every comparison.
- **Not matched, by design and for cost:**
  - the prompted models get 8 attempts against 30, and each attempt sees 2 dev episodes against 30;
  - the prompted models do not fit anything inside the simulator.

  The keep rule's `c` = 0 for prompts, with the fresh-dev guard of 9.5, is the counterweight. With 2
  episodes no noise threshold could pass a real prompt improvement, and a threshold that keeps
  nothing would leave H1's comparison facing an untuned prompt. But `c` = 0 can also keep worse
  prompts. That error favours H1. The guard limits it without removing it, and the paper says so
  (9.5).
- **Noise in the thresholds themselves** (prof-stats n3, n4; prof-rl minors):
  - PPO's training-noise term `σ̂²_train` comes from 3 pilot seeds, so it has 2 degrees of freedom. A
    95% interval for `σ²` runs from about 0.03 to 3.7 times the estimate, so PPO's threshold is itself
    noisy. This makes tuning more or less conservative; it does not bias the test result. The paper
    also re-estimates `σ²_train` from the 10 final seeds' dev scores, and prints both values beside the
    count of PPO attempts kept, so a reader can see whether the threshold kept too much or too little
    (prof-rl G1 minor).
  - The classical threshold treats the 30 evaluator episodes as independent, but they are 6 worlds x
    5 seeds. An improvement specific to one dev world is the main overfitting risk, and the threshold
    does not see it. This is accepted for a keep rule. The S7 dev-test table is the check.
- **Designer knowledge.** Every arm's designer may use all of `docs/env_spec.md`, including the form of
  the demand model in section 5.1, but no world's true parameter values and nothing about test or
  shift worlds. The authors of `heuristic` and `pto` build that form into their code. The authors of
  the language-model prompts, the practice reflection prompt and the policy-as-code instruction may
  therefore state the same form in their prompts, without coefficients. That keeps the language-model
  arms from being the only ones denied knowledge their competitors' designers have. env_spec's rules
  text (14.2) is unchanged; what it may say is the spec's. The prompt is the arm's own design, like
  the heuristic's code.
- **Reported per language-model arm, next to H1:**
  - attempts used and attempts kept;
  - `n_e`;
  - every attempt's dev score;
  - the cost step reached (9.6);
  - H1's minimum detectable difference (7.8).

### 4.9 The predict-then-optimise arm (`pto`)

`pto` is a stochastic planner, not a certainty-equivalent one (prof-or G1 B1, D-0086). A plan against mean
demand carries no safety stock, and against right-skewed demand it would run near a coin-flip in-stock
rate on high-ratio SKUs. No practitioner would accept that as a predict-then-optimise planner.

| Element | Rule |
|---|---|
| Objective | expected profit over the planning horizon, with env_spec 7's accounting, under the forecast distribution of demand |
| Re-solving | every day, on the current observation; only the first day's prices and orders are applied |
| Horizon | at least the SKU's book lead time plus its book shelf life (lead time plus 14 days for non-perishables). A longer horizon is a tuning choice. The observation gives only F days of calendar (env_spec P05, section 10), so beyond them the forecast uses weekday and season only, with no events or SNAP days |
| Uncertainty | a sample-average approximation over demand scenarios drawn from the forecast distribution, or an equivalent quantile (newsvendor-adjusted) plan. The number of scenarios is a tuning choice. A certainty-equivalent plan does not qualify, with or without a safety-stock term |
| Prices | chosen from each SKU's allowed grid, jointly with the orders in the plan, markdowns included |
| Forecast | of env_spec 5.1's form (designer knowledge, 4.8), estimated online from the observation's histories. Censoring-aware: a sold-out day is a censored observation (demand at least sales), as env_spec 14.5 allows |
| Information | the observation only, through the arm view; no true parameter; the no-peek test (T3.2) |
| Budget | 30 attempts and at most `E` store-days per attempt of train-world fitting, as every classical arm (4.2, 4.3) |
| Name in the paper | "a stochastic predict-then-optimise planner" |

**Task text.** T3.2's acceptance still says "a certainty-equivalent rolling plan". Under D-0081 the
protocol governs where they differ. Until Q-024 lets the task be amended, its text should become: "A
rolling-horizon planner, re-solved daily, maximises expected profit against a censoring-aware online
demand forecast (sample-average or quantile), planning prices and orders jointly. It uses only what
the agent may observe, and the no-peek test passes."

### 4.10 The heuristic arm (`heuristic`): class H*

`heuristic` is class H*: base-stock ordering, (s,S) where the order fee matters, with markdowns
triggered by expiring stock (prof-advisor G1 B1; D-0092, as revised by D-0096, D-0097, D-0098, D-0101 and D-0102).

- **Where it comes from.** It is the strongest simple class the classical literature on this per-SKU
  problem supports. It is Fadda et al. 2024's best policy (base-stock with an age-threshold discount),
  adapted to one price per SKU per day (related_work, RQ1, "Classical OR on the per-SKU problem").
- **No novelty claim.** The class comes from that literature. The paper claims neither it, nor joint
  pricing and ordering of perishables, as new (related_work section 5, item 1).
- **What it sees.** Only observation fields (env_spec 10), through the arm view, with no true
  parameter. The no-peek test applies (T3.1).
- **Per-SKU values are formulas; only shared parameters are tuned.** Tuning 50 SKUs one by one is far
  beyond 30 attempts, and a test world's SKUs are not those of the train worlds. So every per-SKU
  value is a formula of that SKU's observed fields, and the 30 attempts tune only the shared
  parameters `θ` below. This keeps H2's matched budgets.

**Formula-set, per SKU `i`, each day** (the arm computes these; tuning never sets them directly).
H* runs only on worlds with `H >= 7`, so that its carry-forward rule always has a starting estimate
(D-0102). Every official world has `H >= 14` (env_spec P04). A small configuration with `H < 7`
(env_spec 14.6) is not used for H*.
`L_i` is the SKU's book `lead_time` and `SL_i` its book `shelf_life`, with 0 meaning non-perishable:

| Quantity | Formula |
|---|---|
| Estimation days | the days, within the last `w` of `sales_hist`, on which `soldout_hist` = 0. A sold-out day is never a demand observation (censoring-aware). Its demand is only known to be at least its sales, and a day that opened with no sellable stock, which env_spec 10 flags as sold out (D-0100), shows zero sales whatever its demand. If fewer than 7 such days remain, the window widens to all `H` days of `sales_hist`, still without sold-out days. If fewer than 7 still remain, `μ̂_i`, `σ̂_i` and `ω_{i,v}` keep, within the episode, their last values computed from at least 7 days. Such values always exist, because at day 0 the prehistory gives `H` in-stock days, at least 14 (env_spec 8, P04). So a long stockout never lowers the estimate (sim-engineer's G1 r3 doubt 3; D-0102). How often each fallback fires is recorded (`estimation_fallbacks_by_class`, 5.1) and reported with the clip rate |
| Demand rate `μ̂_i` | mean daily sales over the estimation days |
| Spread `σ̂_i` | their standard deviation, floored at `√μ̂_i` |
| Weekday factors `ω_{i,v}` | if `θ.weekday` is on: mean sales on weekday `v` over mean sales, on the estimation days; otherwise 1. Where that is undefined (no estimation day falls on weekday `v`, or mean sales are 0), `ω_{i,v}` keeps its last defined value within the episode, as the estimation-days row carries forward, or is 1 if it has none (D-0102) |
| Critical ratio `CR_i` | from book values, with `g = 1 - unit_cost/list_price`, `r = holding_rate`, `d = disposal_rate` and `π_L = 0`. If `SL_i` = 0, env_spec 7.1's non-perishable form, `g / (g + r(1-g)/365)`. If `SL_i >= 1`, `g / (g + (1-g)(1+d)/SL_i + r(1-g)/365)`: a unit is written off only if it is still unsold after `SL_i` days, so its write-off cost is spread over them. At `SL_i` = 1 it equals 7.1's one-day form up to a holding term of about 5×10⁻⁴, and it rises towards the non-perishable form as `SL_i` grows, as 7.1 says it must |
| Lead-time demand | `μ_L = μ̂_i Σ ω` over the next `L_i + 1` days, and `σ_L = σ̂_i √(L_i + 1)` |
| Reorder point `s_i` | `μ_L + (z(CR_i) + Δz[c]) · σ_L`, with `z` the standard normal quantile. The reorder point carries the lead-time protection, as in any (s,S) policy (prof-or G1 r3 B4; D-0098) |
| Reorder quantity `q_i` | `EOQ_i = √(2 · order_fee · μ̂_i / (holding_rate · unit_cost / 365))`. `q_i = m_Q · EOQ_i` if `SL_i` = 0, and `m_Q · min(EOQ_i, μ̂_i · SL_i)` if `SL_i >= 1`, so that the shelf-life cap applies to perishables only |
| Order-up-to level `S_i` | `s_i + q_i`. For a perishable, `max(s_i, min(s_i + q_i, m_cap · μ̂_i · (L_i + SL_i)))`: the cap applies to `S_i` and never pushes it below `s_i`. `m_Q` = 0 gives `S_i = s_i`, pure base-stock |
| Expiring stock `E_i(k)` | on-hand units with at most `k` days of shelf life left, read from `on_hand` by age |
| Projected outdating `W_i` | for a perishable, `max(0, max over k = 1..min(L_i + 1, SL_i) of (E_i(k) - μ̂_i · k))`: under FIFO, the units due to expire within `k` days that expected demand will not reach. It is an outdating-adjusted inventory position, after the estimated-withdrawal idea of Broekmeulen and van Donselaar (2009). The formula is ours: nobody in the lab has read that paper's formulas (prof-or G1 r2 M5, r3 M8). It removes nothing from the shelf. 0 for non-perishables |
| Order | inventory position `IP_i` = all `on_hand` units plus all `pipeline` units, and `IP'_i = IP_i - W_i`. If `IP'_i <= s_i` and `IP'_i < S_i`, order `min(ceil((S_i - IP'_i) / case_pack), Q_max)` cases: the fewest that bring `IP'_i` to at least `S_i`, capped at `Q_max` (env_spec 6, P07; D-0097), since an order above it is outside the action space and a failed run (9.4). Otherwise none. Capacity clipping applies as for every arm |
| Markdown threshold `ψ_{i,k}` | `m_ψ · μ̂_i · k`: what is expected to sell within `k` days at the base price |
| Price | base index `5 + b`. For each band `k = 1..K` with `E_i(k) > ψ_{i,k}`, the base index minus `D_k`. If `IP_i > S_i + m_O · μ̂_i`, the base index minus `D_O`. The lowest index among those triggered is charged, clipped to the SKU's allowed range (env_spec 6) |

`c` is the SKU's shelf-life class: short, medium or non-perishable (env_spec 2). Non-perishables have
no expiry bands; only the overstock trigger can mark them down.

**Safety stock on perishables** (prof-or G1 r2 B2). This is arithmetic on assumed values (`d` = 0,
`r` = 0.25), not results. At attempt 0 (`Δz` = 0), `z(CR_i)` is:

| `g` | `SL_i` = 1 | 3 | 5 | 7 | 21 |
|---|---|---|---|---|---|
| 0.25 | -0.67 | 0.00 | +0.32 | +0.52 | +1.14 |
| 0.45 | -0.13 | +0.55 | +0.85 | +1.04 | +1.59 |

So a 5- to 7-day item holds positive safety stock at attempt 0 across the perishable margin band.
At `d` = 0.10 the values fall by at most 0.06. Because `Δz` is additive and reaches +2, tuning can give
any SKU with `CR_i > Φ(-2)`, about 0.02, a positive safety factor.

**Reordering before a stockout** (prof-or G1 r3 B4). This arithmetic uses assumed values and is not a
measurement: attempt 0 (`m_Q` = 1, `Δz` = 0), `g` = 0.25, order fee 0.5, holding rate 0.25 and unit
cost 2. The non-perishable's `L` = 3 is a world shifted by `d_L` = +2 from the 1-day default
(env_spec P38).

| SKU | `μ̂`, `σ̂`, `L`, `SL` | `μ_L`, `σ_L` | `s_i` | `q_i` | `S_i` | v1.5.1's `s_i` |
|---|---|---|---|---|---|---|
| non-perishable | 5, 3, 3, 0 | 20, 6.0 | 37.2 (`z` = 2.87) | 60.4 (EOQ) | 97.6 | -23.2 |
| 5-day perishable | 10, √10, 1, 5 | 20, 4.5 | 21.4 (`z` = 0.32) | 50 (`μ̂ · SL`) | 60 (the cap) | -28.6 |

- In both examples, the SKU now reorders while its inventory position still exceeds expected
  lead-time demand, by its safety stock.
- Under v1.5.1, `s_i` was negative in both, so neither SKU would have reordered once its day-0 stock
  was gone.

**The capacity-clip rate, reported** (sim-engineer's G1 r3 cross-check, doubt 2; D-0101).
`S_i` now includes `q_i`, so env_spec 6's capacity clip may bind often on slow non-perishables, where
the EOQ is large against capacity.

- **The quantity:** the share of SKU-days on which H*'s order was reduced by the capacity clip. It
  is read from `order_clips_by_class` (5.1), which carries the clipped SKU-days and the SKU-days of
  each shelf-life class.
- **Where:** T3.1 reports it for every heuristic version the pilot runs (attempts 0 to 5, 10.1). The
  paper prints the kept version's rate.
- **What it changes: nothing.** No `θ`, formula or capacity changes because of it. A high rate is
  reported as a property of H* in this store, beside the kept `m_Q`.

**Tuned: the shared parameters `θ`, at most 15 values.** Attempt 0 uses the values in the last column,
fixed now:

| Parameter | Meaning | Range | Attempt 0 |
|---|---|---|---|
| `Δz[c]`, one per class | additive safety-factor offset | -2 to +2 | 0 |
| `m_cap` | perishable cap on `S_i`, in expected sales over lead time plus shelf life | 0.5 to 2 | 1 |
| `m_Q` | reorder-gap multiplier; 0 is pure base-stock | 0 to 2 | 1 |
| `K` | number of expiry bands | 2 or 3 | 2 |
| `D_1 >= ... >= D_K` | markdown depth per band, in grid steps | 0 to 5 | (2, 1) |
| `m_ψ` | markdown threshold multiplier | 0.25 to 4 | 1 |
| `m_O`, `D_O` | overstock trigger, and its depth in grid steps | `m_O` 1 to 30 or off; `D_O` 1 to 3 | off |
| `b` | base price offset from list, in grid steps | -2 to +2 | 0 |
| `weekday` | weekday factors on or off | on, off | on |
| `w` | estimation window in days | 14 to `H` | `H` |

- **What an attempt may change.** Only `θ`, inside these ranges. The formulas above are the class.
  Changing one is a change to the arm's definition, not a tuning attempt, and after attempt 0 it is a
  deviation (section 12).
- **How an attempt may search.** Inside its `E` store-days on train worlds, an attempt may evaluate
  several candidate `θ` and keep the best on train, as Fadda et al. tune by simulation. This is
  prof-or's G1 m1 "chosen by simulation on train worlds within E", applied to the shared parameters.
  The keep rule of 4.2 then reads the dev evaluator, as for every arm.
- **Estimated withdrawal is in the class; physical withdrawal is not.** The `W_i` row is the ordering
  rule prof-or's m1 and M5 meant. env_spec 6 has no action that removes stock before expiry, so no arm
  can withdraw units, and units are written off only at expiry.
- **The static price is list plus one shared offset `b`,** not a separate level per SKU (prof-or G1 r2
  M6; D-0096, as carried by D-0102). No formula from observed fields can set a better per-SKU static
  level at day 0:
  - list is each SKU's static optimum at the point estimate by construction, ignoring inventory costs
    (env_spec 5.2, which holds for both candidate count families under D-0099; 5.6 here). The inventory-cost correction is second order, about 0.3% (prof-or G1
    m2), far below one grid step of 10%;
  - a SKU's static optimum moves off list only through its world's elasticity draw, or an elasticity
    or unit-cost shift. The draw is worth a static gain of a few per cent at typical draws (env_spec
    5.2). Demand-level, lead-time and shelf-life shifts leave the static optimum unchanged, ignoring
    inventory costs;
  - none of the three is observable at day 0 (env_spec 11). The true unit cost is never observed, only
    its book value, and elasticity shows only after a price moves off list, while the prehistory is at
    list price with no write-offs (env_spec 8). Demand-level and lead-time shifts are visible at day 0,
    but they do not move the static optimum. Finding the moved optimum needs price experimentation,
    which this class does not do. `pto`'s online forecast can learn it (4.9), and so can `ppo`.

  So env_spec 5.2's parity sentence changes instead (16.5). Per SKU, prices still move to any allowed
  lower level through the markdown triggers. That the class cannot capture the elasticity draw's static
  gain is a fourth limit, below.

**Four limits, stated before any data.**

- **Markdowns are weaker here than in the source.** With FIFO picking and one price per SKU per day
  (env_spec L7), a markdown also discounts fresh units. It helps only by raising total demand. Fadda
  et al.'s 8.8% gain over plain base-stock may therefore not carry over. Tuning may set every `D` to
  0, and the paper reports the kept `θ`.
- **A practitioner might tune per SKU on that SKU's own history.** Here per-SKU values come from
  formulas with shared multipliers. That is the form that transfers to a new store-window, and the
  form 30 attempts can tune. `ppo` is likewise one policy for every store-window, not one per SKU
  (felizardo2025, abstract only, finds item-level tuning beats one global setting; prof-advisor G1
  r2). The paper keeps this parity argument in its baseline paragraph.
- **Dropping sold-out days biases `μ̂_i` low** (prof-or G1 r2 m6). Sold-out days tend to be high-demand
  days, so dropping them removes the censoring but not that bias. This is standard and accepted, and
  `Δz` can offset it.
- **No static per-SKU price learning.** Where a world's elasticity draw moves a SKU's static
  optimum off list, H* keeps list plus `b`, giving up that static gain of a few per cent (above).
  The paper states this beside H2 as a property of the class, not a fault of its tuning.
  - **Its size is registered** (prof-or G1 r3 M7). In NS units it can exceed `δ`, so part of a C2.1
    difference could be this gain. S13 (7.5) computes it on every test pair from the true
    parameters, through env_spec 14.3's record (D-0100), and prints it beside C2.1 with a fixed sentence.

**Name in the paper:** "a tuned base-stock heuristic with expiry-triggered markdowns (after Fadda et
al. 2024)".

**Task text.** T3.1's acceptance names only "base-stock or (s,S) with newsvendor critical ratios".
Under D-0081 the protocol governs. Until Q-024, its text should become: "`heuristic` implements class
H* of protocol 4.10 from observed fields only, with attempt 0's `θ` as 4.10 fixes it. Registered dev
runs exist, and the no-peek test passes."

## 5. What a run writes, and the metrics

### 5.1 The episode record

Every run that plays episodes writes `episodes.jsonl` in `$HARNESS_RUN_DIR`: one JSON object per
episode. The field names below are binding. Each value is an aggregate of env_spec's episode record
(section 14.3), which the runner reads after truncation. Arms never read it. There are three
exceptions:

- `static_profit` is a per-SKU array copied from that record;
- `estimation_fallbacks_by_class` also reads `θ.w` from the arm's configuration for that run, to know
  H*'s window;
- `held_input_days`, `untrained_input_days`, `clip_input_days` and `clip_input_days_by_field`
  compare the episode's observations with the evaluated checkpoint's `C`, `C_run` and normaliser
  (4.3), which the runner reads from the arm's files (prof-stats G1 r9 m2).

Both are described below.

| Group | Fields |
|---|---|
| identity | `arm`, `run_id`, `campaign`, `world_id`, `declared_worlds` (the run's `HARNESS_WORLDS`, or null), `world_family` (the family loaded: train, dev, test or shift), `base_world_id` (the base world of a shifted or variant world; null otherwise), `shift_family` and `shift_level` (null if not shifted), `variant` (the S9 parameter ID and value under env_spec 12.1; null if none), `eval_seed`, `train_seed` (null unless the arm is trained), `privileged` (true only for `oracle`, `oracle-list` and `hindsight`) |
| outcome | `days_run` (always 180), `pricing_regime` (free or constrained, env_spec P47), `profit` (`J`), `revenue`, `cogs`, `spoilage_cost`, `disposal_cost`, `holding_cost`, `order_cost`, `lost_sales_penalty`, `terminal_adjustment`, `purchase_cost`, each as env_spec 14.3 defines it. The code asserts env_spec 14.3's profit identity, cash identity and the link between them |
| operations | `demand_units` (true demand, capped as env_spec 5.2 says), `sales_units`, `lost_units`, `sku_days`, `stockout_sku_days` (SKU-days with `lost_units > 0`), `received_units`, `spoiled_units`, `received_units_by_class` and `spoiled_units_by_class` (for each of short, medium and non-perishable SKUs, the sums of `received_units` and of `spoiled_units` over that class's SKUs, for 13.5's spoilage check; D-0118), `price_change_sku_days` (SKU-days whose price index differs from the day before; day 0 is compared with the prehistory's list price), `above_list_sku_days` (SKU-days priced above list), `median_sku_price_changes_per_week` (each SKU's price-change days divided by its weeks, then the median over SKUs), `peak_stock_value` and `mean_stock_value` (end-of-day on-hand at true unit cost, summed over SKUs; the maximum and the mean over days) |
| validity | `price_clips`, `order_clips` (SKU-days clipped, env_spec section 6, as the view's flags show them, the same for every arm; D-0178), `order_qmax_setdowns` (language-model arms only: SKU-days on which the reply's order exceeded Q_max and the wrapper set it to Q_max, written by the language-model arms' runner; null for every other arm; env_spec 14.2, D-0178), `order_clips_by_class` (for each of short, medium and non-perishable SKUs, the clipped SKU-days and the SKU-days, for H*'s clip rate, 4.10), `estimation_fallbacks_by_class` (`heuristic` only: for each shelf-life class, the SKU-days on which H*'s estimation window widened to `H`, and those on which its last estimate was carried forward, 4.10), `fallback_days_parse`, `fallback_days_refusal`, `fallback_days_timeout`, `fallback_days_transport`, `fallback_days_exception`, `fallback_sku_fields` (section 9.4), `notes_truncations`, `held_input_days`, `untrained_input_days` and `clip_input_days` (`ppo` and `ppo-ref` only, per training seed: days on which an input of the held set `C` differed from its fixed value, days on which an input of the run's set `C_run` differed from its training value, and days on which any network input outside `C` and `C_run`, after the normaliser, sat at the normaliser's clip, null if it has none; `clip_input_days_by_field` holds, for each env_spec 10 field and each feature-map output, the clipped input-days (summed over days, that field's network inputs outside `C` and `C_run` at the clip) and the input-days (those inputs times the episode's days); null for every other arm; 4.3, D-0159, D-0170, D-0172) |
| model calls | `api_calls`, `input_tokens`, `output_tokens`, `cost_usd`, `served_model_mismatches` (arms that call a model) |
| reference | `static_profit`: per SKU, the expected window profit at each allowed grid index, at true parameters with stock not limiting, null outside the allowed range (env_spec 14.3, D-0100). It is written only in `naive`'s official episodes, and is null in every other run, so no tuning author sees a true-parameter quantity. S13 reads it (7.5) |

- Each official run also writes one trajectory per episode under `trajectories/` (or `blobs/` if
  large), with the action, price, order, sales, lost sales, spoilage and stock per SKU-day. These
  serve the audits (T3.9) and the failure taxonomy (T4.8), not the confirmatory analysis.
- `result.json` holds run-level summaries computed from `episodes.jsonl`. The analysis reads
  `episodes.jsonl`.

### 5.2 The primary metric

The primary metric is `NS` (section 0), normalised by `oracle` (5.4). Confirmatory comparisons use the
mean paired difference `Δ̄` (7.2). Each arm is summarised by its IQM over pairs (7.3), which is
descriptive. Every other metric is secondary and is labelled so.

### 5.3 No cash floor; episodes do not end early

- There is no cash floor (D-0033, adopted by D-0059, which superseded D-0038). Every episode runs 180
  days and is truncated,
  never terminated. There is no survival rate.
- **Why.** A floor would make the primary metric partly a survival score. It would couple days
  through cash, which the base-stock and planning arms do not model. And it would put cash in the
  observation, from which the true unit cost can be inferred, which removes the cost family's
  invisibility (env_spec sections 9 and 11).
- **The working-capital concern** that a floor would address (env_spec section 17, L18) is reported instead,
  through `peak_stock_value` and `mean_stock_value` per arm.
- Adopting a floor after the freeze is an amendment (section 12).
- Stock left at day 180 is worth its unit cost, as env_spec's accounting defines it (D-0046, P46), for every
  arm alike.

### 5.4 The normaliser

- **Primary:** the model-oracle.
- **Fallback:** if T3.3 cannot deliver a model-oracle that passes its brute-force checks and runs on
  full-size worlds, the hindsight bound becomes the primary normaliser. If neither can be delivered,
  T3.3 is blocked, and the choice becomes an amendment (section 12) before any official run.
- This rule reads only T3.3's validity checks, never an arm's score. T3.3's exact-DP quality report
  (4.5) does not change it: it decides only how the paper words what the oracle is. T3.3 records the
  outcome as a decision.
- **The model-oracle is a reference, not a bound** (4.5). NS = 1 means "as good as a planner that
  knows the true parameters". NS above 1 is possible without any bug.
- **Once fixed, the normaliser never changes.** If the model-oracle turns out to be beaten on many dev
  or test pairs, that is reported as a finding about the anchor, with `NS_h` beside it. Changing the
  normaliser at that point would read arm scores, which this rule forbids.
- The hindsight bound is reported in every table as a secondary metric:
  `NS_h = (J - J_naive) / (J_hindsight - J_naive)`.
- **`D(w,s) <= 0`:** NS is undefined on that pair for every arm. The pair leaves every NS analysis; it
  stays in the raw-profit analyses; it is listed and counted.
- **Small gaps.** Every pair with `D(w,s)` below 0.1 times the median of `D` over that world's seeds
  is listed with its NS values. It stays in every analysis, and the per-world normalisation of S5
  shows its influence.
- **NS above 1 or below 0** is kept as it is. NS above 1 is reported and examined in T3.9. `NS_h`
  above 1, which means an arm beat the hindsight bound, is a bug (10.6).

### 5.5 Secondary metrics

Each is computed per episode, then summarised per arm by IQM and mean with the descriptive bootstrap
of 7.3:

- raw profit `J`; `NS_h`; mean and median NS;
- fill rate `sales_units / demand_units`; stockout share `stockout_sku_days / sku_days`; spoilage share
  `spoiled_units / received_units`; price changes per SKU-week `price_change_sku_days / (sku_days / 7)`;
- **the price-plausibility label.** An episode is labelled "price path implausible for a store" if
  either of these holds:
  - the median SKU changes price on more than 2 days per SKU-week;
  - the share `above_list_sku_days / sku_days` exceeds 0.25.

  Each arm reports the share of its episodes with the label. The thresholds are a judgement, made
  before any data and proposed with prof-or (env_spec D-0049). The constrained-regime rerun (S8,
  7.5) shows how much of each arm's score depends on such paths;
- `peak_stock_value` and `mean_stock_value`;
- clip counts `price_clips` and `order_clips`, for every arm;
- for arms that call a model: fallback counts by type, the set-downs to Q_max (`order_qmax_setdowns`,
  D-0178), served-model mismatches, `api_calls`, tokens and `cost_usd` per episode;
- for every arm, from the ledger: tuning attempts used, store-days used, and, for language-model arms,
  total tuning tokens and cost.

### 5.6 The pricing share (secondary, D-0073)

Under env_spec 5.2, list price is every SKU's static optimum at nominal, ignoring inventory costs. So
whatever pricing is worth here is dynamic: markdowns against spoilage and overstock, draws away from
the point estimate, and the small second-order gain that spoilage, holding and order costs give a price
slightly above list (prof-or G1 m2). The pricing share measures how much of the gap that is.

- **Per pair:** `PS(w,s) = (J(oracle,w,s) - J(oracle-list,w,s)) / D(w,s)`. Equivalently,
  `PS = 1 - NS(oracle-list)`.
- **Summary:** the mean and the IQM over pairs, with the descriptive bootstrap of 7.3.
- **Where it is measured:**
  - on the dev evaluator's 30 dev pairs, in the Phase 2 pilot (10.1);
  - on `P_test`, in `tier1-v1`.
- **The rules of 5.4 apply:** `D(w,s) <= 0` makes the pair undefined, and small gaps are listed.
- **It can be negative.** The model-oracle is a reference, not an optimum, so the list-price oracle can
  beat it on some pairs. Such values are reported as they are.
- **It is the pricing value this planner realises,** not the pricing value of the store (prof-stats
  G1 m2). A planner that prices poorly gives a small `PS`. So `PS` is always printed beside:
  - the oracle's own `NS_h` on the same pairs;
  - T3.3's exact-DP pricing share on solvable instances (4.5).
- **Profit scale** (prof-or G1 m3). The pilot and `tier1-v1` report `D / J_oracle` by pair, so that
  `δ` can be read as a share of store profit.
- **It is a pricing claim,** so S10's three-way split by elasticity source goes beside it.
- It is secondary. It decides nothing about any hypothesis. The only rules that read it are the
  framing rules of 13.5, and they read only its dev pilot value.

## 6. Seeds and sample sizes

| What | Seeds | Why |
|---|---|---|
| Test evaluation, arms without model calls | 0 to 9 on each test world (120 pairs) | CPU cost is small, and the confirmatory test (7.2) treats pairs as its units, so 120 pairs give H2 and H4 their precision. Ten keeps the oracle and hindsight runs over the shift levels feasible (28 before 8.2's extension rule, 30 at the G1 values) |
| PPO final training seeds | 100 to 109 (`K` = 10, fixed) | 4.3 |
| PPO tuning; pilot | 0; 0, 1, 2 | tuning uses one fixed seed so that attempts differ only in their change; the pilot gives `σ̂²_train` for the keep rule (4.2) and the flatness check of `E` (4.3) |
| `ppo-ref` | 200, 201, 202 | secondary (8.8) |
| Dev evaluator | 1000-1004 | section 4.2 |
| Fitting seeds of a stochastic classical arm | 0 for attempts; 0, 1, 2 for its `σ̂²_fit` | section 4.2 |
| LLM dev evaluator; its fresh-dev guard | 1000; 1030 | section 9.5 |
| Practice episodes | 1020 | section 9.7 |
| Phase 2 pilot (10.1) | the dev evaluator's pairs: 6 dev worlds, seeds 1000-1004 | D-0073 |
| `P_LLM` | seeds {0, 1} on 12 or 6 worlds, or {0} on 6 worlds | cost rule, 9.6 |
| Shift study | 0 to 9, or 0 to 4 under the compute rule; the same set at every level, `j = 0` included | section 8.7 |

**`P_LLM`.** For each test store and each test window, take the one of its two worlds (draws) with the
smaller `h(llm-subset, world_id)`. That gives six worlds: two per store, one per window per store. T2.12
computes the six and records them in its decision when the test worlds are sealed. The cost rule then
says whether `P_LLM` is all 12 test worlds with seeds {0, 1}, these six with seeds {0, 1}, or these six
with seed {0}.

Every seed that runs is reported. No seed is replaced, dropped or added.

## 7. Analysis plan

### 7.1 What enters the analysis

- The input is every official run in the named campaigns, and every episode record in them. Nothing is
  filtered except by the rules written here: undefined NS (5.4), and episodes not completed after a
  retry (10.4). The latter include episodes whose retry also had a served-model mismatch (9.4).
- **Row-count check.** The analysis asserts that the number of episode records per arm and campaign
  equals the count this protocol expects (sections 4.1 and 8). It lists every missing or extra record.
  A mismatch is reported, never silently fixed.
  - **For `shift-v1`** the count is a formula that reads two recorded decisions (prof-stats G1 r5 m2,
    prof-or G1 r5 m13). These are `n_L`, the number of shift levels in T2.6's extension decision
    (8.2: 28 before the rule, 30 at the G1 values), and `n_s`, the seed count in 8.7's decision (10
    or 5).
  - Each arm that runs the grid has `n_L · 12 · n_s` shift episodes.
  - Each frozen tier-1 arm also has S9's `4 · 12 · 5` variant episodes.
  - For `ppo`, both counts are multiplied by 10, its training seeds.
  - `ppo-ref` and the LLM transfer set have the counts of 8.8 and 8.10.
  - Level `j = 0` is read from `tier1-v1` (8.4), so it is not counted in `shift-v1`.
- **The uniqueness key** (prof-rl G1 M3). For each (arm, world, eval seed, training seed, pricing
  regime, variant, shift family and level) there is exactly one completed official episode.
  - The one exception is a retry under 10.4 whose ledger record was made before the retry started.
  - The analysis asserts this and lists every exception with its record.
  - A second completed episode without such a record is a second look. It is reported, it is never
    used, and the first completed episode stands.
- **Declared against recorded world family.** The analysis also asserts that every official run's
  `declared_worlds` matches its loaded `world_family`, as env_spec 14.7 defines a match. A mismatch is listed and
  reported as a deviation (4.1, control 3).
- **Missing episodes.** A missing episode of arm `a` on pair `(w,s)` drops that pair from comparisons
  that involve `a`, and from `a`'s own IQM. Paired comparisons use the pairs both arms have. For PPO,
  `NS̄` uses the training seeds that do have the pair, which changes that pair's estimand. Such pairs
  are listed, and S5 repeats every PPO comparison on the pairs where all 10 seeds are present. Every confirmatory comparison with a missing
  pair is also reported twice more (S5): once with the missing episode scored as NS = 0, the naive
  anchor, and once with the arm's lowest NS on that pair set.
- **Retried episodes.** The retry's result is used. The first attempt's NS, where one exists, is
  listed next to it.

### 7.2 The confirmatory test

Every confirmatory comparison (7.5) is decided by one test, the same for every family.

**The statistic.** For arms `a` and `b` on `n` pairs, `d_p = NS̄(a,p) - NS̄(b,p)`. The statistic is
the mean `Δ̄`.

- Studentising would change nothing. `Σ (ε_p d_p)²` equals `Σ d_p²` for every sign vector, so the
  studentised statistic is an increasing function of the mean, and the two give identical p-values
  (prof-stats N-M1).
- There is no special case for equal differences.

**The reference distribution: sign flips.** For a vector `ε` of signs, one per pair, `Δ̄(ε)` is the
mean of the values `ε_p · d_p`.

- **Exact** when `n <= 16`: all `2^n` sign vectors are used, and the one-sided p-value for "`a`
  ahead" is the share of them with `Δ̄(ε) >= Δ̄`.
- **Monte Carlo** when `n > 16`: 100,000 sign vectors, drawn with
  `numpy.random.default_rng(20261223)`, and `p = (1 + #{Δ̄(ε) >= Δ̄}) / (1 + 100,000)`.
- The opposite direction uses `Δ̄(ε) <= Δ̄`. The equivalence tests use `d_p - δ` and `d_p + δ` (7.6).

**The interval at `α`** is the set of shifts `θ` for which neither one-sided test on `d_p - θ`
rejects at `α`. For the mean with a fixed set of sign vectors, each p-value is monotone in `θ`, so the
set is an interval. `θ` runs on a grid of step 0.001 NS from `min(d) - 0.1` to `max(d) + 0.1`, with
the same sign vectors at every `θ`. The decision is always the test at `θ = 0`, never a reading of the
interval.

**What the test assumes, stated as the paper will state it** (prof-stats B1, N-M1).

- **The sharp null.** Conditional on the test worlds and the frozen arms, each pair's paired
  difference is symmetric about zero, and the pairs are independent. Roughly: the two arms are equal
  in distribution on every world.
- **Under that null the error rate is exact.** Every sign vector is as likely as the observed one, so
  `P(p <= α) <= α`. This holds for any number of pairs and any number of seeds per world, including
  one.
- **Why the pairs are independent.** Three rules make them so:
  - each pair's shocks come from its own seed stream (env_spec 13);
  - each language-model episode samples its replies independently;
  - section 4.7 forbids any carry-over between episodes.
- **The null of interest is weaker**: a mean difference of zero across these worlds, with differences
  between worlds allowed. For that null the test is approximate.
  - It is conservative when the per-world means differ, because the reference variance `Σ d_p²` then
    includes their squares.
  - It is valid as the number of pairs grows. With 12 to 24 pairs this is an approximation, and the
    paper says so.
- **Skew.** A language model's failures make `ppo - llm` differences right-skewed. That makes H1's
  test, "`ppo` ahead", conservative, and its opposite, "the model ahead", somewhat liberal. The paper
  says so next to H1.
- **The bootstrap no longer decides anything.** Its coverage with one or two seeds per world is about
  83% at two, by prof-stats's normal approximation. That is an analytic approximation, not a run.
- **The smallest attainable p-value** at `n` pairs is `1/2^n`.
  - At 6 pairs that is 1/64 = 0.016: below H1's 0.025, and above the 0.0125 of H3 and H5. This is why
    section 1 makes H3 and H5 descriptive at six pairs.
  - With the mean as statistic, `p = 1/64` happens exactly when all six differences are positive.
    That is then the whole of H1's power at six pairs (7.8).

**The scope: these trained policies** (prof-stats N-B1; D-0062, as carried by D-0077).

- `NS̄(ppo,p)` averages the 10 frozen seeds. The test is conditional on those 10 policies. Every
  confirmatory sentence is about **these trained policies**, the ones the paper releases.
- **No sentence claims anything about the training procedure as such** ("training in the simulator
  yields policies that..."). A procedure-level claim needs a test whose variance carries both the
  seed and the pair components. The two-condition rule of v1.1 did not: at equal components its size
  is about 0.055, against a nominal 0.025, by prof-stats's normal approximation. No such test has been
  checked on constructed null data, so none is pre-registered.
- **Seed variability is shown, not tested.**
  - For each seed `k`, `T_k` is the mean over pairs of `NS(ppo,k,p) - NS̄(b,p)`.
  - The 10 values `T_k`, the number of them above zero, and each seed's IQM are printed next to every
    comparison that involves PPO.
  - The paper describes them in words, without an interval and without a claim.

**Monte Carlo error** (prof-stats m3). When `n > 16`, the test is rerun with
`numpy.random.default_rng(20261224)`. Seed 20261223 decides. A classification that differs under the
second seed is reported as "Monte Carlo-unstable", with both p-values.

**No claim beyond the test stores** (prof-stats M2). The 12 test worlds are 3 stores x 2 windows x 2
draws, clustered by store and by store-window. An interval for stores outside the test set would rest
on 3 stores, and no such interval would be credible. The paper makes no claim about unseen stores, and
shows the per-store breakdown (7.3) instead.

### 7.3 Descriptive summaries

These describe; they decide nothing.

- **The bootstrap.** `B` = 20,000 stratified resamples, with `numpy.random.default_rng(20261223)` in
  the environment pinned by `uv.lock`. Each resample draws seeds with replacement within each world,
  and the 10 PPO training seeds with replacement. The same draws apply to every arm, and in the
  transfer study to every shift level. Percentile intervals use `numpy.quantile`'s default (linear)
  method.
- **A warning printed with every bootstrap interval resting on few seeds per world:**
  - on `P_LLM`, with two seeds per world these intervals are too narrow (roughly 83% coverage, an
    analytic approximation), and with one seed per world they carry no evaluation-seed variance;
  - in the shift study, when 8.7 uses seeds 0 to 4, the within-world variance is understated by a
    factor of about 0.8, so `s*` intervals are too narrow;
  - on the pilot's dev pairs, which have 5 seeds per dev world (1000 to 1004), the same holds for
    13.5's `RGM` and `WR_c` intervals and for `NS_dev(heuristic)`'s. They also condition on the 6 dev
    worlds and say nothing about other stores (prof-stats G1 r6 m1).
- **Per arm:** IQM of `NS̄` with its bootstrap interval; mean and median; a performance profile (the
  share of pairs with `NS̄` at or above `τ`, for `τ` on a 0.01 grid across the observed range, with
  bootstrap bands).
- **Per world and per store:** every arm on every test world, and on each of the 3 test stores, with
  IQM, mean NS, mean raw profit and the number of episodes.

### 7.4 Per comparison

- **Confirmatory comparisons:**
  - `Δ̄`;
  - the one-sided p-values in both directions, and the two equivalence p-values;
  - the interval at the family's `α`;
  - the number of pairs;
  - for PPO, the 10 values `T_k`.
- **For every comparison** (secondary):
  - the difference of IQMs;
  - the IQM of the paired differences;
  - `P(a > b)`: the mean over pairs of `1{NS̄_a > NS̄_b} + 0.5 · 1{NS̄_a = NS̄_b}`, with a bootstrap
    interval;
  - `Δ̄` with its unadjusted 95% interval from 7.2.

### 7.5 The list of comparisons

**Confirmatory.** Each family's `α` is 0.025 divided by its `k`, per direction.

- Where a family makes directional claims both ways (H2, H4a, and "the model ahead" in H1), the rate
  of any false directional claim is up to 0.025 in each direction, 0.05 in all (prof-stats G1 m3).
- The equivalence tests (7.6) run at the same `α`.

| Family | Comparisons | Pairs | `k`; one-sided `α` |
|---|---|---|---|
| H2 (primary) | C2.1 `ppo` against `heuristic`; C2.2 `ppo` against `pto` | `P_test` | 2; 0.0125 |
| H1 (secondary family) | C1.A, C1.B (C1.C): `ppo` against each `llm-X` | `P_LLM` | intersection-union; 0.025 |
| H3 | C3.1 `llm-A-practice` against `llm-A`; C3.2 `pac-A` against `llm-A`; (C3.3 `pac-B` against `llm-B`) | `P_LLM` | 2 or 3; 0.0125 or 0.0083 |
| H4a | for each of the 9 family-directions, the slope test in both directions (8.4) | `P_shift` | 9; 0.0028 per direction |
| H4b | for each of the 9 family-directions, the outermost-level test (8.4); condition 2 is H4a's lower side; condition 1 is C2.1 | `P_shift` | 9; 0.0028 |
| H5 | C5.1 `sft-small` against `sft-base`; C5.2 `sft-small` against each `llm-X` (intersection-union) | `P_LLM` | 2; 0.0125 |

- **Order.** H2 is the primary family and is reported first. H1 is a confirmatory secondary family,
  at its own `α`, reported after it (D-0071). The rows above are in reporting order.
- **The number of confirmatory comparisons** is:
  - H2: 2;
  - H1: 2 or 3;
  - H3: 2 or 3;
  - H4a: 9 slopes;
  - H4b: 9 outermost-level comparisons;
  - H5: 1 plus the number of prompted models, if the stretch tier runs.

  These are comparisons, not tests: the opposite-direction tests and the equivalence tests are on top.
  The paper states both numbers that ran.
- No adjustment is made across families. Each family answers a different research question and is
  reported as such, and the paper says so.

**Secondary.** These are labelled "secondary" wherever they appear, use unadjusted 95% intervals, and
follow the secondary wording of 7.6.

- **S1:** every remaining pair among `ppo`, `heuristic`, `pto`, `pac-A` and `pac-B`, on `P_test`.
- **S2** (the candidate narrower RQ2):
  - `llm-A-practice` against `ppo` and against `heuristic`, on `P_LLM`;
  - `pac-A` against `ppo` and against `heuristic`, on `P_test`;
  - `pac-A`'s shift curves against `heuristic` and against `ppo` (section 8).
- **S3:** every arm that calls a model, against every arm that does not, on `P_LLM`.
- **S4** (transfer):
  - every arm's robustness curve (IQM of `NS̄` against shift level);
  - the H4 analysis of `ppo` against `pto`, by the same rules;
  - the transfer gap (8.8);
  - the LLM transfer set (8.10).
- **S5** (robustness of the analysis), for every confirmatory comparison:
  - recomputed with `NS_h`;
  - with the IQM of paired differences instead of the mean;
  - with per-world normalisation (anchors averaged over the world's seeds);
  - with missing episodes imputed as 7.1 says;
  - for comparisons involving PPO, on the pairs where all 10 seeds are present (7.1).
- **S6:** the secondary metrics of 5.5, per arm, including the price-plausibility label.
- **S7:** the dev-test table. For each arm it gives the final dev score next to its test IQM and
  mean.
  - For PPO there are two dev scores: the tuning seed's, which carries the winner's curse of 30
    selections, and the mean of the 10 final seeds on the same dev pairs.
  - For each prompted model there are three: the kept prompt's evaluator score, labelled with the
    winner's curse of its 8 selections; and the kept prompt's and attempt 0's scores on the guard's
    fresh dev pairs (9.5).
- **S10** (elasticity sources, env_spec 5.2): every confirmatory comparison, split three ways by the
  SKUs' elasticity source:
  - `data` (P11);
  - `weak` (P27, drawn at an imprecise estimate);
  - edge, meaning `edge_inelastic`, `edge_elastic` or `wrong_sign` (P27, set at the band edge with
    `r = 1`).

  For each subset, `J`, both anchors and NS are recomputed from the per-SKU reward terms of env_spec
  14.3. SKUs are independent (env_spec D-0035), so their profits add. This checks the rival
  explanation in 11.2 that clipping at the band edge exaggerates price response.

  5.4's rules apply to each subset's own denominator: a pair with `D <= 0` on that subset is undefined
  there, and small gaps on that subset are listed. Each subset's SKU count is printed beside its
  results, since the edge subset may hold few SKUs (prof-stats r3, r4).
- **S11** (the pricing share, 5.6, D-0073): on `P_test`, and on the dev pilot's pairs, with S10's
  split.
- **S12** (exact re-scoring at P44 and P46; prof-or G1 M4, D-0087). At evaluation an arm receives no
  reward (env_spec 14.5), and the lost-sale penalty `π_L` and the leftover-stock value `v_T` enter only
  the score. So a frozen arm's trajectory on a pair is the same at any `π_L` or `v_T`. Every
  `tier1-v1` episode, anchors included, is therefore re-scored from its recorded lost units and end
  stock (env_spec 14.3), with no new runs:
  - at `π_L` = 0.5, P44's range end;
  - at `v_T` = 0.5, P46's lower end.

  Each arm's J, NS and the comparisons of H2 are reported under each. The anchors are re-scored,
  not re-planned: the oracle planned for `π_L` = 0 and `v_T` = 1, so under these scores it is no
  longer the reference planner's best effort, and the paper says so. `NS_h` is not reported under
  S12, because hindsight is not a bound for a score it did not optimise.
- **S13: the static-price gain that class H* forgoes** (prof-or G1 r3 M7; D-0098, D-0101, D-0102). It is a reference
  quantity, computed from each world's true parameters without any arm, so it is not a result of an
  arm.
  - **Its source** (D-0100). env_spec 14.3 records, per SKU once per episode, `static_profit[j]`:
    the expected profit over the window at each allowed grid index `j`. The record uses the world's
    true parameters, with stock not limiting, and depends only on the world. S13 reads it from
    `naive`'s official test episodes in `tier1-v1`, through the `static_profit` field of 5.1.
  - **S13 adds nothing.** The simulator writes the record into an episode that runs anyway, and the
    analysis reads only official episode records. So S13 adds no reader of the privileged channel
    (env_spec 14.4) and no run.
  - **Per SKU-world.** `Γ_{i,w} = max_j static_profit_i[j] - static_profit_i[5]`, over the allowed
    indices `j`, with index 5 being list: env_spec 5.2's "static gain over list", expressed in money. It uses the free
    pricing regime and stock not limiting, so it ignores inventory costs. It does not depend on the
    seed.
  - **Per test pair.** `SG(w,s) = Σ_i Γ_{i,w} / D(w,s)`: the gain in NS units, scaled by that pair's
    gap `D` (5.4). Pairs where `D` is undefined (5.4) are listed and left out.
  - **Summary:** the mean and the range over `P_test`, with the descriptive bootstrap of 7.3, and
    S10's split by elasticity source.
  - **It is printed beside C2.1,** in the H2 results table and text, with this fixed sentence:
    "A policy that set each SKU at its best static grid price would gain about `<SG>` of the
    naive-to-oracle gap over list prices on these test pairs, with stock not limiting (range `<lo>`
    to `<hi>`), computed from the worlds' true parameters. Class H* cannot learn that gain, by construction (4.10). C2.1's
    difference was `<Δ̄>`."
  - **What it is not.** It is not an estimate of how much of C2.1's difference came from pricing. No
    arm's prices are read.
  - It is secondary and decides nothing.
- **The split is required for every claim about pricing.** That covers any sentence that attributes an
  arm's advantage to its prices, every result of the elasticity family, S8, and the
  price-plausibility label. Each such claim appears with S10's three-way split beside it. A pricing
  claim that holds for one source only says so.
- **S8** (pricing regime, env_spec P47): every frozen tier-1 arm (`naive`, `heuristic`, `pto`, `ppo`,
  `pac-A`, `pac-B`, `oracle`, `hindsight`) is run again on `P_test` under the constrained regime, inside
  campaign `tier1-v1`. Reported: each arm's NS under both regimes, and S1's comparisons under the
  constrained one. The arms are not retuned for it. It shows how much of each arm's score depends on
  daily or above-list prices. `pricing_regime` is fixed at 0 in every unshifted, unvaried world, so
  PPO holds it at 0 (4.3, D-0159). S8's constrained-regime episodes are themselves varied for that
  rule (4.3, D-0167). PPO's held-input days there, expected on every day, and its untrained-input
  and clip-input shares are reported with S8, never with C2.1. **For the trained policies, S8 therefore measures how their
  scores hold up when the simulator clips the prices of a policy that cannot see the regime, not
  how they adapt to it** (prof-or G1 r6 M1). 8.6's sentence for held inputs goes beside their S8
  results.
- **S9** (operating costs at the top of their ranges): every frozen tier-1 arm on the 12 test worlds
  with seeds 0 to 4, with one parameter at a time at its upper range end:
  - holding rate P31 = 0.40;
  - order fee P32 = 1.00;
  - perishable minimum case, P42's perishable value = 12 (D-0114);
  - disposal cost P45 = 0.10.

  These worlds are built and sealed with the shift worlds at G2, and run in `shift-v1`. They answer
  "what happens to the ranking if a cost doubles".
  - **What they measure for the trained policies** (prof-or G1 r6 M1). The holding-rate, order-fee
    and disposal variants move store terms that the design fixes in every unshifted, unvaried world.
    PPO holds them at their fixed values (4.3, D-0159), while H*'s formulas read them (4.10). For the
    trained policies, those three variants therefore measure how robust a frozen policy that cannot
    see the cost is, not whether it adapts. The ranking they show is read that way, and the paper
    says so where S9 is reported. 8.6's sentence for held inputs goes beside PPO's S9 results.
  - The case-pack variant moves `case_pack`, which the shared per-SKU layout sees vary across SKUs,
    so PPO does see it (4.3). Its untrained-input share is reported with it.
- **Count.** The paper states the number of secondary intervals it reports.

### 7.6 Wording rules for the paper

- **Confirmatory.** "`a` is ahead of `b`" only if the one-sided test rejects at the family's `α`.
  "No difference was established" if neither direction rejects; never "no difference".
- **Practically equivalent** only if both equivalence tests reject at the family's `α`: the test that
  the difference is below `δ` (on `d_p - δ`) and the test that it is above `-δ` (on `d_p + δ`). This is
  TOST at one-sided `α`. With `α` = 0.025 it equals a 95% interval inside `(-δ, δ)`, which is more
  conservative than the usual 90%.
- **Secondary results** never say "ahead". They say "the 95% interval excludes zero (secondary,
  unadjusted, one of `N` secondary intervals)", with `N` from 7.5.
- **Scope.** Confirmatory sentences carry the scope of section 1: "these trained policies, on the
  held-out test store-windows of the same assortment, in the simulator they were trained in". No
  sentence generalises from these policies to the training procedure (7.2; D-0062, as carried by D-0077).
- Every number appears with its interval, the number of pairs and, for PPO, the 10 seed values.
- **No "long-horizon" claim** (prof-advisor G1 M2). The SKUs are independent (env_spec D-0035), list
  prices are statically optimal by construction, and the horizon that matters may be about a lead time
  plus a shelf life rather than 180 days. So the paper does not call the problem long-horizon. It
  describes the store as "50 independent single-item pricing-and-ordering problems over 180-day
  episodes". If Hari wants the term in the title (Q-021), evidence must be registered before the
  freeze. That would be a reference planner with its lookahead cut to lead time plus shelf life,
  compared with the full-horizon planner on dev worlds.

**Why `δ` = 0.05.** It is 5% of the profit improvement a perfect-knowledge planner gets over the naive
rule. That is a judgement, made before any data, of the smallest gain for which a retailer would
change systems. It is not derived from data. prof-or may revise it before the freeze. It is used in
the equivalence wording, in H4's condition 3 and in the flatness rule (4.3).

### 7.7 The analysis code

- **Task T3.7a** (D-0081) is where the stats-analyst writes and tests the analysis code on dev-world
  runs, before the first official test run. T3.7 waits for it. The code implements everything this
  section's tests check:
  - 7.2's sign-flip test on the mean paired difference, with its Monte Carlo second-seed rerun;
  - 7.5's family `α` values and its comparison list;
  - 7.6's equivalence tests and wording classes;
  - 7.1's uniqueness key and world-family assertion;
  - 7.8's sensitivity records.

  The tests include the test of 7.2 on constructed inputs whose answer is known:
  - symmetric null data, where the rejection rate must not exceed `α` beyond Monte Carlo error;
  - all-positive differences, which must give `p = 1/2^n` exactly, including a case in which every
    difference is equal;
  - a monotonicity check that the interval of 7.2 is an interval.

  These tests are code tests on constructed inputs. They are not runs of the study, and no number
  from them is a result.
- The lead freezes it (`./h freeze add analysis --paths analysis/...`) before T3.7 starts.
- The confirmatory numbers come from that frozen code. A later change to it is an amendment
  (section 12).
- The final analysis run (T7.2) recomputes every confirmatory number from all official inputs. An
  earlier analysis run (T3.8, T4.8, T6.3) must give identical numbers for identical inputs.
- **Task text** (prof-stats G1 B1). Under D-0081 the protocol governs where a task's text differs.
  Until Q-024, these tasks' texts should become:
  - **T3.7a:** "The analysis code implements 7.2's test, 7.5's families and alphas, 7.6's equivalence
    tests and wording classes, 7.1's uniqueness key and world-family check, and 7.8's records. It
    passes 7.7's tests on constructed inputs, and is frozen as `analysis` before T3.7."
  - **T3.8:** "One registered analysis run, using the frozen analysis code, produces the confirmatory
    tests of 7.2 for every family of 7.5, the descriptive summaries of 7.3, and the secondary analyses
    of 7.5, and registers each headline number as a claim." The interquartile means and bootstrap
    intervals it names are descriptive (7.3) and decide nothing.

### 7.8 What H2 and H1 can detect (prof-stats M7; G1 M1)

**H2, recorded before T3.7** (prof-stats G1 M1), for C2.1 and C2.2:

- **The dev pairs.** S7's dev runs give the 30 evaluator pairs (6 dev worlds, seeds 1000 to 1004)
  with PPO's 10 final seeds and both frozen classical arms. These runs exist before any test run.
- Let `σ̂_d` be the standard deviation of the 30 paired differences `NS̄(ppo,p) - NS(heuristic,p)`, or
  `- NS(pto,p)`.
- **The minimum detectable difference** at H2's `α` is `MDE = (z_{1-0.0125} + z_{0.80}) · σ̂_d / √120
  ≈ 3.08 · σ̂_d / √120`.
- **The power of the equivalence test** at `δ`, for a true difference of zero, is approximately
  `2 Φ(δ √120 / σ̂_d - z_{1-0.0125}) - 1`, floored at 0.
- **Both are printed as functions of `σ_d`**, as a short table with the estimate marked, because the
  sign-flip test's reference variance `Σ d_p²` includes the spread between the 12 clustered test
  worlds (7.2). H2's real sensitivity may therefore be lower than these formulas suggest. The dev
  pairs come from 6 worlds, and carry part of the between-world spread.
- They are recorded as a decision before T3.7, and printed next to H2 and in 13.2's
  not-distinguished sentence. They are on section 12's list of values that are not deviations.

**H1, recorded at the end of T4.4,** before any language-model test run, for each prompted model `X`:

- Let `σ̂_d` be the standard deviation of the dev paired differences `NS̄(ppo,p) - NS(llm-X,p)`. The
  pairs are every dev pair on which `llm-X` ran during prompt tuning (attempts 0 to 8), with PPO's 10
  final seeds evaluated on the same pairs.
- H1's minimum detectable difference is `MDE = 2.80 · σ̂_d / √n`. Here `n = |P_LLM|` at the cost step
  reached (9.6), and 2.80 is `z_0.975 + z_0.80`: one-sided 0.025, with 80% power.
- **It is printed as a function of `σ_d` as well**, as a short table of MDE against `σ_d`, with the
  estimate marked on it. The estimate is weak: with `n_e = 2` and seed 1000, the dev pairs behind
  `σ̂_d` are 2 distinct pairs (1 after cut 5), each played up to 9 times with different prompts. Its
  between-world part, which dominates on `P_LLM`, rests on 2 worlds (prof-stats n2).
- **At 6 pairs the formula does not apply.** The exact test then rejects only if all six differences
  are positive, so H1's power there is the probability of six positive differences. The paper says so
  instead of printing an MDE.
- It is recorded as a decision and printed next to H1. A "not supported" with a large MDE reads as
  uninformative, not as evidence that the arms are alike.
- **It is a rough planning number.** `σ̂_d` comes from few dev pairs and mixes prompt versions, and the
  formula uses a normal approximation. The paper says so.

## 8. Transfer study (RQ3)

Every frozen arm is evaluated, without retraining or retuning, on the test worlds with one family moved
at a time. Each arm keeps doing whatever it does online; for example, `pto` keeps estimating demand. The
transfer study runs whatever H2 shows.

### 8.1 Families and levels

How each factor acts on the simulator is env_spec section 12's (D-0032 option (c)). This protocol owns
the levels (D-0043). Each level is given in the spec's own factor, and each family's shift size `x`
(used in 8.4) is given next to it.

| Family (env_spec factor) | Levels down | Levels up | Shift size `x` |
|---|---|---|---|
| elasticity scale `s_b` (P50) | `s_b` = 3^(-1/3), 3^(-2/3), 3^(-1) ≈ 0.693, 0.481, 0.333 | `s_b` = 3^(1/3), 3^(2/3), 3 ≈ 1.442, 2.080, 3 | `|ln s_b|` |
| demand-level shift `s_D` (P51) | `s_D` = 2^(-1/3) - 1, 2^(-2/3) - 1, -1/2 ≈ -0.206, -0.370, -0.5 | `s_D` = 2^(1/3) - 1, 2^(2/3) - 1, 1 ≈ +0.260, +0.587, +1 | `|ln(1 + s_D)|` |
| lead-time shift `d_L` (P52), days | none | `d_L` = +1, +2, +3, +4 | `d_L` |
| shelf-life divisor `f_S` (P53) | `f_S` = 2^(-1/3), 2^(-2/3), 2^(-1) (longer shelf life) | `f_S` = 2^(1/3), 2^(2/3), 2 (shorter shelf life) | `|ln f_S|` |
| unit-cost shift `s_c` (P54): books that misstate the unit cost | `s_c` = (10/7)^(-1/3) - 1, (10/7)^(-2/3) - 1, -0.3 ≈ -0.112, -0.212, -0.3 | `s_c` = (10/7)^(1/3) - 1, (10/7)^(2/3) - 1, 3/7 ≈ +0.126, +0.268, +0.429 | `|ln(1 + s_c)|` |

- The exact expressions govern; the decimals are for reading.
- That makes 28 shift levels before the extension rule of 8.2. At the G1 values the rule adds lead
  time +5 and +6, which makes 30 levels and 360 shift worlds. T2.6's extension decision records the
  sealed count, and 7.1's row-count check reads it.
- H4's nine family-directions are elasticity, demand level, shelf life and unit cost, each down and
  up, plus lead time up.
- Lead time has no down direction. Every class's default book lead time is 1 day (env_spec P38,
  D-0116), the lead time both verified sources report, and the true lead time is at least 1
  (env_spec 12), so no class can be shortened. Each class's range starts at its default, so 8.2's
  envelope has no lower end either.
- **Naming.**
  - Draft v0 called the fourth family "spoilage rate". Spoilage in env_spec is deterministic
    (section 3), so the family is the spec's shelf-life divisor. A divisor above 1 means a shorter
    shelf life and more spoilage.
  - The fifth family is **books that misstate the unit cost**: `s_c > 0` means the books understate
    the true cost, `s_c < 0` that they overstate it. No invoice ever corrects them (env_spec 11). It
    is not a change in market prices, which a manager would see on the invoices. The paper uses this
    name.
- Because shelf lives are whole days (env_spec section 12), neighbouring levels can coincide for short
  shelf lives. The levels are kept as defined, and T2.6 reports the effective shelf lives at each
  level.

**Why these ranges.**

- The levels are log-symmetric and graded, three per side (lead time up: four), so a crossing can be
  located between levels.
- They are wider than the only retail precedent, which tested elasticity at x0.5 and x1.5 and demand
  at ±20% and found no break-even (related_work, RQ3 section).
- They are wide enough to change what the best policy does. These are arguments, not findings:
  - **Elasticity.** Under env_spec 5.2's rule, list price is each SKU's static optimum at its
    nominal elasticity. Any `s_b` other than 1 moves that optimum off list in the direction of the
    shift, by how much env_spec 5.2's table shows. So every level of this family changes the best
    price, wherever the grid and the SKU's allowed range let it move. This holds for every SKU.
  - **The unit-elasticity point holds only for some SKUs.** `|β| = 1` is where raising the price stops
    costing revenue. It lies inside the range, at the outermost down level `s_b = 1/3`, only for SKUs
    whose world elasticity `|β| = b̂ · r` is at most 3:
    - **At `r = 1`,** `|β| = b̂ = 1/g` under env_spec 5.2, so this means a book margin of at least one
      third. For drawn SKUs (`r ≠ 1`) the link to the margin is only approximate.
    - **Inelastic-edge and wrong-sign SKUs** sit at `1/g_hi` with `r = 1`. At P30's defaults they reach
      a magnitude below 1 at the outermost down level (2.22/3 and 2.86/3). At the end of P30's range
      a non-perishable inelastic edge may not (3.33/3).
    - **Elastic-edge SKUs** sit at `1/g_lo` and never reach it (4.00/3 and 6.67/3 at P30's defaults).
    - The design does not rely on every SKU crossing unit elasticity. It relies on the point above:
      every level moves the best price.
  - **Unit cost:** `s_c = 3/7` puts the true unit cost above the list price for any gross margin below
    30% (env_spec P30 sets the margins).
  - **Demand level:** halving mean demand makes slow sellers sparse enough that case packs and the
    order fee dominate.
  - **Lead time:** +4 days takes the short shelf-life class's lead time past its shortest shelf lives
    (env_spec P35, P38).
- Whether each family actually bites is checked, not assumed (8.9).

### 8.2 The extension rule, and the calibration envelope

The grid may widen but never narrow. Under this rule an existing level never moves. The one exception
is 3.5's: if the draw limits are ever widened, the whole grid in that family is rescaled by the same
factor, so that the innermost level stays outside the train-world spread.

- **The calibration envelope** of a family is what "the calibration's stated uncertainty" means in
  this protocol (prof-stats M10). It is computed in the family's shift size `x`, one end for each
  direction. For elasticity and demand level it is statistical. For lead time, shelf life and unit
  cost no calibration states an uncertainty, so the envelope is T2.5's assumed range (below), and the
  label calls it that (D-0155).
- **For elasticity**, take each SKU that the simulator draws, of source `data` or `weak` (env_spec
  5.2). For each, in each direction, take the widest of three things:
  1. the 95% sampling interval of the fitted elasticity, from the selected specification, as a
     ratio to its point estimate;
  2. the range between the fits with and without suspect stockout days, as env_spec 5.3 defines
     suspect runs and its second fits (D-0093);
  3. the range between the own-item and the department-pooled estimates, the unpooled fit being one
     of 5.3's second fits.

  The envelope's end in that direction is the **median over those SKUs** of these per-SKU widths.
- **Why the median, and why only drawn SKUs** (prof-stats N-M4).
  - A maximum over 50 SKUs would be set by the worst-identified one, for example an own-item estimate
    with almost no price variation.
  - The median describes a typical SKU's uncertainty.
  - Band-edge and wrong-sign SKUs have no draw in the simulator (`r = 1`, env_spec 5.2), so the
    data's uncertainty about them describes an estimate the simulator does not use.
  - T2.4 still reports every SKU's widths, the 80th percentile and the maximum, and whether each
    estimate rests on own-item or pooled variation and how much price variation it uses
    (lab-calibration).
- **For demand level**, the same three-part construction is applied to the item-store levels, and the
  end is again the median over SKUs.
- **For lead time, shelf life and unit cost**, the envelope is T2.5's recorded range, as a ratio to
  the nominal value, or in days for lead time. P38 keeps its range although it is CITED (D-0124).
  - **Where the range differs by shelf-life class,** the envelope's end in each direction, for the
    extension rule below, is the largest distance over the classes, and over each class's endpoints,
    as T2.5 computed it (D-0116, D-0125). So the grid reaches the widest class. Each level's label is
    set per class (below; D-0120).
  - **Arithmetic at the G1 values:** lead time's up end is +6 days (P38's non-perishable range, 1 to
    7, against its default of 1), beyond the grid's +4. So the rule below adds the levels +5 and +6,
    and +6 becomes `J` for lead time. H4's nine family-directions and its `α` are unchanged.

**The rule.** At T2.6, for each family and direction, if the envelope's end lies beyond the grid's
outermost level:

- the existing levels are kept;
- levels are added beyond them at the same spacing in `x` as the existing ones, until the first added
  level is at or beyond the envelope's end. For lead time, whole days are added;
- at most three levels are added in any direction. If the envelope reaches further than that, the
  outermost level carries the label "the envelope extends beyond the grid";
- the new outermost level becomes `J` for H4's condition 3 and for the categories (8.4, 8.5).

The result is recorded as a decision and sealed with the shift worlds at G2.

**Why keep the existing levels.** Replacing them with three levels spread out to a distant end would
lose the resolution near nominal, where a break-even is most likely, and could remove the old
innermost level. The spread rule of 3.5 is tied to that level.

**The label.** Each level is labelled "inside" or "beyond" its family's envelope. The label names
the envelope by its kind (D-0155, which supersedes D-0120 and D-0125 in this wording only;
prof-stats G1 r5 M1):

- **elasticity and demand level:** "the statistical calibration envelope". It is built from the
  calibration's own uncertainty (above);
- **lead time, shelf life and unit cost:** "the assumed range". It is T2.5's recorded range, an
  ASSUMPTION. P38's range is assumed although its value is CITED (D-0130).

The rules:

- **One label per class where the range differs by class** (lead time, shelf life, unit cost;
  prof-or T1.10 MA, D-0120). A factor moves every SKU at once (env_spec 12), so each level is
  labelled against each class's own envelope end. The level is "inside" only if it is inside for
  every class. Otherwise its label names the classes it lies beyond, for example "beyond the assumed
  range for short and medium SKUs". A level beyond for every class is "beyond the assumed range",
  with no class named.
- **Where a class's range is given per endpoint** (P30's `g_lo` and `g_hi`; P35's and P36's lower and
  upper days), a level is inside for that class only if every endpoint, moved by the factor as
  env_spec 12 moves it (whole-day rounding included), stays inside that endpoint's own range
  (prof-or T1.10 MC, D-0125).
- **Every range here is closed** (D-0129). A value moved exactly onto a range end is inside. Seven
  of the level-class labels below rest on this (prof-or G1 r5 m12, prof-stats G1 r5 m1):
  - lead time +1 (short), +3 (medium) and +6 (non-perishable);
  - shelf life's 2^(1/3), for both classes' lower ends (short 3 to 2, medium 8 to 6);
  - shelf life's 2^(-1/3), for both classes' lower ends (short 3 to 4, medium 8 to 10).
- **Arithmetic for lead time at the G1 values** (P38: short 1 to 2, medium 1 to 4, non-perishable 1
  to 7, every default 1):

  | `d_L` | short (own end +1) | medium (+3) | non-perishable (+6) | label |
  |---|---|---|---|---|
  | +1 | inside | inside | inside | inside |
  | +2, +3 | beyond | inside | inside | beyond for short SKUs |
  | +4, +5, +6 | beyond | beyond | inside | beyond for short and medium SKUs |

- **Arithmetic for unit cost at the G1 values** (P30). A level moves each band edge to
  `g' = 1 - (1 + s_c)(1 - g)`. The class ends, in `1 + s_c`, are 14/15 to 12/11 for perishables and
  16/17 to 18/17 for non-perishables:

  | `s_c` | `1 + s_c` | perishable | non-perishable | label |
  |---|---|---|---|---|
  | -0.3, -0.212, -0.112 | 0.7, 0.788, 0.888 | beyond | beyond | beyond |
  | +0.126, +0.268, +0.429 | 1.126, 1.268, 1.429 | beyond | beyond | beyond |

- **Arithmetic for shelf life at the G1 values** (P35, P36, with env_spec 12's rounding): `f_S` =
  2^(-1/3) and 2^(1/3) are inside for short and medium SKUs. The other four levels are beyond for
  both.
- T2.6 computes the labels of every family from T2.5's recorded ranges under these rules and records
  them with the extension decision.
- For elasticity and demand level the label measures statistical and modelling spread only. M5's
  prices are not randomised, so a level inside the envelope can still be far from the truth. For
  lead time, shelf life and unit cost it measures distance from a range we chose, which no data set
  measured.
- The paper therefore says "beyond the statistical calibration envelope" or "beyond the assumed
  range", as the family's kind is, and never "plausible" or "implausible".
- Every break-even is reported with its label, which names the classes beyond, if any. A location `s`
  between two levels is labelled by the same rule at `s` itself.

### 8.3 What changes in a shifted world

- **What changes** is env_spec section 12's, from the first prehistory day on (D-0032 option (c)).
  A shift world uses its base test world's key for parameter draws and shocks (env_spec 13, D-0093).
  So its draws and each pair's shocks equal the base world's, and only the shifted factor differs.
- **The anchors are rerun** in each shifted world: `naive`, and `oracle`, which knows the shifted
  parameters through the privileged channel.
- **What the arms know.** Every arm keeps its frozen knowledge: tuned constants, PPO weights, prompts,
  the practice playbook and the policy files. What a shifted world shows an arm is exactly what
  env_spec sections 10 and 11 say it shows. This protocol adds nothing.
- **Three reporting groups**, from env_spec section 11's table:
  - **Visible at day 0, in the store's history** (3 family-directions): demand level down and up, and
    lead time up.
  - **Visible during the episode, from the store's own records, without any particular action** (2):
    - a shorter shelf life shows whenever some unit reaches its true last day unsold. Where none does,
      the shift neither shows nor costs anything (env_spec 11);
    - a longer one shows once a cohort outlives its book life. That happens only if the arm holds
      stock that long.
  - **Visible only through the arm's own price moves, or never** (4):
    - elasticity down and up shows only after the arm moves a price away from list;
    - unit cost down and up never shows.

  The paper reports every RQ3 outcome in these three groups. This is a reporting structure, not a
  test.
- **The groups say what the observation shows any arm, not what each arm reads** (D-0159, D-0161).
  Lead time shows at day 0 in `pipeline`. H* reads that field by formula (4.10). The trained policies
  hold it at its fixed, empty value (4.3), so for them the lead-time shift shows only through its
  consequences: later arrivals and emptier shelves. The exception is if T3.6's record of the frozen
  configuration shows a feature that carries stock on order and is not held.
  - Wherever the groups are reported, lead time up is marked "visible at day 0 to the heuristic; to
    the trained policies only through its consequences". 8.6's sentence says the same.
- **Why three groups and not two** (env_spec response, P1).
  - Under env_spec, shelf life is mostly not visible at day 0. The prehistory has no write-offs, and
    day-0 stock is at most three days old (env_spec 8, 11).
  - It is not hidden either. A shorter shelf life shows in the store's write-offs whenever some unit
    reaches its true last day unsold, and where none does it has no effect. Either way no exploration
    is needed.
  - Putting it with elasticity and cost would mix a shift that any watching arm can see with shifts
    that only exploration, or nothing, reveals. The third group keeps "passively visible" apart from
    "needs exploration" and "invisible".
- **Why option (c), not D-0032's option (b).** RQ3 asks how wrong a simulator can be before a policy
  trained in it stops paying in a store that differs from it.
  - A real store's own history reflects its real demand level and lead time, and a deployed policy
    would see that history. So (c) is the honest model.
  - The parameters that no history reveals are price response and cost. These are exactly the errors
    that trace replay cannot supply (related_work sec. 5, item 6), and (c) already leaves them
    invisible.
  - Option (b), with every shift invisible at day 0, would add a start-of-episode transient that is
    not the misspecification RQ3 is about.

### 8.4 Curves, the nominal comparison, slope and the outermost level

- **Pairs.** Every point of a family-direction's curve uses the same base pairs: the 12 test worlds
  with the shift seeds of 8.7, shifted to that level. Level `j = 0` is the unshifted test worlds on
  those same seeds.
- **The curve.** `A_j = Δ̄(ppo, heuristic)` at level `j`, from the per-pair differences
  `d_{p,j} = NS̄(ppo,p,j) - NS(heuristic,p,j)`. Its points are descriptive; their intervals come from
  7.2 at the unadjusted 95% level.
- **The nominal comparison is C2.1, and only C2.1** (prof-stats B2).
  - H4's condition 1 is H2's classification of C2.1, on all of `P_test` (seeds 0 to 9), at H2's `α`
    of 0.0125. It is computed once.
  - The curve's `A_0` serves the slope and the locations only, never condition 1. When 8.7 uses seeds
    0 to 4, `A_0` uses those seeds; when it uses 0 to 9, `A_0` is C2.1's own statistic.
  - So H2 and H4 cannot classify the nominal comparison differently.
- **The slope.** For each base pair `p`, `γ_p` is the least-squares slope, with intercept, of
  `d_{p,j}` on `x_j` over `j = 0..J`. Because least squares is linear, the mean of the `γ_p` is the
  slope of the curve `A_j`. Condition 2 is the one-sided test of 7.2 on the values `γ_p`, that their
  mean is below zero, at `α = 0.025/9`. H4a (section 1) is this test together with its upper side,
  that their mean is above zero, at the same `α`.
- **The outermost level.** Condition 3 is the one-sided test of 7.2 on the values `d_{p,J} - δ`,
  that `A_J` is below `δ`, at `α = 0.025/9`. One level is pre-named, the outermost, so no test looks
  across levels (prof-stats M3).
- **`δ` is in NS units at every level.** NS at level `j` is normalised by that level's own oracle gap,
  so `δ` corresponds to a different amount of profit at each level. The paper prints, for `j = 0` and
  `J`, the mean oracle gap in currency, so a reader can translate `δ` into profit at both ends
  (prof-stats N-M3).

### 8.5 Outcome categories

Each family-direction falls into exactly one category. Locations use point estimates and are
descriptive. Every "established" uses a test at `α = 0.025/9` at the outermost level `J`, and only
there.

| Category | Condition | What is reported |
|---|---|---|
| **B** break-even within range | C2.1 supports `ppo`, and some `A_j` with `j >= 1` is at or below zero | `s`: the zero of the straight line between the last positive level and the first level at or below zero, on the `x` scale, reported in the family's factor of 8.1. "Reversal established" is added if the test that `A_J` is below zero rejects |
| **N** no break-even within the range | C2.1 supports `ppo`, and every `A_j` is above zero | the curve. "Advantage established at the outermost level" is added if the test that `A_J` is above zero rejects |
| **R** reverse crossing | C2.1 does not support `ppo`, and the test that `A_J` is above zero rejects | `s`: the first point-estimate crossing from at or below zero to above zero, interpolated in the same way. The trained policy was not established ahead without shift, and was established ahead at the outermost level |
| **U** no advantage at zero shift; break-even undefined | C2.1 does not support `ppo`, and that test does not reject | the curve. Any point-estimate crossing is noted as "not established" |
| **M** non-monotone | the point-estimate curve over `j = 0..J` changes sign more than once (overrides the categories above) | every crossing, and no single break-even |

- **The categories key on C2.1's classification alone; H4's support also needs `Δ̄(C2.1) >= δ`.**
  The two answer different questions, and the paper reports both:
  - a family-direction can fall in B without H4 being supported, when the point-estimate curve crosses
    but condition 2 or 3 is not established;
  - it can be supported while in N, when the advantage declined and fell below `δ` but stayed
    positive;
  - 8.6 fixes the sentence for each combination.
- **Uncertainty in `s`** (descriptive). In each resample of the bootstrap of 7.3, `s*` is computed by
  the same rule:
  - 0 if the advantage is already at or below zero at nominal in that resample;
  - "beyond the range" if the curve does not cross within it.

  The 95% interval of `s*` treats "beyond the range" as larger than any level. The share of resamples
  that are beyond the range is reported.

### 8.6 The sentences the paper uses

The angle-bracketed fields are filled from claims.

- **B:** "Under `<family>` moved `<direction>`, the trained policy's advantage over the tuned heuristic
  reached zero at an estimated `<s>` (95% interval `<lo>` to `<hi>`; in `<q>` of bootstrap resamples it
  did not reach zero within the range)." If H4 is supported for it, the paper adds: "The decline, and
  the advantage at the outermost level falling below `<δ>`, were both established."
- **N, H4 not supported:** "Within the pre-registered range of `<family>` (`<nominal>` to `<extreme>`),
  the trained policy's advantage over the tuned heuristic did not disappear. This bounds the simulator
  error the finding tolerates only within that range. It says nothing about larger errors or about
  real stores."
- **N, H4 supported:** "Under `<family>` moved `<direction>`, the trained policy's advantage over the
  tuned heuristic declined and fell below `<δ>` by the outermost level (`<extreme>`), but stayed
  positive throughout the pre-registered range. We do not claim that it reached zero."
- **Whenever C2.1 is supported but `Δ̄(C2.1) < δ`,** every family-direction's sentence is preceded by:
  "The nominal advantage was itself below `<δ>`, the smallest difference of interest, so H4's question
  of when it disappears does not arise. The curves below are descriptive."
- **R:** "Without shift, the trained policy was not established ahead of the tuned heuristic
  (`<C2.1>`). Under `<family>` moved `<direction>` it moved ahead from an estimated `<s>`, and was
  established ahead at the outermost level."
- **U:** "Without shift, the trained policy was not established ahead of the tuned heuristic, and it
  was not established ahead at the outermost level of `<family>` moved `<direction>`. No break-even is
  defined."
- **M:** "The advantage changed sign more than once across `<family>` moved `<direction>` (at
  `<s_1>`, `<s_2>`, ...). We report the curve and give no single break-even."
- **H4a, for each family-direction** (D-0084):
  - "As `<family>` moved `<direction>`, the trained policies' advantage over the tuned heuristic
    declined (slope `<γ>` per unit of shift size, interval `<lo>` to `<hi>`)";
  - or "...rose (...)";
  - or "...did not change by an amount the design could establish".

  These sentences stand whatever H2 shows. When a classical arm is ahead at nominal, "advantage"
  means the signed difference, and a rise means the trained policies close on the heuristic or pass
  it.
- **Summary:** "Of the nine family-directions, the advantage was established to decline in `<n_down>`
  and to rise in `<n_up>` (H4a). H4b was supported for `<n_H4>`. By category, `<n_B>`
  showed a break-even within the range, `<n_N>` none within the range, `<n_R>` a reverse crossing,
  `<n_U>` no advantage at zero shift and `<n_M>` a non-monotone curve."
  - **Every count is given twice** (D-0161; prof-advisor G1 r6 M-A, prof-stats G1 r6 M1, prof-rl G1
    r6 minor). The summary gives each count over the nine and over the family-directions whose levels
    move no input in the frozen held set `C` (4.3), and names the ones left out: "Leaving out
    `<excluded>`, whose decline is partly built into the design (section 4.3), the advantage was
    established to decline in `<n_down'>` and to rise in `<n_up'>` of `<n'>`, and H4b was supported
    for `<n_H4'>`. By category, `<n_B'>` showed a break-even within the range, `<n_N'>` none within
    the range, `<n_R'>` a reverse crossing, `<n_U'>` no advantage at zero shift and `<n_M'>` a
    non-monotone curve." At the G1 values, under the registered layout, the one left out is lead time
    up.
  - The counts are then given for each of the three groups of 8.3, with lead time up marked as 8.3
    says:
    - the three family-directions visible at day 0;
    - the two visible during the episode;
    - the four visible only through price moves, or never.
- **The untrained-input share beside each curve** (D-0159). Beside each family-direction's curve, the
  paper prints PPO's untrained-input share at each level (4.3, 5.1). It shows how often the shift took
  an input outside what that policy's own training had covered, for example stock left to age longer
  at a lower demand level. The clip-input share is printed beside it. Both carry as their reference
  the frozen arm's share on S7's dev pairs, read descriptively (4.3, D-0174). The values for training
  seeds 100 to 109, and the clip-input share per field, go in the appendix. Printed with them are
  4.3's statements and T3.6's record of the scales and the normaliser, its clip included (D-0168,
  D-0170, D-0174, D-0175). The statements are: frequency rather than effect; single inputs rather
  than combinations; the clip-input share as an upper bound on how often a rarely-varied input was
  clipped, silent on moves inside the clip. At the demand-level levels, a unit
  count in `C_run` is scaled by the shifted world's capacity (env_spec 8), while inputs outside
  `C_run` keep their training spread. So the substitution's units move with the level (prof-rl G1 r8
  minor).
- **A shift that reaches the trained policies through held inputs** (D-0153, D-0159; prof-rl G1 r5,
  r6).
  - **When it applies.** The sentence below is used for every family-direction, and for S8 and each
    S9 variant, whose levels move an input in the frozen held set `C` (4.3). `C` is fixed by
    env_spec's rules and the frozen feature map and layout, so this is known before any test run.
  - **At the G1 values,** under the registered shared per-SKU layout, it applies to lead time up
    (`pipeline`), S8 (`pricing_regime`), and S9's holding-rate, order-fee and disposal variants (7.5).
    It does not apply to longer shelf lives or to S9's case-pack variant, unless the frozen layout
    reads inputs per SKU position.
  - **The sentence**, placed after the family-direction's other sentences: "In this family the shift
    first shows in `<inputs>`, which the design fixes in every world the trained policies were trained
    and tuned on: `<reason>`. The trained policies hold those inputs at their fixed values (section
    4.3), so they meet the shift only through its effect on the inputs they read. [The tuned heuristic
    reads them by formula.] Part of any decline here is therefore built into the design."
  - If T3.6's record of the frozen configuration shows that a feature not held carries stock on
    order, the lead-time sentence also names it: "The policies also read stock on order through `<feature>`, which varied in
    training."
  - The clause in square brackets is used only where H*'s formulas read the inputs (4.10). They read
    `pipeline`, `holding_rate`, `order_fee`, `disposal_rate` and every `on_hand` age bin, but not
    `pricing_regime`.
  - **For lead time,** `<inputs>` is "the stock on order (`pipeline`)". `<reason>` is "every lead time
    in training is one day, so no order is ever outstanding when the policy observes the store". The
    paper prints `ppo-ref`'s transfer gap at +6 (8.8) beside it.
- **Labels.** Every location `s` carries its two labels (D-0155):
  - inside or beyond its family's envelope, worded by its kind (8.2): "the statistical calibration
    envelope" or "the assumed range", naming the classes beyond, if any (D-0120);
  - inside or outside the train-world spread (3.5).
- **The cost family** is always called "books that misstate the unit cost" (8.1).

### 8.7 Seeds for the shift study

- The shift study uses seeds 0 to 9 at every level, `j = 0` included.
- When T6.1 starts, the run-operator projects the CPU time of `shift-v1` from T3.3's measured oracle
  and hindsight costs and the arms' measured throughput. If that projection exceeds 14 days on the
  recorded machine, seeds 0 to 4 are used at every level, `j = 0` included. The S9 worlds always use
  seeds 0 to 4.
- The choice is recorded as a decision before the first shift run. It depends on cost only.
- **The same reduction is also step 4 of the scope cuts** (10.9, D-0076). If time runs short, it may
  be taken under that order, after steps 1 to 3, by the same decision before the first shift run. It
  never removes a seed that has already run: seeds 0 to 4 at every level, or 0 to 9 at every level,
  never a mixture.
- Condition 1 of H4 is unaffected, because it is C2.1 (8.4).

### 8.8 The transfer gap (secondary)

- `ppo-ref` is the frozen PPO configuration, retrained at budget `E` on the 36 train worlds shifted to
  the outermost level of each of the nine family-directions, with seeds 200 to 202.
- Its training runs declare `--worlds train`. Shifted train worlds keep their base family, train, and
  record their shift factor and base world (env_spec 12, 14.7; D-0082).
- It is evaluated on `P_shift` at that level, in `shift-v1`.
- Transfer gap = `IQM(ppo-ref) - IQM(ppo)` at that level, with bootstrap intervals (7.3).
- **Who may use shifted train or dev worlds** (env_spec response P4). Only two kinds of run:
  - `ppo-ref`'s training;
  - the bite check of 8.9, in the pilot.

  No tuning loop, development run, other pilot run or other arm may. The integrity-auditor lists every run whose
  episode records carry a shift factor on a train or dev base, at each arm freeze and before T6.1.
  Any run outside these two kinds is a deviation (section 12).

### 8.9 Does each shift bite?

**In the pilot, on dev worlds** (prof-advisor G1 M4; the T1.7 memo, A4; D-0091).

- **When:** in T3.3a, beside the pilot (10.1), on the frozen simulator. It needs the oracle (T3.3),
  and on an unfrozen simulator it would describe a store that may still change.
- **What runs:** `oracle` only, on the 6 dev worlds shifted to each family-direction's outermost
  level, declared `--worlds dev` (env_spec 12, 14.7), at seed 1000. For lead time it also runs at
  +4, the outermost level before 8.2's extension (D-0153; prof-stats G1 r5 m3). Its comparison is
  the pilot's nominal oracle run on the same world and seed.
- **What is reported:** the oracle's mean price and mean order quantity, relative to nominal, for each
  family-direction. For lead time it is reported at +4 and at the outermost level, so that D-0116's
  wrong-if (the added levels change nothing that +4 does not) can be read. The two rows are printed
  side by side with no threshold: whether the wrong-if fired is not decided by this protocol, and
  nothing changes either way, since the grid never narrows (prof-stats G1 r6 m3).
- **What it may change: nothing.** A family that changes neither is reported as "did not change the
  oracle's behaviour on dev worlds". It still runs, the grid is not changed, and H4's `α` stays at
  0.025/9.
- **Why it may not drop a family.** It shows whether the optimum moves, not whether the arms are
  disturbed. A shift that leaves the oracle's actions unchanged still changes what the trained and
  tuned arms observe, so it can still move the advantage curve, which is RQ3's question. Six dev
  worlds at one seed are also too thin to remove a pre-registered test.
- **It creates no forking path.** No compared arm runs in it.

**After the campaign, on test worlds** (T6.4). At each family's outermost levels, the paper reports
the oracle's mean price and mean order quantity relative to nominal. A family that changes neither is
reported as "did not change the oracle's behaviour". It is never dropped.

### 8.10 Arms that call a model, under shift

- `pac-A` and `pac-B` run on the whole grid, since they make no calls.
- `llm-A` and `llm-A-practice` run on the **LLM transfer set**: elasticity x1/3 and x3, and demand
  level x0.5 and x2, on the six hash-selected worlds of section 6, with seed 0. That is 24 episodes
  per arm. The set is the first thing cut under 9.6. Its comparisons are secondary.

## 9. Language-model arms

### 9.1 Models

- Two or three models, named by Hari at G1 (D-0006, D-0015). The first one named is model A.
- Exact model IDs and the serving provider are frozen at T4.4.
- Every call goes through the logged client (T4.1), via OpenRouter, with the serving provider pinned
  and no fallbacks wherever OpenRouter allows it.

### 9.2 Information parity

- Every language-model arm receives the same observation as the RL policy, through the text wrapper.
  What that observation contains, and the parity test that proves the text carries exactly it, are
  env_spec sections 10 and 14.2.
- It also receives the wrapper's **rules text**, within the limits env_spec section 14.2 sets.
- Prompts, playbooks and instructions written for this experiment never state a world's true
  parameter values, an episode length or the days remaining, a store, window or split identity, or
  anything about test or shift worlds (env_spec section 11).
- They may state the form of the demand model in env_spec 5.1, without coefficients, because every
  arm's designer may know it (4.8).
- The rules text is written from env_spec before attempt 0, frozen with the prompts, and given to the
  policy-as-code model too.

### 9.3 Context policy (the same for every model)

- **One call per simulated day.** There are no read tools and no extra turns.
- **The system message** is the frozen prompt, including the rules text. For `llm-A-practice` it also
  includes the frozen playbook, at most 2,000 tokens.
- **The user message** contains:
  - today's whole observation, as the wrapper renders it. This includes the histories of sales,
    prices, sold-out flags and write-offs (env_spec section 10, P04), so every field is in the message
    and nothing needs a read tool;
  - the agent's notes, at most 2,000 tokens as the wrapper counts them, which it wrote the day before.
    The notes start empty in every episode.
- **The response** is one structured object: a price and an order for every SKU, and the new notes.
- Nothing else is added: no window of past messages, and no summary of past actions beyond what the
  model chose to keep in its notes.

**Why.**

- The whole observation is what the RL policy sees, so information parity is exact. Its histories
  (env_spec P04) already span several weekly cycles.
- The notes are the model's only memory. They are capped, are the same for every model, and bound
  the cost.
- One call per day is what PLAN.md specifies, and it keeps cost predictable. T2.7 reports the tokens
  of the rendered observation, and T4.3 measures the real cost.
- If the rendered message does not fit a chosen model's context window, that model cannot be used as
  specified. Hari then chooses another model at G1 or T4.3. The message is never cut.

### 9.4 Invalid output and other events

How a reply becomes an action is env_spec's, and this protocol does not restate it: which fields are
unusable, which values are clipped, and what a SKU with an unusable field gets (sections 6 and 14.2,
D-0034). This section adds only what happens around a call, and what is counted. The rules are the
same for every model, fixed before testing, and every event is counted.

A **whole-day fallback** below means that the wrapper is given no usable field for any SKU that day,
so env_spec's per-SKU rule applies to every SKU.

| Event | What happens | Counted as |
|---|---|---|
| transport error: an HTTP error status, a refused or dropped connection, or a rate-limit response | one retry after 30 s; if that fails, whole-day fallback | `fallback_days_transport` |
| timeout: the request was accepted, but no complete reply came within 600 s | whole-day fallback, no retry. This is the model's behaviour (long reasoning), not an outage, and never counts towards an infrastructure failure (10.4) | `fallback_days_timeout` |
| the reply as a whole cannot be parsed | whole-day fallback; no repair turn and no retry | `fallback_days_parse` |
| refusal (provider refusal flag or finish reason) | whole-day fallback | `fallback_days_refusal` |
| some SKU fields unusable, or some values clipped | as env_spec section 14.2 says | `fallback_sku_fields`, `price_clips`, `order_clips`, from env_spec's counts. The two clip counts are the SKU-days that env_spec 6 clips, as the view's flags show them: the allowed price range, the constrained regime's rule and the capacity headroom. They mean the same for every arm (D-0178) |
| an order above Q_max | set to Q_max by the wrapper, then clipped like any order (env_spec 14.2). The set-down is not a clip | `order_qmax_setdowns` (5.1), not one of the end-of-episode summary's eight counts (D-0178) |
| notes over the cap (9.3) | truncated to the cap | `notes_truncations` |
| a call served by a model or provider other than the frozen one | the episode is an infrastructure failure (10.4) | `served_model_mismatches` |

**Other arms.**

- **Policy-as-code** output is model-written. If its policy raises an exception, returns an action
  outside the action space, or takes more than 5 seconds on a day, that day gets a whole-day fallback,
  counted as `fallback_days_exception`.
- **Arms without model-written code** (`naive`, `heuristic`, `pto`, `ppo`, the bounds). An exception,
  or an action outside the action space, is the programming error env_spec section 6 says it is: the
  run fails. It is not an infrastructure failure and is not retried (10.4). Its episodes are reported
  as not completed.
- Clips happen to every arm alike (env_spec section 6) and are reported per arm (5.5).

### 9.5 Prompt tuning

- **Attempt 0** is the baseline prompt, written from the rules text before any dev episode with a model.
  The cost pilot's 30-day episode (T4.3) uses it, on a train world, never a dev world, and is not an
  attempt. It records tokens and cost only, and computes no score (4.2, prof-rl G1 B2).
- **Attempts 1 to 8** may change the prompt file and its call parameters (temperature, reasoning
  setting, maximum output tokens). They may not change the context policy, the rules text, the action
  schema, the fallbacks or the wrapper.
- **The LLM dev evaluator** plays the first `n_e` dev worlds in `h(llm-dev, world_id)` order, with seed
  1000, at full length, and scores them by mean NS. `n_e = 2`; the cost rule may cut it to 1.
- **The keep rule** (4.2) uses `c` = 0: an attempt is kept if its mean paired improvement over the
  kept prompt, on the evaluator's pairs, is positive.
  - **Why `c` = 0.** With 2 episodes no threshold could tell a real prompt improvement from noise, and
    one large enough to guard against noise would keep nothing. That would leave H1's
    comparison facing an untuned prompt.
  - **What it costs, stated plainly** (prof-stats N-M2). A zero threshold keeps a truly worse attempt
    whenever its noise exceeds its deficit, close to half the time for small deficits. After 8 steps
    the kept prompt can sit below attempt 0. That error lowers the prompted arm's score, which
    **favours H1**. v1.1 said `c` = 0 could not sandbag the prompted arm. That
    was wrong.
- **The guard against a degraded prompt.** Before the prompt is frozen, the kept prompt and attempt 0
  are compared on fresh dev pairs that tuning never used:
  - the next 2 dev worlds in `h(llm-dev, world_id)` order after the evaluator's, with seed 1030;
  - the kept prompt is frozen only if its mean paired difference over attempt 0 on these pairs is
    positive. Otherwise attempt 0 is frozen;
  - if no attempt was kept, there is nothing to compare, and attempt 0 is frozen.

  The guard is itself noisy: 2 pairs. But it is symmetric between the two prompts, and it reduces the
  systematic drift that 8 noisy keeps can produce. It does not remove the bias toward H1. The
  paper prints both prompts' guard scores, the evaluator scores, and this paragraph's statement of the
  bias, next to H1.
- **Cost.** The guard adds 4 episodes per model: 2 prompts on 2 pairs. They are in the projection of
  9.6.

### 9.6 The cost rule (applied at T4.3)

**The full plan:**

- every model Hari names;
- `pac-B` if there are at least two models;
- `P_LLM` = all 12 test worlds with seeds {0, 1}, 24 pairs;
- the LLM dev evaluator with 2 episodes per attempt;
- 6 practice episodes;
- the LLM transfer set.

**The projection.** T4.3 measures, for each model, the cost per simulated day (one 30-day episode on a train world)
and the cost of one policy-as-code iteration. From these it projects the cost of all remaining
language-model work: prompt tuning (attempts 0 to 8) and its guard (9.5), practice and reflection, policy-as-code
iterations, test episodes and the transfer set.

**The cuts.** If the projection exceeds 90% of the API cap still unspent, the cuts below are applied
one at a time, in this order, until it fits:

1. Drop the LLM transfer set.
2. Drop `pac-B`.
3. Reduce `P_LLM` to the six hash-selected worlds with seeds {0, 1}: 12 pairs.
4. Drop `llm-C`, if Hari named it.
5. Reduce the LLM dev evaluator to 1 episode per attempt.
6. Reduce `P_LLM` to the six worlds with seed {0}: 6 pairs. H1 stays confirmatory, since its smallest
   attainable p-value, 1/64, is below 0.025. H3 and H5 become descriptive, since 1/64 is above their
   `α` (section 1, 7.2).
7. Stop. Hari decides between a cheaper model, fewer models and a higher cap before any further
   spend.

The step reached is recorded as a decision at T4.3, before any language-model run on test worlds. The
cost rule depends on measured cost only.

**How these cuts sit with the scope cuts of 10.9** (D-0076). The two lists have different triggers:
these are for money, those are for time. They agree.

- Both drop the language-model arms in the same order: the transfer set, then `pac-B`, then `llm-C`.
- Steps 3, 5 and 6 above reduce precision, not scope. They have no place in D-0076's list and come
  only from the cost projection.
- H5 and the fine-tuning tier, the first scope cut, are outside this projection: they spend GPU money,
  not API money.
- Neither list ever cuts H2, the tuned heuristic or `pto`, the oracle or the normaliser.

### 9.7 The practice arm

- Six practice episodes, one per dev world in `h(practice, world_id)` order, with seed 1020, played
  with `llm-A`'s frozen prompt. Episode e's system message also holds playbook e - 1 in the playbook's
  place (9.3). For e = 1 the playbook is empty (D-0149).
- After each episode there is one reflection call. Its prompt is fixed before the first practice
  episode and is not tuned. Its input is the wrapper's end-of-episode summary of that episode
  (env_spec 14.2, D-0149) and the current playbook, and nothing else. Its output is the new
  playbook, at most 2,000 tokens.
- The sixth playbook is frozen with `arm:llm-A-practice`.
- **What the summary shows** (D-0149). The episode's accounting at book values, as means per day,
  for the store and for each SKU, with the counts of 9.4. env_spec 14.2 lists the fields.
  - Every value is computed from what the arm observed and sent during the episode. None comes from
    the reward, the episode record or a privileged channel.
  - It includes profit. Every practice world is an unshifted dev world at pi_L = 0 and v_T = 1. There
    the summary's profit times the days equals the episode's `profit` J, which is the sum of the
    rewards a training view would return.
  - It shows no demand or lost units, no true value, no NS or other normalised score, no day count or
    date, and no world, store or window identity.
  - Practice episodes use the evaluation view (`train=False`, env_spec 14.5, D-0134), so the view
    returns no reward on any day.
- **Who sees it, and when.** Only this reflection call, once after each of the six practice episodes.
  No daily call, no other arm and no evaluation builds or receives a summary. That covers the LLM dev
  evaluator, the guard of 9.5, the cost pilot, the official test and shift campaigns and the LLM
  transfer set. The frozen `llm-A-practice` makes no reflection call, and its playbook does not change
  after the freeze. `pac`'s inputs are those of 9.8.
- **Why profit, and why nothing more** (H3; D-0156 corrects D-0149's first reason).
  - Without an outcome measure, a reflection cannot see what went well or badly in an episode, and
    C3.1 would then fail partly by construction.
  - **What profit allows, and what it does not.** Within one episode, the summary's profit lets the
    reflection compare SKUs and cost terms. Across episodes it does not compare playbooks. Episodes e
    and e + 1 run on different dev worlds, which are different stores, so a change in profit between
    two summaries confounds the playbook with the store (prof-stats G1 r5 M2). Only a normalised
    score would remove the store, and that is the oracle-based score rejected below. H3 names this as
    a candidate reason for a null.
  - Demand, lost units and true values are hidden from every arm (env_spec 11), and SKU identity is
    stable across worlds (D-0047). A playbook could carry them into the test worlds, and C3.1 would
    credit that information to practice. An oracle-based score would add a number computed from the
    dev world's true parameters. Practice has no keep rule, so it does not need one.
  - Book-value profit is the outcome every keep rule scores through NS. The arm could compute it from
    its own observations, so a gain from practice measures learning from experience.
  - The paper lists the summary's fields next to H3.
- **Checked at the freeze** (D-0156; prof-rl G1 r5 minor). At `arm:llm-A-practice`'s freeze, the
  integrity-auditor reads the frozen playbook against 9.2's list of what no playbook may state, and
  4.7's window end dates: a true parameter value, an episode length or the days remaining, a store,
  window or split identity, the end date of any published window, anything about test or shift
  worlds (D-0149's wrong-if). It records any hit as a deviation (section
  12). It also records the number of distinct SKU labels (S01 to S50) the playbook names, which H3
  reports beside C3.1 (10.10, T6.0).

### 9.8 Policy-as-code

**Who edits, and how.** A scripted loop through the logged client, with model A (B for `pac-B`). The
instruction prompt (`prompts/pac.md`) is fixed before iteration 0 and is not tuned. No coding agent is
used.

**Why this way.** It is logged call by call, it is reproducible in its inputs, its cost is bounded, and
its model sees only what the loop gives it.

**The loop:**

- **Iteration 0:** the model writes `policy.py` from the rules text and the policy interface
  documentation (the observation fields of env_spec section 10 and the action space).
- **Iterations 1 to 30.** The model's input is:
  - the rules text and the interface documentation;
  - the current kept `policy.py` and its dev results (mean NS, NS per world, secondary metrics);
  - the last attempt's diff and its results.

  Its output is one complete new `policy.py`. The file is scored by the tier-1 evaluator, and the keep
  rule of 4.2 applies, with `pac`'s paired threshold `2 · sd(d_e) / √30`.
- The instruction may state the demand model's form, without coefficients (4.8, 9.2).
- One call per iteration, plus one retry for a transport error. A reply that is not a complete file is
  a crashed attempt.

**What the file may do.**

- It is Python using only the standard library and numpy.
- It has no file, network or simulator access, and it reads only the observation passed to it.
- It gets 5 seconds per simulated day.
- T4.6 runs the no-peek test on it.

**A known asymmetry.** The classical arms may fit their parameters inside a simulator budget; the
policy-as-code arm may not. The paper states it.

## 10. Order of work, stopping, failures and retries

### 10.1 Order of work, and freeze before testing

- **The orderings this protocol binds** (D-0081). The lead enforces them at dispatch until Q-024 lets
  task dependencies carry them:
  - T2.4 reads M5 sales only after the margin band P30 is recorded and after T2.5's decision on the
    M5 retailer's gross profit rate (13.5; D-0122), and applies env_spec 5.3's calibration rules,
    which are fixed before any data are read;
  - the T2.9 dev-window end-game probe (4.7) passes before any tuning loop or the pilot;
  - T3.3a, the pilot, after T2.12 and before T3.5 and T3.6 (below);
  - T3.6 after T3.3, since the tuning metric needs the oracle;
  - T3.7 after T3.7a, the frozen analysis code (7.7);
  - T3.7a's H2 sensitivity record (7.8) after T3.6, since it reads S7's dev runs of the frozen arms;
  - every arm frozen before any official run on test or shift worlds (below).
- **Before T2.4 reads any M5 sales:** the margin band P30 is recorded, as env_spec 5.2 step 0 says
  (3.5). The integrity-auditor checks this order at G2.
- **The Phase 2 pilot, before any tuning** (D-0073). It is the cheapest experiment that could show
  the study has little to find.
  - **When** (D-0081; prof-or G1 M2, prof-rl G1 M2, integrity-auditor G1 M1). Only after all of
    these:
    - the simulator freeze (T2.12, `sim-v1`);
    - the T2.9 dev-window end-game probe has passed (4.7);
    - T3.1 (the heuristic) and T3.3 (the oracle and `oracle-list`) have delivered code that passed
      review.

    And before T3.5 and any T3.6 tuning loop. Running on the frozen simulator means the heuristic's
    attempts 1 to 5 are made on the same simulator as its attempts 6 to 30, PPO's 30 and the test
    worlds. Any later simulator change is a bug under 10.6, which stales them.
  - **What.** Registered dev runs on the dev evaluator's 30 pairs (6 dev worlds, seeds 1000 to 1004):
    - `naive`, `oracle` and `oracle-list`;
    - `heuristic` at attempt 0, then attempts 1 to 5 under 4.2's rules. These are the first five of
      its 30 attempts, not extra ones. Its loop continues from attempt 6 in T3.6, so the budgets stay
      matched;
    - the bite check of 8.9: `oracle` alone on shifted dev worlds, reported and never acted on.
  - **What it gives,** recorded with run IDs:
    - the pricing share on dev, `PS_dev` (5.6), beside the oracle's own `NS_h`;
    - the heuristic's dev score after attempt 5, `NS_dev(heuristic)`: the mean NS of its kept version
      on the evaluator, with its within-world bootstrap interval (7.3). It carries the winner's-curse
      label of S7, since it is the best of up to six versions on the same pairs it was chosen on
      (prof-stats G1 m1);
    - the heuristic's `NS_h` on the same pairs;
    - `D / J_oracle` by pair (5.6);
    - H*'s capacity-clip rate and its estimation-fallback counts for each version run, by shelf-life
      class (4.10);
    - the store realism quantities of 13.5, `RGM` and `WR_c`, for `heuristic` at attempt 0, each with
      its descriptive bootstrap interval (7.3), with `naive`'s and `oracle`'s beside them (D-0117,
      D-0118; prof-stats G1 r5 M3).
  - **What each result triggers**, fixed now:
    - **always:** every number above is reported in the paper as a dev-world pilot;
    - **always:** 13.5's margin and spoilage sentences, each chosen by its fixed bounds;
    - **if `NS_dev(heuristic) >= 0.9`:** the paper says that a lightly tuned heuristic closed most of
      the gap to the reference planner on dev worlds, so H2 had little headroom relative to it, and
      the abstract says so (13.5). The trigger reads the point estimate, and 13.5's sentence says so;
    - **if `PS_dev <= 0.1`:** the paper calls itself an ordering study with markdowns, and the
      abstract says so (13.5, D-0074).

    The thresholds 0.9 ("near 1") and 0.1 ("near zero") are judgements made before any data.
  - **What it never triggers.** No pilot result may change any of these:
    - the simulator, which is frozen by then;
    - the margin band P30;
    - the shift grid;
    - the arms, their budgets, the hypotheses or the analysis.

    Reshaping the store after seeing how much room a learner has would be a forking path at the level
    of the environment. A simulator change after the pilot needs an independent cause, such as a bug
    or an exploit found by the tests or the red team. It is handled under 10.6, in a decision that
    states the pilot's results were known, and the board reviews it.
  - **Review.** T3.3a's results are reviewed by prof-stats as well as its named reviewers, since they
    feed the framing rules (prof-stats G1 m2). Under D-0081 the lead adds prof-stats at dispatch until
    Q-024.
- Before the first official run on test or shift worlds, every arm of `tier1-v1` and `llm-v1` is frozen
  (`./h freeze add arm:<name>`), and so is `analysis` (7.7). This prevents what one arm's test results
  show from reaching another arm's tuning.
- **The exception.** If the language-model arms cannot be frozen (no API key, the budget, or Hari's
  decision), Hari may release `tier1-v1` by a decision. Arms frozen after that are labelled "frozen
  after tier-1 test results existed" wherever they appear. The stretch arms always carry that label.

### 10.2 Who may read test results

No agent who edits an arm's tuned file opens official test or shift outputs before that arm is frozen.

### 10.3 No interim looks

- No comparison on test or shift worlds is computed until the campaign it belongs to has finished.
- No campaign's design depends on another campaign's test results.

### 10.4 Infrastructure failures

- **What counts:**
  - loss of the machine or process;
  - out-of-memory or disk failure;
  - a provider outage, meaning transport fallbacks (9.4) on more than 18 of 180 days;
  - a served-model mismatch.
- **What does not count:** timeouts, parse failures and refusals are the model's behaviour (9.4).
  They never make an episode an infrastructure failure, however many there are (prof-stats M5).
- **What happens:**
  - such a run or episode may be retried once, with the same seed, inside the same campaign (4.1);
  - **before the retry starts,** the run-operator records a ledger note (`./h note --task <task>`)
    citing the failed run ID and its cause under this section. The analysis's uniqueness key (7.1)
    reads it. A retry without a prior note is a second look, and is never used (prof-rl G1 M3);
  - both attempts stay in the ledger, and the retry's result is used;
  - the first attempt's score, where it has one, is reported next to it (7.1);
  - if it fails a second time, the episode is reported as not completed and is missing from the
    analysis, listed under 7.1, with the sensitivity analysis of S5.
- A run that finished is never rerun, and a poor score is never a reason to rerun.
- A crash in a policy's own code is not an infrastructure failure (9.4).

### 10.5 The budget stop

- If the API guard or a cap stops a campaign, the completed episodes stand.
- Hari decides whether to raise the cap. If he does, the same pre-registered episodes are completed.
  If he does not, the missing ones are reported as not run.

### 10.6 A simulator bug found after G2

- The bug gets a decision record, a board review, a fix and a new freeze, and every official run is
  redone. The old runs stay in the ledger, marked stale.
- Tuning attempts made under the faulty version are stale. Every affected arm's loop restarts with its
  full budget under the fixed version, unless a decision reviewed by prof-rl says otherwise. That
  decision is a deviation.

### 10.7 Stopping rules

| What | Stops when |
|---|---|
| Phase 2 pilot | the three reference runs, and the heuristic's attempts 0 to 5, on the dev pairs (10.1) |
| tuning loop | `N` attempts (4.2), or an early-stop condition, recorded |
| PPO training run | `E` store-days. No early stopping |
| episode | 180 days; truncated, never terminated (5.3) |
| practice | 6 episodes |
| policy-as-code | 30 iterations |
| campaign | every pre-registered run is done, or 10.5 applies |
| stretch tier | T5.3's go or no-go from dev results only; the GPU cap |
| language-model spend | the cost rule (9.6) and the budget guard |

### 10.8 Reproduction (T3.10)

- **Sample:** `max(3, ceil(n/10))` of the `n` official CPU runs.
- **Sampling seed:** the integer value of the first 16 hexadecimal digits of the ledger head hash at the
  moment `tier1-v1`'s last run is recorded. Nobody knows it before then, and anyone can check it after.
- **Selection:** `numpy.random.default_rng(seed).choice(sorted run IDs, size, replace=False)`.
- **Tolerance:**
  - every field of every episode record must match exactly;
  - if every differing value is within a relative 1e-9, and the auditor traces the difference to
    floating-point ordering (thread count, BLAS), it is reported as numerical, not as a failure;
  - any other difference fails reproduction.

### 10.9 Cutting scope if time runs short (D-0076)

If the schedule slips, scope is cut in this order and no other. Each cut is a decision. A cut made
after the freeze is also a deviation (section 12).

1. **H5 and the fine-tuning tier.** It is optional already (D-0011). The paper says "not run", with
   the decision ID.
2. **The language-model transfer set, then `pac-B`, then `llm-C`**, in 9.6's order.
3. **H3 as a confirmatory claim.** It becomes descriptive and is still reported, as a replication.
4. **Shift seeds 0 to 9 down to 0 to 4**, by 8.7's decision before the first shift run.
5. **Last, and only by a recorded deviation, whole shift families.**
   - Unit-cost books go first.
   - Elasticity and demand level are kept to the end: elasticity is the error trace replay cannot
     supply, and the reason RQ3 exists.
   - H4's `α` stays at 0.025/9 whatever is cut, and a cut family is reported as not run.

**Never cut:**

- H2;
- the tuned `heuristic` and `pto` at their full budgets;
- the oracle and the normaliser;
- any seed or world that has run, from the report.

**When a cut may be decided** (prof-stats G1 M2). A cut that removes confirmatory status, a family, a
seed set or an arm may be decided only before the first official run of the campaign it affects:

| Cut | Its campaign | Latest point |
|---|---|---|
| H5 and the tier | `sft-v1` | before its first official run (and G4 decides the tier anyway) |
| the transfer set, `pac-B`, `llm-C` | `llm-v1` or `shift-v1` | T4.3's decision (9.6), before any language-model test run |
| H3 as confirmatory | `llm-v1` | before its first official run |
| shift seeds | `shift-v1` | before its first official run (8.7) |
| a shift family | `shift-v1` | before its first official run |

After that point, whatever has run is analysed as pre-registered. Missing pairs are handled under 7.1,
and the paper reports what did not run. A decision that cuts scope states that no official run of the
affected campaign existed when it was made. The integrity-auditor checks that against the ledger.

### 10.10 Controls by task (prof-rl G1 M1)

Under D-0081, each dispatch brief quotes the controls this protocol binds to the task. Until Q-024
lets task texts carry them, this table is the duty map. Where a task's text differs, the protocol
governs. "Reviewer" means the task's named reviewers, plus those this protocol adds.

| Task (owner) | Controls this protocol binds to it | Reviewer |
|---|---|---|
| T2.2 (test-engineer) | the loader seal tests, the guard variables and scratch-run refusal (4.1, control 1); the order-invariance test of the runner, written test-first (4.7) | prof-or; prof-rl for 4.1 and 4.7 |
| T2.4 (calibration-analyst) | reads M5 sales only after the P30 record, and applies env_spec 5.3 (3.5, 10.1); reports the envelope widths, their median, 80th percentile and maximum, and price variation per SKU (8.2); source counts (13.1); env_spec 5.2's check before G2, a registered analysis run on train and dev nominal worlds with the reports it lists; and env_spec 5.3 item 6's records, the decision naming the selected specification and the run's scores, fits, suspect-day share and source counts; in the run that fits P17, the number of item-stores whose fitted dispersion `k_i` is below env_spec 5.1's floor `k_min`, counted under the selected specification, which the parameter file then carries, with their holdout score under `k_min` beside it, and a question for Hari before G2 if that is more than 5% of the item-stores fitted (D-0157, D-0163) | prof-stats |
| T2.5 (calibration-analyst) | the P30 band decision, or the "G1 default" record, before T2.4's first run that reads M5 sales (env_spec 5.2 step 0); in the parameter file, each operating parameter's `transfer_study` field quotes 13.1's range table; the search for the M5 retailer's own reported gross profit rate for fiscal years in 2011 to 2016, closed by a decision that records what was found and whether it joins 13.5's margin set, before T2.4's first run that reads M5 sales (10.1; D-0122) | prof-or |
| T2.5a (calibration-analyst) | the P42 share check (env_spec 7.1), as a registered analysis run: the share of perishable SKUs that cannot be stocked at a profit at list, in four cells, shelf life assigned by sales rate (env_spec P37, nominal) or by the same formula with `k_i` taken in SKU position order, which is independent of sales rate as env_spec 1.0's hash rule was, times perishable pack_min 4 (nominal) or 1. The 20% rule reads the nominal cell only, and the P42 value it revisits is the perishable one; the other three cells are reported (D-0115). Beside it, by shelf-life class, the median and quartiles of `case_pack` and of `case_pack / μ̄` (days of cover), and among perishables the top-half to bottom-half ratios of case pack and of shelf life, next to vandonselaar2007ordering Table 3 and broekmeulen2019quantifying Tables 1 and 2. These are reports: none changes a value (D-0114) | prof-or |
| T2.6 (sim-engineer) | the six-point split test (3.5); the spread labels (3.5); the extension-rule decision (8.2), whose level count 7.1's row-count check reads; effective shelf lives per level (8.1); before G2, the list of observation inputs (env_spec 10, by field, SKU position and bin) that env_spec's rules fix at one value on every observation of every unshifted, unvaried world (as 4.3 defines it: no shift, no variant, free regime; D-0167) for every action sequence. Each entry says whether it is fixed at the same value at every SKU position, or only within a position. For each family-direction's levels, S8 and each S9 variant, the list names which entries can take another value there. It is derived from env_spec 3, 6 (the pricing regime, P47), 10, 12 and 12.1 and confirmed against the world configurations, with no run of any arm. A fixed input that the configurations show moving on an unshifted, unvaried world is a generator bug, fixed before G2 (4.3, 8.6, 11.2; D-0159) | prof-stats; prof-rl for the list |
| T2.8 (baseline-engineer), the language-model arms' runner (T4.x, llm-engineer), T3.7 and T6.0 (integrity-auditor) | D-0103: the runners write `static_profit` only in `naive`'s official episodes and null in every other run (5.1); T2.2's test, written first, gates T2.8 and T4.x; the integrity-auditor's scan of every `episodes.jsonl` counts non-null `static_profit` outside `naive`'s official episodes, before T3.7, before G3 and at each T6.0 audit, and a non-zero count is a deviation that blocks the campaign (integrity-auditor G1 r4 M4, r5) | test-engineer; integrity-auditor |
| T2.7 (sim-engineer) | the end-of-episode summary exactly as env_spec 14.2 lists it, with the five tests listed there written first by test-engineer (9.7, D-0149) | test-engineer |
| T2.8 (baseline-engineer) | the sanity ladder on train worlds, not dev (4.2); builds `experiments/evaluate.py`, the episode runner of 4.7, which writes 5.1's `held_input_days`, `untrained_input_days`, `clip_input_days` and `clip_input_days_by_field` for `ppo` and `ppo-ref` from the evaluated checkpoint's `C`, `C_run` and normaliser (4.3, D-0159, D-0170, D-0172); the capacity check on train worlds, with D_cap (P39) revisited by decision before G2 if capacity binds on more than 5% of SKU-days (env_spec 7.1) | test-engineer |
| T2.9 (red-team) | the dev-window end-game probe, which gates every tuning loop and the pilot (4.7); the Q_max check, that Q_max never binds before capacity on train or dev worlds (env_spec 6, P07) | prof-or; prof-rl |
| T2.12 (lead) | the freezes; the six `P_LLM` worlds recorded (6) | none |
| T3.1 (baseline-engineer) | class H* of 4.10, its formulas, attempt 0's `θ` and its hash (4.2), and the no-peek test; H*'s capacity-clip rate and estimation-fallback counts, reported in the pilot (4.10, 5.1, 10.1) | prof-or |
| T3.2 (baseline-engineer) | `pto` as 4.9 defines it | prof-or |
| T3.3 (baseline-engineer) | `oracle`, `oracle-list` and `hindsight` with their arguments and brute-force checks; the exact-DP quality report (4.5); the normaliser decision (5.4) | prof-or; prof-rl |
| T3.3a (baseline-engineer) | the Phase 2 pilot, after T2.12 and T2.9, before T3.5 and T3.6, with its fixed triggers (10.1); the bite check (8.9); the store realism checks of 13.5, from the pilot's own episodes | prof-or; integrity-auditor; prof-stats |
| T3.4 (rl-engineer) | the library cross-check and its agreement rule (4.3); the held-inputs rule of 4.3 in the single-file PPO and around the library PPO, applied to the feature map's un-normalised outputs before any normaliser, with `C` computed from T2.6's list for the network's layout and feature map; the trainer's record of `C_run`, and of `C_run` up to each dev checkpoint; the structural scales of 4.3's list for inputs in `C_run` (D-0168, D-0170); one evaluator, the same at every checkpoint and wrapping both the single-file and the library PPO in the cross-check (4.3, D-0170); the runner's `held_input_days`, `untrained_input_days`, `clip_input_days` and `clip_input_days_by_field` (5.1); unit tests that a held input is held at evaluation, that a normaliser never sees it move, that a feature built from `pipeline` and an unheld field sees the unheld value while a passed-through `pipeline` is held, that a moving input in `C_run` enters at its structural scale and never counts in a clip field, that a checkpoint uses `C_run` up to that checkpoint, that no evaluation updates the normaliser's statistics in either implementation, and that the four counts are right on a constructed episode; a record of attempt 0's layout, feature map, structural scales and normaliser constants (its epsilon and clip; every attempt's normaliser that divides by an estimated spread must clip, at no more than 10 normalised units, with a test of the bound), and of whether any input that is not held carries stock on order (D-0159, D-0168, D-0170, D-0172, D-0175) | test-engineer; prof-rl |
| T3.5 (rl-engineer) | the attempt-0 hash recorded before the first run; the pilot run once, rerun only under 10.4 (4.2, 4.3); `E` from measured throughput, `σ̂²_train`, the flatness doubling (4.3). There is no seed rule: `K` = 10 is fixed | prof-stats; prof-rl |
| T3.6 (lead) | the 30-attempt loops with the keep rules of 4.2; heuristic attempts from 6; every arm's attempt 0 at its recorded hash, PPO's being T3.5's file (4.2, 4.3); arm freezes; the audits at each freeze, including the hash check (4.1, 4.2, 8.8); at PPO's freeze, a two-sided check: each frozen checkpoint's held set equals the rule's `C` for the frozen layout and feature map, and its `C_run` is recorded. It also records the frozen configuration's layout, its feature map, whether any input that is not held carries stock on order (the record 8.3, 8.6 and H4 read), its structural scales and its normaliser constants, and confirms that the frozen normaliser clips, at no more than 10 normalised units, if it divides by an estimated spread, and is not updated by any evaluation (D-0172, D-0175). A mismatch is a recorded bug fix, with the final seeds retrained before any test run and the count reported; `held_input_days` is 0 on every dev evaluation, and a non-zero day before any test run is handled the same way (4.3, D-0159) | prof-rl |
| T3.7a (stats-analyst) | the analysis code and its tests (7.7); H2's sensitivity record before T3.7 (7.8) | prof-stats |
| T3.7 (run-operator) | `tier1-v1` with S8; the uniqueness key and retry notes (7.1, 10.4); the check that the ledger shows the `analysis` freeze and every `arm:*` freeze before the first `tier1-v1` official run (7.7, 10.1) | integrity-auditor |
| T3.8 (stats-analyst) | the confirmatory analysis of 7.2 and 7.5, from the frozen code | prof-stats |
| T3.9 (red-team) | the end-game and date checks for every arm (4.7, 11.2) | prof-rl |
| T3.10 (integrity-auditor) | reproduction, its sampling seed and tolerance (10.8) | prof-stats |
| T4.3 (llm-engineer) | the cost pilot on a train world; the cut step (9.6) | integrity-auditor |
| T4.4 (llm-engineer) | prompt tuning with `c` = 0 and the fresh-dev guard (9.5); H1's sensitivity record (7.8) | prof-rl |
| T4.5 (llm-engineer) | the reflection prompt's hash recorded before the first practice episode; episode e played with playbook e - 1; practice views built with `train=False`; each reflection call's input is the summary of the episode just played and the current playbook, nothing else; no summary in any other logged call, checked in the API logs (9.7, D-0149); the frozen playbook goes to T6.0's read at its freeze (9.7, D-0156); the runner produces 9.4's eight summary counts and, before the reflection call reads the summary, tests each against its own per-day log. `price_clips` and `order_clips` are also tested to equal exactly the episode's env_spec 6 clip flags in `info`, since under D-0178 the set-down to Q_max is not a clip. `order_qmax_setdowns` is tested against the parser's per-day log of replies above Q_max (D-0177, D-0178; prof-or T2.3b r4) | prof-rl |
| T4.8 (stats-analyst) | the end-game checks on language-model episodes, including the prompt loop's kept prompts (4.7) | prof-stats |
| T6.0 (lead; the integrity-auditor files the audits) | the seal audits at each arm freeze, before T3.7, before T6.1 and before G6 (4.1, 8.8), including the `train=True` small-configuration item (4.1); at `arm:llm-A-practice`'s freeze, the frozen playbook read against 9.2's list and 4.7's window end dates, and its count of distinct SKU labels (9.7, D-0156) | integrity-auditor |
| T6.1 (run-operator) | the shift seed decision (8.7); the timing rule for cuts (10.9) | integrity-auditor |

## 11. Forking paths

### 11.1 Closed in advance

| Where we could choose after seeing results | Closed by |
|---|---|
| which worlds | all test worlds; `P_LLM` by a hash rule (6); stores and SKUs by hash rules (3.2, 3.4) |
| which seeds | fixed seed lists (6); every seed reported |
| which PPO checkpoint, which training seeds | final checkpoint of seeds 100 to 109, never the tuning seed; `K` fixed at 10 (4.3) |
| which language model is "best" | intersection-union over all of them (H1) |
| which normaliser | model-oracle, with a fallback that reads only validity checks; never changed afterwards (5.4) |
| which statistic, which test | the mean paired difference and the sign-flip test on it, with fixed Monte Carlo seeds and the sharp null stated (7.2) |
| how many comparisons, which adjustment | listed in 7.5; Bonferroni within families; the secondary count stated |
| which nominal comparison H4 uses | C2.1 only (8.4) |
| which shift level makes a result "established" | the outermost only (8.4, 8.5) |
| invalid actions, refusals, timeouts | 9.4; timeouts are never infrastructure (10.4) |
| state carried between episodes | none: a fresh arm per episode, with an order-invariance test (4.7) |
| bankrupt or early-ending episodes | none can occur: no cash floor (5.3) |
| zero or negative normalising gap | 5.4 |
| missing episodes, retries | 7.1, 10.4 |
| which shift levels, how wide | the grid and the extension rule (8.1, 8.2), sealed at G2 |
| what counts as a break-even, or as none | 8.5, and the sentences in 8.6 |
| how much budget the language models get | 9.6 |
| when tuning stops | 4.2, 10.7 |
| the title | 13.4, which follows H2 |
| reshaping the store after the pilot shows how much room a learner has | never: no pilot result may change the simulator, the band or the shift grid (10.1) |
| how the paper is framed if headroom, pricing value or calibrated elasticities are small | fixed rules that read only the dev pilot and the G2 counts (13.5) |
| what is cut if time runs short | the fixed order of 10.9 |
| when a cut is decided | only before the first official run of its campaign (10.9) |
| tuning outside the budget, before attempt 0 | no dev-world scoring before attempt 0, audited at each freeze (4.2) |
| what the practice reflection learns from | env_spec 14.2's end-of-episode summary, fixed before T2.7: book-value accounting of the arm's own episode, profit included; no reward, record, true value, demand, score or day count; only after each practice episode, never at evaluation (9.7, D-0149) |
| a retry used as a second look | the uniqueness key and the prior retry note (7.1, 10.4) |
| how a trained policy treats an input that never varied in its training, when a shift moves it | a structural held set `C`, fixed by env_spec's rules and the frozen layout, the same for every seed, held before any normaliser, by a rule in attempt 0's hashed file that no tuning attempt may change; inputs that only one run's training left constant are counted, not held; a held-input day at nominal is a bug with a fixed remedy (4.3, D-0159) |
| a weak comparator for the primary hypothesis | `pto` defined as a stochastic planner (4.9); class H* from the OR literature, its per-SKU values set by formula (4.10) |
| which assumption ranges count as tested | 13.1's table; a range no registered run varies is reported as not run (D-0113) |
| how simulated margins and spoilage are judged against US data, and what follows | 13.5's quantities, comparison sets, bounds and sentences, fixed before T2.4 reads any M5 sales; they change no value (D-0117, D-0118) |

### 11.2 Rival explanations of a headline result

| A result could come from | The check |
|---|---|
| a simulator exploit | T2.9 and T3.9 red-team audits; the implausible-score stop (4.2); `NS_h` above 1 is a bug |
| baselines tuned less than the learner | equal attempts and equal store-day budgets (4.2, 4.3); every tuning trace reported; prof-or reviews the heuristics |
| test information leaking | L1 to L4 and the split test (3.5); the seals; no-peek tests; 10.1 and 10.2 |
| learning a test world across its own test episodes | a fresh arm per episode, and the order-invariance test (4.7) |
| home advantage from training in this simulator | stated, not answered (see below); the transfer study |
| a loose or unsuitable normaliser | `NS_h`, per-world normalisation and raw profit (S5) |
| lucky training seeds | the per-seed values `T_k` and the training-procedure rule (7.2); a learning curve per seed |
| handicaps on the language models | the parity rules (9.2 to 9.4); designer knowledge (4.8); fallback counts; the practice and policy-as-code arms; the budget table (4.8) |
| an undertrained PPO, if PPO loses | the flatness rule and the doubling of `E` (4.3); curves for every seed |
| a price path no store would run | the price-plausibility label (5.5); the constrained-regime rerun (S8) |
| elasticity exaggerated beyond the data, for SKUs clipped at the band's inelastic edge (env_spec 5.2), which favours arms that price most actively | the elasticity-down levels of the transfer study; every confirmatory comparison split three ways by elasticity source, `data`, `weak` and edge (S10) |
| an end-game keyed to dates | the end-game rule and both T3.9 date checks (4.7); the T2.9 probe on dev windows (4.7) |
| a tuning or development run touching shift worlds | the loader refusal, the freeze, and the ledger audit (4.1) |
| a trained policy meeting inputs that the design fixes in training: the lead-time levels (`pipeline`), S8 (`pricing_regime`), S9's store terms (prof-rl G1 r5, r6) | the policies hold such inputs at their fixed values (4.3), so their response is what training taught them about the inputs they read, not an artefact of initialisation or normalisation; "unshifted, unvaried" excludes S8's constrained regime, whose held-input days are reported with S8 and never beside C2.1 (4.3, D-0167); the two-sided freeze check against T2.6's list (10.10); 8.6's fixed sentence beside each affected result; `ppo-ref`'s transfer gap at the outermost level (8.8) |
| a trained policy meeting an input that its own training happened never to move, or moved only rarely, such as stock aged longer than its policy ever kept, at nominal or at a shift level (prof-stats, prof-or G1 r6, r7; prof-rl G1 r8) | an input that never moved is not held: it enters at a structural scale, never through epsilon or the clip (D-0168), and is counted as `untrained_input_days`; a rarely-moved input is neither rescaled nor counted as untrained, and clipping, under a clip of at most 10, is counted as `clip_input_days` and per field as input-days: an upper bound on how often such an input was clipped, silent on moves inside the clip (D-0170, D-0172, D-0175); both are reported pooled and for training seeds 100 to 109, for S7's dev runs, `tier1-v1` (C2.1's episodes, evaluation seeds 0 to 9), each shift level, S8 and S9, read descriptively against the frozen arm's share on S7's dev pairs (D-0174) and with fixed sentences beside C2.1 when non-zero; the untrained share is stated to bound frequency, not effect, and single inputs, not combinations (5.1, 4.3, D-0159) |
| a lead-time decline that the training design builds in, since H* counts stock on order by formula and the trained policies never saw any (prof-rl G1 r5) | stated before data, in H4 and 8.6, and kept confirmatory with that lean (D-0153); `ppo-ref` at +6 (8.8) |

**What "held out" means.** The test worlds differ from the train worlds in three things only:

- the store (its own demand level, trend and calendar effects);
- the 180-day window;
- the store-level parameter draw.

Everything else is shared:

- the same 50 items, at fixed positions whose identity every arm knows (env_spec D-0047);
- the same chain-wide elasticity estimates, fitted on train stores (L2);
- the same nominal operating parameters;
- the same demand-model family and simulator.

A trained policy may carry item-level knowledge from train stores to test stores, as a chain's central
team would. Every H1 and H2 sentence is scoped this way (section 1). The transfer study is the only
part of the design that moves the simulator itself.

**The date also identifies test worlds** (prof-rl r2). Since the calendar date, and with it the year,
is observable (D-0053), an arm can tell that a test window lies later than every train and dev date.
env_spec 11, item 7 ("nothing in them is marked as such") therefore holds only for explicit markers,
not for what the date implies.

- Using the date as a demand feature (season, events, trend) is allowed, as env_spec intends.
- Using it as a marker of the split, so that behaviour changes because a date lies beyond the train
  and dev data, is not, for any arm or designer.
- T3.9 compares each arm's behaviour across years at the same calendar dates. A difference that the
  demand features do not explain is reported as a finding.

T2.6 reports whether each item's book tuple (department, list price, unit cost, case pack, lead time,
shelf life) is unique across the 50 items, so the paper can say how identifiable items are without
their positions.

## 12. Deviations and amendments

- **A deviation** is any difference between this frozen document and what is done or reported. That
  covers counts, worlds, seeds, budgets, arms, metrics, analyses, fallbacks, the order of work and the
  wording rules. It includes not doing something this document requires.
- **Each deviation needs:**
  - **A decision record.** It names the section, the original plan, the change, the reason and who
    decided. It says whether any test or shift result was known at the time, and the expected effect
    on each hypothesis.
  - **A review by prof-stats,** joined by prof-rl for arms, budgets and seeds, and by prof-or for the
    environment, worlds and shifts.
  - **Hari's approval** if it touches a confirmatory hypothesis, the primary metric, the normaliser,
    the test or shift worlds, or the frozen analysis code.
  - **A line in the paper's deviations table,** with the decision ID.
- Where the pre-registered version can still be computed, it is reported next to the deviated one.
- **An amendment** is a change to the frozen text. It needs all of the above. The lead then lifts the
  freeze for that change only. The rule in CLAUDE.md for frozen files applies: official runs affected
  by the change are rerun, and claims made under the old version go stale (check C7).
- **What is not a deviation:** a value that this document tells a later task to fix by a rule, fixed
  by that rule and recorded as a decision before the affected official runs. These values are `E`,
  `σ̂²_train` (and any `σ̂²_fit`), the normaliser, the cost step, H1's minimum detectable difference,
  H2's minimum detectable difference and equivalence power (7.8), any widening of the shift grid, the
  shift seed count, `P_LLM`, and the stretch tier's memo values.
  The paper still lists each of them in its design table.
- **The margin band P30 is not on that list.** Once it is recorded before T2.4's first run that reads
  M5 sales (env_spec 5.2 step 0), any change to it is a deviation. The source counts and the 50%
  result at the pre-registered band are then reported next to the new ones (3.5).

## 13. What is reported regardless of outcome

### 13.1 Always reported

- all arms, all seeds and all worlds;
- the tuning budgets table: attempts, store-days, tokens and cost, with pre-attempt development runs
  by kind (4.2);
- the matched-and-unmatched table of 4.8;
- the elasticity sources (env_spec 5.2, D-0093):
  - the count of SKUs from each source (`data`, `weak`, `edge_inelastic`, `edge_elastic`,
    `wrong_sign`) by shelf-life class, at the margin band recorded before T2.4's first run that reads
    M5 sales (env_spec 5.2 step 0; 3.5), and under every specification T2.4 fitted;
  - the precision limit `s_max` that separates `data` from `weak`, as the parameter file records it;
  - env_spec 5.2's three fixed sentences: the first or the second, as the 50% threshold decides, and
    the third, which goes beside the truncated-mass figure (3.5);
  - the S10 three-way split, beside every claim about pricing (7.5);
  - S13's static-price gain that class H* forgoes, beside C2.1, with its fixed sentence (7.5);
  - the number of item-stores whose fitted dispersion was below env_spec 5.1's floor and was set to
    it, with the direction of that bias: less dispersed demand, so a slightly easier store for every
    arm (D-0157);
- the counts of the seal audits (4.1, 8.8) and of the pre-attempt-0 audit (4.2), each expected to be
  zero;
- the Phase 2 pilot's two numbers, `PS_dev` and `NS_dev(heuristic)`, with their run IDs (10.1), and
  the pricing share on `P_test` (5.6, S11);
- the store realism checks of 13.5: `RGM` and each `WR_c`, each with its descriptive bootstrap
  interval (7.3), their run IDs and the sentence each selected by its point estimate;
- which framing rules of 13.5 applied, and why;
- dev and test scores side by side;
- failed and retried runs, first-attempt scores, and fallback counts;
- the deviations table;
- cost and compute;
- the limitations:
  - every result is in simulation;
  - price sensitivity is weakly identified in the calibration data;
  - all stores come from one retailer, and only three are in the test set, so nothing is claimed
    about other stores (7.2);
  - "held out" means held-out stores and windows of the same assortment (11.2);
  - every book lead time is one day, and no world has books that show a longer one, so nothing is
    claimed about stores whose books show multi-day lead times (section 1; env_spec L20; D-0154);
  - the trained policies hold the inputs that the design fixes at their fixed values (4.3), so in
    the lead-time family, S8 and S9 they meet the shift only through its consequences (8.6). Their
    untrained-input share is reported at nominal and at every shift level (4.3, D-0159). It counts
    how often an untrained input moved, not how much the action changed, and new values of single
    inputs, not new combinations of inputs that each varied (D-0168). Inputs that varied only
    rarely in training are neither rescaled nor counted as untrained. The clip-input share is
    reported beside it per field, with the frozen arm's dev share as a descriptive reference and the
    clip (at most 10) printed. It counts clipping, so it gives an upper bound on how often such an
    input was clipped. A move that stays inside the clip is not counted, and the share does not
    measure the artefact (D-0170, D-0172, D-0174, D-0175);
  - the language-model arms have few episodes, and a smaller tuning budget than PPO (4.8);
  - the store has no cash constraint (env_spec section 17, item L18), so the paper reports stock value
    instead;
  - every other modelling shortcut listed in env_spec section 17;
  - every assumption range that the table below marks "not run";
  - which arms were frozen after other test results existed.

**Where each assumption range is used** (prof-or T2.5 r1 B1; D-0113). An ASSUMPTION's range bounds
what a sensitivity may vary (env_spec 0). This table is the one list of which ranges a registered run
varies. "Not run" means no run varies it, and the paper says so. The parameter file's
`transfer_study` field quotes this table (10.10).

| env_spec parameter | Its range is used by |
|---|---|
| P01 to P08, P21, P25 (design values, 15.2) | not run: they shape the problem rather than describe the store |
| P30, margin band | the unit-cost family's envelope (8.2), for the cost half only: moving a band edge also moves the edge SKUs' elasticity (env_spec 5.2, M-L1 iii), which no run does. The band itself is never varied (3.5, 12) |
| P27, elasticity at the band edge | follows P30; the elasticity family (8.1) moves every SKU's elasticity |
| P31, holding rate | S9 at 0.40. Lower end not run |
| P32, order fee | S9 at 1.00. Lower end not run |
| P33, case-pack grid | not run: its top caps only the fastest movers' packs |
| P34, `kappa_pack` | not run: it moves a pack only above its class's floor (P42) |
| P35, P36, shelf-life classes | the shelf-life family's envelope (8.2) |
| P37, class shares | not run: a share changes which SKUs are perishable, and with it each SKU's margin band and elasticity source, which are fixed before T2.4 reads M5 sales (env_spec 5.2 step 0). A variant would not be the same calibrated store |
| P38, lead time (CITED since D-0124, its range kept) | the lead-time family's envelope (8.2). It has no lower end (8.1) |
| P39, `D_cap` | not run. T2.8's capacity rule may revise the default before G2 (env_spec 7.1); that is a check on the default, not a sensitivity |
| P40, `n_min` | not run: it sets capacity only where `n_min` cases exceed `D_cap` days of sales |
| P41, `J_init` | not run: it matters only in the first days (env_spec L11) |
| P42, smallest case | the perishable value: S9 at 12; T2.5a's 20% rule may revise it before G2 (10.10). The non-perishable value and both lower ends: not run |
| P43, newest-first share | not run: it is not in the observation, so a variant would hide a change from the arms, which env_spec 12.1 does not allow. FIFO probably understates spoilage and the value of markdowns, and it is the picking rule under which H*'s outdating formula (4.10) is exact, so it probably favours H* over the trained policy, against H2 (env_spec L7; D-0118) |
| P44, lost-sale penalty | S12 re-scoring at 0.5 |
| P45, disposal cost | S9 at 0.10. Lower end not run |
| P46, leftover stock value | S12 re-scoring at 0.5 |
| P47, pricing regime | S8 |
| P50 to P54, shift factors | the transfer grid (8.1, 8.2) |

The lower ends of the cost ranges are not run because they make the store easier for every arm
(D-0060).

### 13.2 The abstract's first sentence, fixed now for each of H2's outcomes

These sentences are written before any result exists (T1.7 memo, section D), so that none is chosen
after seeing the outcome.

- The angle-bracketed fields are filled from claims.
- Each arm's outcome is the classification of 7.6: ahead, behind, or not distinguished.
- **The intervals in these sentences are 7.2's at H2's `α`** of 0.0125 per side: two-sided 97.5%
  intervals, and the sentences say "97.5% interval" (prof-stats G1 m4).
- "A tuned base-stock heuristic with expiry-triggered markdowns" is class H* (4.10), and
  "planner" for 4.9's stochastic predict-then-optimise planner.

The outcomes:

- **H2 holds** (ahead of both classical arms): "Under equal, logged tuning budgets, these trained
  policies closed more of the naive-to-oracle gap than both a tuned base-stock heuristic with
  expiry-triggered markdowns and a stochastic predict-then-optimise planner, on held-out
  store-windows of a simulated grocery store (`<Δ̄_heur>`, 97.5% interval `<lo>` to `<hi>`;
  `<Δ̄_pto>`, 97.5% interval `<lo>` to `<hi>`)."
- **H2 fails: a classical arm is ahead** (either "classical arm ahead" test rejects at 0.0125). The
  abstract leads with it: "Under equal, logged tuning budgets, the tuned `<arm>` closed more of the
  naive-to-oracle gap than these trained policies, on held-out store-windows of a simulated grocery
  store (`<Δ̄>`, 97.5% interval `<lo>` to `<hi>`)."
  - If both classical arms are ahead, both are named, the larger difference first.
  - **The split outcome:** one classical arm is ahead of the policies, while the policies are ahead
    of the other. The same sentence then adds "while these policies closed more of the gap than the
    `<other arm>` (`<Δ̄>`, 97.5% interval)". A split result is reported as split, never as a win or a
    loss alone.
  - **RQ3 is then reported through H4a's confirmatory slope sentences** (8.6), which do not need a
    nominal advantage. The categories R and U describe the curves, and the transfer study is
    described as a robustness comparison of the arms.
- **H2 is not distinguished** (no classical arm ahead, and these policies not ahead of both): "Under
  equal, logged tuning budgets, these trained policies were not distinguished from `<the tuned
  heuristic | the planner | either tuned classical arm>`, on held-out store-windows of a simulated
  grocery store (`<Δ̄>`, 97.5% interval `<lo>` to `<hi>`)."
  - Where the policies are ahead of one classical arm, the sentence adds "and were ahead of `<arm>`
    (`<Δ̄>`, 97.5% interval)".
  - **The second sentence gives the equivalence result and the design's sensitivity** (7.8): either
    "the difference was established to lie within `<δ>`", or "the design could not establish whether
    the difference lies within `<δ>`; it could detect differences of about `<MDE_H2>`, and its
    equivalence test at `<δ>` had power of about `<power>`". The paper says plainly what was not
    shown.
- **The second sentence, for H1**, follows whichever of these applies:
  - H1 supported: "These policies also closed more of the gap than each prompted language model
    tested (`<models and dates>`)."
  - a model ahead: "`<model>` (`<date>`) closed more of the gap than these policies (`<Δ̄>`,
    interval)."
  - otherwise: "Against `<model>`, the difference was not distinguished; the design could detect
    differences of about `<MDE>` (7.8)."
- **If a framing rule of 13.5 applies,** its sentence comes before the outcome sentences above.

### 13.3 If H1 fails against a model

The paper states it, with the model ID and the date. A "not supported" with a large minimum
detectable difference is reported as "not distinguished", never as "equal" (7.8).

### 13.4 The title rule

- **The scope the title rests on: these trained policies** (D-0062, as carried by D-0077). Every confirmatory claim is about
  the ten frozen PPO policies, so the title can rest on nothing broader.
- **The rule follows H2, the primary hypothesis** (D-0071). A directional title, one that says the
  trained policies beat tuning or prompting, is kept only if both hold:
  - H2 is supported: these trained policies are ahead of both tuned classical arms (C2.1 and C2.2,
    at `α` = 0.0125);
  - no prompted model is established ahead of these trained policies under H1.

  Otherwise a directional title changes, and Hari chooses the new one.
- **An outcome-neutral title**, chosen by Hari under Q-021 before any result exists, claims no outcome,
  so no outcome can trigger a change to it. The T1.7 memo (E3) recommends such a title: one that says
  "simulated" or "simulation" and claims no more than these trained policies support. The choice of
  words is Hari's.
- **Whatever the title,** the paper's first results paragraph states the scope it rests on, in the
  words of 7.6: these trained policies, on held-out store-windows of the same assortment, in the
  simulator they were trained in. The title is never read as a claim about reinforcement learning in
  general.
- This document fixes the trigger and the scope, not the words.

### 13.5 Framing rules, fixed now

Each rule reads only quantities fixed before any test result: the dev pilot of 10.1 (the store
realism rule included), and the source counts recorded at G2. None of them changes the design, the
arms, the tests or the simulator. They change only what the paper says first, or, for the store
realism rule, what it says about the store.

- **Little headroom** (D-0073; prof-or G1 M3, prof-stats G1 m1). If the pilot's
  `NS_dev(heuristic) >= 0.9`, the abstract's first sentence is preceded by: "On development worlds, a
  lightly tuned heuristic already closed most of the gap between the naive rule and the reference
  planner (`<NS_dev>`, interval `<lo>` to `<hi>`, the best of six versions on the pairs it was chosen
  on), so little headroom was
  left for learning relative to that planner."
  - The sentence never says "the optimum": the reference planner is not shown to be optimal on
    full-size worlds (4.5).
  - The paper prints beside it the heuristic's and the oracle's `NS_h`, and T3.3's exact-DP gap.
  - The trigger reads a point estimate, and the paper says so.
- **Little pricing value** (D-0073, D-0074). If the pilot's `PS_dev <= 0.1`, the paper calls itself
  an ordering study with markdowns. The abstract says: "In this store, pricing accounted for
  `<PS_dev>` of the naive-to-oracle gap that the reference planner realised on development worlds,
  so the study is in effect one of ordering with markdowns." Beside it the paper prints the oracle's
  `NS_h` and T3.3's exact pricing share on solvable instances (5.6).
- **Most elasticities assumed** (D-0074). If more than 50% of the SKUs, overall or within either
  shelf-life class, are not `data` at the pre-registered band (env_spec 5.2):
  - the paper uses env_spec 5.2's second fixed sentence in the body, not in a footnote;
  - S10's three-way split goes beside every pricing claim (7.5);
  - the paper never calls the simulator calibrated for price response;
  - RQ3's elasticity family is presented as the measurement of what a wrong elasticity costs each
    arm, by elasticity source. Edge SKUs have `r = 1` in every world, so the trained policies never
    saw elasticity variation for them in training. The paper reports the elasticity shift for them
    separately;
  - if the little-pricing-value rule also applies, the paper says it is in effect an ordering study
    with markdowns, as above.
- **Store realism: margin and spoilage** (prof-or T2.5 r1 M4, M5; D-0117, D-0118). Fixed before
  T2.4 reads any M5 sales.
  - **What it reads.** `heuristic` at attempt 0, on the pilot's 30 dev pairs (10.1): an untuned
    base-stock rule with expiry-triggered markdowns, fixed by hash before any scoring (4.2). Sums run
    over its 30 episodes, from the fields of 5.1. `naive`'s and `oracle`'s values on the same pairs are
    printed beside it and select nothing.
  - **Its interval, and what selects the sentence** (prof-stats G1 r5 M3). `RGM` and each `WR_c` are
    ratios of sums over 30 dev pairs. Each is printed with 7.3's descriptive stratified bootstrap
    interval: seeds resampled within each of the 6 dev worlds, and the ratio of sums recomputed in
    each resample. The sentence is chosen by the point estimate, and the paper says so beside it,
    with the interval. The little-headroom trigger is treated the same way (10.1).
  - **What follows: a sentence, and nothing else.** No parameter changes for this reason. The pilot
    runs on the frozen simulator (10.1), and P30 may not move on price-response output (env_spec 5.2
    step 0). A proposal to change any value because of either check is a deviation (12), and its
    decision states that the check's result was known.
  - **Margin.** `RGM = Σ(revenue − cogs − spoilage_cost) / Σ revenue`: the realised gross margin,
    after markdowns and write-offs.
    - **The comparison set** is the store-wide gross margin, 2011 to 2016, of US grocery stores (NAICS
      4451) and of warehouse clubs and supercenters (NAICS 452311), from Census ARTS
      (`census2026artsgmper`, rows 16 and 34). Its lowest and highest values are 0.214 and 0.277.
    - **Why both rows.** The store sells Foods only. The supercenter row covers whole stores, general
      merchandise included, and the grocery row covers food stores. Neither matches, so the pair
      brackets the store.
    - **One addition was allowed, only before T2.4's first run that reads M5 sales, and was made.** If
      calibration-analyst recorded a verified ref giving the M5 retailer's own reported gross profit
      rate for fiscal years in 2011 to 2016, a decision made before that run added those values to the
      set, and the bounds became the set's lowest and highest values. Nothing is added later. The
      search and its closing decision were T2.5's (10.10; D-0122). D-0123 added the retailer's
      consolidated rate for fiscal years ended January 2012 to January 2017. That rate covers
      Walmart U.S., International and Sam's Club, all departments. Every value lies between the Census
      bounds, which stay 0.214 and 0.277.
    - **What the retailer's rate is.** It is consolidated and store-wide, and its cost-of-sales scope
      (the annual report's Note 1) was not read (D-0123). The paper says so beside the margin sentence
      (prof-stats G1 r5 m4).
    - **What sets `RGM`** (prof-advisor G1 r5 m2). Each SKU's margin at list is set inside the assumed
      band P30 (env_spec 5.2), so the band largely sets `RGM`. The sentence says so, so that it is
      never read as evidence that the store is realistic.
    - **Inside the bounds:** "Under an untuned base-stock rule with expiry-triggered markdowns, the
      simulated store's realised gross margin on development worlds, which the assumed margin band
      largely sets, was `<RGM>` (interval `<RGM_lo>` to `<RGM_hi>`), within the `<lo>` to `<hi>` range
      of store-wide gross margins reported for US grocery stores and supercenters, and for the M5
      retailer as a whole, in 2011 to 2016."
    - **Above:** the same opening, then "above the `<lo>` to `<hi>` range of store-wide gross margins
      reported for US grocery stores and supercenters, and for the M5 retailer as a whole, in 2011 to
      2016. In this simulator each SKU's margin and its book price response are tied (its book
      elasticity is the inverse of its margin), so the store's book price responses also differ from
      those the tie would give at a US grocer's margins. In which direction that moves the pricing
      results is not known."
    - **Below:** the same opening, then "below the `<lo>` to `<hi>` range of store-wide gross margins
      reported for US grocery stores and supercenters, and for the M5 retailer as a whole, in 2011 to
      2016. In this simulator each SKU's margin and its book price response are tied (its book
      elasticity is the inverse of its margin), so the store's book price responses also differ from
      those the tie would give at a US grocer's margins. In which direction that moves the pricing
      results is not known."
    - **Why no direction** (D-0160, which supersedes D-0158; prof-advisor G1 r6 B1, prof-or G1 r6
      B2). Under env_spec 5.2's tie, a higher-margin SKU has a less elastic book price response, and
      a drawn SKU's world elasticity is drawn around it (env_spec 5.2, step 4). A markdown then moves
      fewer units, and a move off list costs less. So clearance is worth less at a higher margin, and
      rationing a short day by price is worth more. No argument signs the net, and only runs could.
      v1.6.0's sentences, and D-0158's reason, gave opposite signs.
    - **The bounds are inclusive,** and `RGM` is compared at full precision, by its point estimate.
  - **Spoilage**, for each perishable class `c` (short, medium):
    `WR_c = Σ spoiled_units_by_class[c] / Σ received_units_by_class[c]`, the share of the units
    received that expired.
    - **The comparison set** is the 2010 retail-level loss of the US fresh food groups in EIB-121,
      Table 1 (`buzby2014eib121`): fresh fruit 12, fresh vegetables 10, fluid milk 12, other dairy 10,
      meat 4, poultry 4, fish and seafood 8 and eggs 7 percent. Its lowest and highest values are 0.04
      and 0.12.
    - **Why these bounds.** The source's loss covers all causes, and its authors note that some users
      think the retail estimates high, so 0.12 is an upper reference for expiry alone. 0.04 is a floor
      by argument: expiry is only part of all-cause loss, so a rate below every fresh group's is
      flagged as possibly understated, not called wrong. The simulator has no shrink but expiry
      (env_spec L15), and shelf-stable losses have no counterpart in it.
    - **Inside the bounds:** "Under an untuned base-stock rule with expiry-triggered markdowns, the
      simulated store wrote off `<WR_c>` (interval `<WR_lo>` to `<WR_hi>`) of the units it received in
      the `<c>` shelf-life class on development worlds, within the 4 to 12 percent all-cause retail
      loss of US fresh food groups in 2010."
    - **Above 0.12:** the same opening, then "above the all-cause retail loss of every US fresh food
      group in 2010 (4 to 12 percent), so the simulated store's `<c>` items spoil more than US retail
      data suggest."
    - **Below 0.04:** the same opening, then "below the all-cause retail loss of every US fresh food
      group in 2010 (4 to 12 percent). Expiry is only part of that loss, but the simulator's picking
      rule, oldest first, and its single daily price both understate spoilage (env_spec L7), so
      spoilage, and with it the value of markdowns, may be understated here."
    - **The bounds are inclusive,** and each `WR_c` is compared at full precision, by its point
      estimate.
  - **Where the sentences go:** in the section that describes the simulated store, and the margin
    sentence again beside the pricing share (5.6, S11).

## 14. What depends on the calibration data source

Whether M5 can be used is open under Q-020 (D-0026). **Hari should answer Q-020 parts (1) and (3)
before the freeze** (prof-advisor G1 M3). Every fallback below is a misfit for 180-day windows, so
"no M5" means T2.1 is blocked or the study is redesigned. A pre-registration frozen before that answer
could be void within days.

| Part | Depends on the data source? |
|---|---|
| Hypotheses, arms, budgets, seeds, metrics, analysis, transfer grid and categories, LLM rules, stopping, deviations (sections 1, 4 to 13) | No |
| Store split (3.2) | The rule is general: one test store per state or region, one reserve, the rest train and dev. With another store structure it is applied as written if the data have at least two regions with two or more stores each |
| Windows (3.3) | The rule needs `T >= 958` days: two test windows, two gaps, the dev window and one train window, plus the `7 R_ref` days of prices before that window. Each train window lost reduces the train world count |
| SKU selection (3.4) | "Foods", the weekly price records and the 10% threshold are M5's terms. A fallback uses its own perishable grocery category and its own price records |
| Extension of the shift grid (8.2) | It reads the calibration's stated intervals, whatever the data. If a fallback cannot calibrate elasticity, that parameter does not quietly become an assumption: Hari decides, by a superseding decision (env_spec D-0036). The grid is unchanged either way |

The fallbacks named in the data licence memo are known misfits:

- FreshRetailNet-50K has 90-day series, shorter than one 180-day window.
- Dominick's is weekly.
- Favorita has no price field.

If Hari chooses a fallback before the freeze, sections 3 and 14 are edited before the freeze. If he
chooses one after it, the change is an amendment (section 12) made before any world is generated, so
no result exists yet. Never a generated stand-in for real data: if no source fits, T2.1 is blocked.


## 15. Register of choices

Every value draft v0 marked as a default or as open, every other unfinished point in v0, and every
round-1, round-2 and reconciliation change. The decision column gives the decision in force;
superseded ones are in the ledger.

**Decisions that need Hari's signed acceptance before the freeze** (integrity-auditor G1 M2). D-0071
and D-0079 (H2 primary) and D-0072 (RQ2 a replication) were made after T1.5's reviewers passed v1.2,
and are flagged "needs Hari". No data or official run exists, so the change is legitimate before any
data. But this protocol assumes them, so Hari's acceptance, under the signature T0.8 provides, is a
condition of the freeze. If he overrules either, sections 1, 7.5 and 13 change before the freeze.

| Item | v0 | Now | Status | Why | Decision |
|---|---|---|---|---|---|
| Primary hypothesis | H1, PPO against "the best prompted model" | H2, PPO against each tuned classical arm; H1 a confirmatory secondary family, against each prompted model | changed at T1.7 | the T1.7 memo (seq 410): H1's support is the expected result; H2 has 120 pairs and matched budgets | D-0071, D-0090 |
| H3's standing | confirmatory | reported as a replication of arXiv 2612.10154; S2 secondary | changed at T1.7 | the T1.7 memo, E2 | D-0072, D-0090 |
| List-price oracle and pricing share | none | `oracle-list`; PS = 1 - NS(oracle-list), secondary (5.6) | new at T1.7 | the T1.7 memo, B | D-0073, D-0090 |
| Phase 2 pilot | none | before any tuning, with triggers that change only the framing (10.1) | new at T1.7 | the T1.7 memo, B | D-0073, D-0090 |
| Framing rules | none | 13.5 | new at T1.7 | the T1.7 memo, E5 | D-0074, D-0090 |
| Abstract sentences per outcome | none | 13.2 | new at T1.7 | the T1.7 memo, D | D-0090 |
| Scope-cut order | none | 10.9 | new at T1.7 | the T1.7 memo, C | D-0076, D-0090 |
| H2's prior | gym-invmgmt read as tuned OR beating learners | corrected: blind planners trail, the informed one is the oracle's analogue (1) | corrected at G1 | prof-advisor G1 B2 | D-0079, D-0090 |
| `pto` | certainty-equivalent rolling plan | stochastic rolling-horizon planner, censoring-aware, joint pricing (4.9) | replaced at G1 | prof-or G1 B1 | D-0086 |
| Heuristic class | base-stock or (s,S) plus a price rule | class H*: base-stock or (s,S) with expiry-triggered markdowns; a shelf-life-aware critical ratio with an additive safety offset on the reorder point, `S = s + q`, the reorder-gap cap on perishables only, outdating-adjusted ordering, orders capped at `Q_max`, sold-out days never demand observations; formulas per SKU, at most 15 shared parameters tuned (4.10) | replaced at G1; formulas fixed at G1 r2 and r3 | prof-advisor G1 B1; prof-or G1 r2 B2, B3, M5, r3 B4 | D-0102 |
| Attempt 0 fixed by hash | not stated | every arm's attempt-0 file hashed before its first scored dev run; PPO's T3.5 pilot run once on that file (4.2, 4.3) | new at G1 r2 | prof-rl G1 r2 B3 | D-0095 |
| Static-price gain H* forgoes | not stated | S13: per test pair in NS units, from the true parameters, printed beside C2.1 with a fixed sentence (7.5) | new at G1 r3 | prof-or G1 r3 M7 | D-0098, D-0102, D-0100 |
| H*'s capacity-clip rate | not stated | share of SKU-days whose order the capacity clip reduced, by shelf-life class, reported in the pilot (4.10, 10.1) | new at G1 r3 | sim-engineer's v1.5.2 cross-check | D-0101, D-0102 |
| Pre-attempt-0 dev scoring | allowed, reported | none; audited at each freeze (4.2) | replaced at G1 | prof-rl G1 B2 | D-0095 |
| naive's replenishment | sales only | sales plus write-offs (4.5) | replaced at G1 | prof-or G1 M1 | D-0085 |
| Oracle quality | brute force on tiny instances | plus exact DP on full-length single-SKU instances in both price modes (4.5) | extended at G1 | prof-or G1 M3 | D-0085 |
| Pilot timing | before or after G2 | after T2.12 and T2.9 (10.1) | fixed at G1 | prof-or G1 M2, prof-rl G1 M2, integrity-auditor G1 M1 | D-0081, D-0095 |
| H4a | none | direction-free slope test (1, 8.6) | new at G1 | prof-advisor G1 M1 | D-0084, D-0091 |
| Bite check on dev | after the campaign only | also in the pilot on dev worlds, oracle only, report only (8.9) | new at G1 | prof-advisor G1 M4 | D-0091 |
| H2's sensitivity | none | minimum detectable difference and equivalence power from dev pairs (7.8) | new at G1 | prof-stats G1 M1 | D-0090 |
| Cut timing | none | only before the campaign's first official run (10.9) | new at G1 | prof-stats G1 M2 | D-0090 |
| Uniqueness key and retries | campaign count | one completed episode per key; retries noted first (7.1, 10.4) | new at G1 | prof-rl G1 M3 | D-0090 |
| T3.4 cross-check | agreement "within noise" | Welch equivalence at 0.05 against SB3 PPO (4.3) | fixed at G1 | prof-rl G1 M4 | D-0095 |
| P44 and P46 | declined | exact re-scoring (S12) | registered at G1 | prof-or G1 M4 | D-0087 |
| Seal audits | shift worlds, non-official runs | declared against loaded family for every run; shifted train and dev worlds (4.1, 8.8) | extended at G1 | prof-rl G1 B1 | D-0082, D-0089 |
| Calibration rules | by decision at T2.4 | env_spec 5.3, fixed before data (3.5, 8.2) | cited at G1 | prof-stats G1 M3 | D-0093, D-0099, D-0089 |
| "Long-horizon" | in the working title | not claimed (7.6) | dropped at G1 | prof-advisor G1 M2 | D-0090 |
| Duty map | none | 10.10 | new at G1 | prof-rl G1 M1 | D-0095 |
| Confirmatory statistic and test | difference of IQMs, stratified bootstrap | mean paired difference over per-pair seed means; sign-flip test on the raw mean | replaced in round 1 | exact error rate at 1-2 seeds per world (prof-stats B1, M4) | D-0090 |
| Generalisation beyond the test stores | two-level bootstrap | none claimed; per-store table | replaced in round 1 | three clustered stores support no such interval (prof-stats M2) | D-0090 |
| Training-procedure wording | not stated | none: every claim is about these trained policies; seed values shown, not tested | changed in round 2 | v1.1's two-test rule had a size of about 0.055 (prof-stats N-B1) | D-0090 |
| The test's statistic and null | studentised mean, "exact" | raw mean; the sharp null stated; skew direction stated | corrected in round 2 | prof-stats N-M1 | D-0090 |
| Title rule's scope | not stated | these trained policies (13.4) | fixed in round 2 | prof-stats N-B1 | D-0090 |
| H4's practical-size condition | none | C2.1's estimate at least `δ`; support means "fell below `δ`" | new in round 2 | prof-stats N-M3 | D-0084 |
| Envelope over SKUs; extension | maximum; replace levels | median over drawn SKUs; keep levels and add beyond | changed in round 2 | prof-stats N-M4 | D-0084 |
| Prompt guard | none | the fresh-dev guard against attempt 0; bias toward H1 stated | new in round 2 | prof-stats N-M2 | D-0064 |
| End-game across windows | train-window ends | every published window end, every arm; the T2.9 probe gates tuning | extended in round 2 | prof-rl r2 | D-0095 |
| Seal on shift and variant worlds | assumed | loader, freeze and ledger audit; harness change asked of Hari | new in round 2 | prof-rl r2 | D-0089 |
| Margin band before T2.4 reads M5 sales | not stated | P30 recorded before T2.4 reads any M5 sales; a later change is a deviation; checked at G2 | new in round 2; trigger moved at G1 | env_spec 5.2 step 0, T1.6 r3 R2 | D-0089, D-0093 |
| Elasticity source split | none | three ways (data, weak, edge), beside every pricing claim | new in round 2 | env_spec T1.6 r3 R3 | D-0089 |
| H2's falsifier | "not applicable" | defined, both directions reported | replaced | every hypothesis needs a result that counts against it | D-0090 |
| Smallest difference of interest | none | `δ` = 0.05 NS | new | equivalence wording, H4's condition 3, flatness | D-0090 |
| Multiplicity | no correction | Bonferroni within families, none across; secondary count stated, no "ahead" for secondary results | replaced | each family answers one question (prof-stats M6) | D-0090 |
| Bootstrap | 10,000 resamples | 20,000, seed 20261223, descriptive only | replaced | | D-0090 |
| Monte Carlo error | not stated | second seed 20261224; unstable results flagged | new in round 1 | prof-stats m3 | D-0090 |
| H1's detectable difference | not stated | recorded at T4.4's end (7.8) | new in round 1 | prof-stats M7 | D-0090 |
| Missing episodes | complete-case | complete-case plus two imputations (S5) | extended in round 1 | prof-stats M5 | D-0090 |
| Number of comparisons | "stated in the paper" | 7.5 | closed | | D-0090 |
| Title | PLAN.md: it changes if a tuned heuristic beats every learner | 13.4 | made precise | | D-0090 |
| Normaliser | open | model-oracle, a reference policy; hindsight if the oracle fails T3.3's checks; never changed afterwards | closed by rule | the rule reads validity checks, not scores | D-0085 |
| Cash floor | open, "decided with prof-or" | none (adopts D-0033); stock value reported | closed | section 5.3 | D-0085 |
| H4's nominal comparison | not stated | C2.1 only | fixed in round 1 | prof-stats B2 | D-0084 |
| H4's conditions | point-estimate crossing | per-pair slope test; outermost level below `δ` | replaced in round 1 | prof-stats M1, M3 | D-0084 |
| Shift families and levels | five families with 2 to 5 levels, ranges from the calibration's uncertainty | 8.1 grid plus the widen-only rule of 8.2 | replaced | related_work sec. 5, item 4; prof-advisor's T1.2 r2 | D-0084 |
| Calibration envelope | "the calibration's uncertainty" | defined in 8.2 | defined in round 1 | prof-stats M10 | D-0084 |
| "Spoilage rate" family | spoilage rate x1.5 and x2 | shelf-life divisor, both directions | renamed | spoilage is deterministic in env_spec | D-0084 |
| Cost family | "unit cost" | books that misstate the unit cost | renamed in round 1 | env_spec r1 P3 | D-0084 |
| Visibility groups | two | three | changed in round 1 | env_spec r1 P1 | D-0084 |
| RQ3 outcome categories | none | B, N, R, U and M, with fixed sentences | new | the lead's brief; the reverse crossing from prof-advisor's T1.2 r2 | D-0084 |
| Train-world spread | not stated | draws truncated inside the innermost shift level; levels labelled for spread | new | RQ3 must measure transfer, not interpolation | D-0084 |
| Shift timing | not stated | D-0032 option (c) adopted | new | 8.3 | D-0084 |
| Transfer reference | "PPO retrained inside each shifted family" | outermost level of each family-direction, 3 seeds | made precise | secondary; bounded compute | D-0084 |
| LLM transfer grid | "reduced grid if the budget requires" | the LLM transfer set (8.10), the first cut | closed | | D-0084 |
| Train worlds | 24 | 36 (6 stores, 6 windows) | replaced | every window that meets env_spec's `R_ref` constraint is used | D-0089 |
| Stores | 6 train and dev, 3 test, 1 reserve | the same counts, by hash order within state | confirmed, made reproducible | a test store in each state | D-0089 |
| Dev and test worlds | 6; 12 | 6; 12 = 3 stores x 2 windows x 2 draws | confirmed | | D-0089 |
| Store and SKU rule; SKU positions | open | 3.2 to 3.4 | closed | fixed before any data are seen; meets env_spec sections 8 and 10, P12 | D-0089 |
| Leakage and the split test | one assertion | L1 to L4 and six assertions | extended in round 1 | prof-stats M9 | D-0089 |
| SKUs per store | 50 | 50 | confirmed | PLAN.md says about 50; prompt cost grows with the SKU count; five strata of ten | D-0089 |
| Tuning attempts for heuristic, pto and ppo | 30 each | 30 each, with an equal store-day budget `E` per attempt | confirmed, made comparable | parity in attempts and in simulator use | D-0095 |
| Keep rule | a band from three evaluations | paired thresholds per arm (4.2) | replaced in round 1 | prof-stats M8 | D-0095 |
| PPO training seeds | 5, or 10 if the SD is above 0.05 | 10, fixed | replaced in round 1 | prof-stats m6, prof-rl major | D-0095 |
| Flatness | signed difference, between-seed band | absolute difference below `δ/2`, with a direction | replaced in round 1 | prof-rl B1 and major | D-0095 |
| State between episodes | not stated | a fresh arm per episode, order-invariance test | new in round 1 | prof-rl B2 | D-0095 |
| Evaluation seeds | 10 per world | 0 to 9 | confirmed | section 6 | D-0095 |
| Checkpoint, early stopping, evaluation action | not stated | final checkpoint; none; the mode | new | closes forking paths | D-0095 |
| Order of freezing | "before the arm's test run" | every arm frozen before any test run (10.1) | made stricter | stops one arm's test results reaching another's tuning | D-0095 |
| Reproduction tolerance | open | 10.8 | closed | | D-0095 |
| Retries | "may be retried" | 10.4; timeouts never count | closed | prof-stats M5 | D-0095, D-0064 |
| Fine-tuning budget | "set in the T5.1 memo" | the rule in 4.6 | closed by rule | the tier is decided at G4 (D-0011) | D-0095 |
| Prompt attempts | 8 per model | the baseline plus 8, kept on any paired improvement | confirmed; keep rule changed in round 1 | prof-rl major | D-0064 |
| Designer knowledge | not stated | every designer may know env_spec 5.1's form (4.8) | new in round 1 | prof-rl major | D-0064 |
| Practice episodes | 5 | 6 | replaced | one per dev world | D-0064 |
| Policy-as-code | 30 iterations; who edits open | 30 iterations; a scripted API loop with model A | closed | logged, reproducible, bounded cost | D-0064 |
| pac-B | "if budget allows" | the cost rule, step 2 | closed | | D-0064 |
| LLM subset | 6 worlds x 2 seeds | 24 pairs to start, cut by 9.6 | replaced | H1's precision comes first | D-0064 |
| Context policy | open | 9.3 | closed | env_spec 14.2 leaves it to the protocol | D-0064 |
| Invalid-output fallback | open | env_spec 14.2 (D-0034); call-level handling in 9.4 | closed | env_spec owns action validity (D-0043) | D-0064 |
| Price plausibility, pricing regime, cost sensitivities | not stated | S6 label, S8 and S9 registered; the rest declined (13.1) | new in round 1 | env_spec r1 P6, P7 | D-0087 |
| Heuristic's price rule | markdowns | list plus a shared static offset `b`, plus markdowns to any allowed lower level triggered by stock (4.10) | extended in round 1; per-SKU static level replaced at G1 r2 | env_spec r1 P5; prof-or G1 r2 M6 | D-0087, D-0102 |
| Which assumption ranges are run | implied for every range ("sensitivity") | one table: each range run by S8, S9, S12, an envelope or the grid, or not run, with a reason (13.1) | new at T1.10 | prof-or T2.5 r1 B1 | D-0113 |
| Lead time's down direction | none, "the shortest default cannot be shortened" | none: every default is 1 day (env_spec P38); an envelope's end over classes is the largest distance; lead time reaches +6 (8.1, 8.2) | corrected at T1.10 | prof-or T2.5 r1 M3 | D-0116 |
| P42 share check | one share, in T2.5 | four cells by shelf-life assignment and pack_min, with a pack and cover report, in T2.5a (10.10) | extended at T1.10 | prof-or T2.5 r1 M1, M2 | D-0114, D-0115 |
| Calibration-envelope label where a range differs by class | one label, from the widest class (v1.5.5) | one label per class; "inside" only if inside for every class (8.2) | corrected at T1.10 r2 | prof-or T1.10 r1 MA | D-0120 |
| Envelope label where a class's range has separate endpoints | the widest endpoint (D-0120's arithmetic) | inside only if every endpoint stays in its own closed range; unit-cost and shelf-life labels tabled (8.2) | corrected at T1.10 r3 | prof-or T1.10 r2 MC, r3 m-h | D-0125 (superseding D-0120 in this part only), D-0129 |
| Store realism | "beside" Census and EIB-121 (D-0108) | `RGM` and `WR_c` of H* attempt 0 in the pilot, fixed comparison sets and bounds, fixed sentences, no value changed (13.5) | new at T1.10 | prof-or T2.5 r1 M4, M5 | D-0117, D-0118 |
| Store realism figures, as printed | point estimates | each with its descriptive bootstrap interval, the sentence chosen by the point estimate; the margin sentence says the assumed band largely sets `RGM`, and names the M5 retailer's consolidated rate in the set (13.5) | extended at G1 r5 | prof-stats G1 r5 M3, m4; prof-advisor G1 r5 m2 | D-0117, D-0118, D-0123 |
| Practice reflection's input | "the wrapper's end-of-episode summary", not defined | env_spec 14.2's summary: book-value accounting of the arm's own episode, means per day, profit included; episode e played with playbook e − 1; only the reflection call reads it. Its profit compares SKUs within an episode, not playbooks across stores; the frozen playbook's SKU-label count is reported beside C3.1; the playbook is read against 9.2 at its freeze (9.7, H3) | defined before G1 r5; its reason corrected at G1 r5 | lead seq 675; prof-stats G1 r5 M2, m6; prof-advisor G1 r5 m1; prof-rl G1 r5 minor | D-0149, D-0156 |
| Inputs constant in PPO's training | not stated | the inputs env_spec's rules fix in every unshifted, unvaried world (no shift, no variant, free regime), after attempt 0's fixed feature map and before any normaliser, held at their fixed value; the same for every seed; inputs that one run's training left constant counted, not held (`untrained_input_days`), and entering at a structural scale listed per field; how often a rarely-varied input was clipped bounded above by `clip_input_days` and its per-field input-days, silent on moves inside the clip, read descriptively against the frozen arm's share on S7's dev pairs; every attempt's normaliser that divides by an estimated spread clips, at no more than 10, and no evaluation updates it; one evaluator at every dev checkpoint and in both cross-check implementations; the shares stated to bound frequency, not effect; a held-input day at nominal a bug with a fixed remedy; a two-sided freeze check (4.3) | new at G1 r5 (empirical, D-0152); made structural at G1 r6; scoped and scaled at G1 r7 and r8; the clip count refined at G1 r9 and r10 | prof-rl G1 r5 blocking; prof-rl, prof-stats, prof-or G1 r6 blocking; prof-or G1 r7 B1, M1; prof-stats G1 r7 M1; prof-rl G1 r8 majors; prof-advisor G1 r9 M1, M2; prof-rl G1 r9 major; all four professors G1 r10 | D-0159 (superseding D-0152), D-0167, D-0168, D-0170, D-0172, D-0174, D-0175, D-0176 |
| H4's summary counts | over the nine | given twice, over the nine and over those whose levels move no held input, naming the ones left out; lead time marked in the day-0 group (8.3, 8.6) | new at G1 r6 | prof-advisor G1 r6 M-A; prof-stats G1 r6 M1 | D-0161 |
| H3's replication | "replicates that in a different business" | Shen's question, not his conditions: a different business, a weaker practice signal and a harder transfer; three exploratory candidate reasons, practice conditions first (1, H3) | qualified at G1 r6 | prof-advisor G1 r6 M-B; literature-scout's memo | D-0162 |
| Margin sentences' direction | "worth more at higher margins, so ... may overstate" (and its mirror) | no direction: through the Lerner tie the margins set the price responses, and the net effect is not signed (13.5); P30 stays | corrected at G1 r6 | prof-advisor G1 r6 B1; prof-or G1 r6 B2 | D-0160 (superseding D-0158) |
| H4's lead-time direction | confirmatory | confirmatory, with its built-in lean towards a decline stated in H4 and 8.6; the dev bite check also runs +4 (8.9) | made explicit at G1 r5 | prof-rl G1 r5 major; prof-stats G1 r5 m3 | D-0153 |
| H2's prior; lead-time scope | open in both directions | tilted towards H* on the order side by the 1-day lead times; no world has books that show a lead time above 1 day (1, 13.1) | corrected at G1 r5 | prof-advisor G1 r5 M1 | D-0154 |
| Envelope label's wording | "beyond the statistical calibration envelope" for every family | kept for elasticity and demand level; "beyond the assumed range" for lead time, shelf life and unit cost (8.2, 8.6) | corrected at G1 r5 | prof-stats G1 r5 M1 | D-0155 (superseding D-0120 and D-0125 in this wording only) |

## 16. Reconciliation with `docs/env_spec.md` (T1.6)

Under D-0043, `docs/env_spec.md` owns how the simulator works: the order of events, the state, the
observation's contents, action validity and clipping, costs and accounting. This protocol owns the
experiment: arms, shift families and their levels, splits, seeds, metrics, budgets and analysis. Each
cites the other and does not restate its values.

### 16.1 Points of the spec this protocol relies on

| env_spec | Used here for |
|---|---|
| section 5.1, inverse-CDF coupling, and section 13, seeds | paired comparisons on the same shocks (0, 7.2); independence of pairs (7.2) |
| section 5.2, margins tied to elasticities, elasticity sources and the Lerner rule in full (D-0093, which superseded D-0083, and through it D-0070 and D-0045); the draw: one truncation per SKU through a shared department score, loaded by the fitted item-department correlation (D-0093, which superseded D-0083, and through it D-0070, D-0065, D-0069 and D-0052) | 3.5, 8.1, 8.2 |
| section 11, item 5: the calendar date is observable (D-0053) | 4.7 |
| section 7 and 14.3, reward, accounting and the episode totals (D-0046) | 5.1 |
| section 9, truncation, and D-0033, no cash floor | 5.3 |
| section 10, observation and fixed SKU positions (D-0047); section 11, what the agent cannot see and when shifts show | 3.4, 9.2, 8.3, 11.2 |
| sections 6 and 14.2, clipping, the per-SKU fallback (D-0034) and the pricing regime (P47) | 9.4, S8 |
| section 14.2, the end-of-episode summary (D-0149) | 9.7 |
| section 17, L20: every book lead time is 1 day in every world, so the pipeline is empty at every unshifted observation; which arms that favours, both sides (D-0116, D-0153, D-0154) | 1, H2, H4, 4.3, 8.6, 13.1 |
| sections 3, 6 (the pricing regime, P47), 8 (capacity), 10, 12 and 12.1: which observation inputs the rules fix in every unshifted, unvaried world, and which a shifted or variant world can move, for T2.6's list and the held set `C`; the observed fields that give the structural scales (D-0159, D-0167, D-0170) | 4.3, 10.10 (T2.6) |
| section 5.1, the dispersion floor and which k each report uses (D-0157, D-0163) | 10.10 (T2.4), 13.1 |
| section 14.3, `static_profit` written only in `naive`'s official episodes (D-0103) | 5.1, 10.10 |
| section 12, how each shift factor acts (D-0032 option (c)) | 8.1, 8.3 |
| section 14.4, the privileged channels and what each bound is | 4.5, 5.4 |
| section 14.5, the arm view | 4.3, 4.7 |
| section 5.3, calibration rules fixed before any data are read: suspect runs, holdout, candidates and criterion, second fits (D-0093; D-0099 for the candidate set) | 3.5, 8.2, 10.1 |
| section 14.3, `static_profit`, the per-SKU static profit at each grid index (D-0100) | 5.1, 7.5 (S13) |
| section 14.7, which runs may load which worlds (D-0082) | 4.1, 7.1, 8.8, 8.9 |
| section 12.1, variant worlds (D-0061); section 16, item 16, the loader seal | S9, 5.1; 4.1 |
| P01 `N` = 50, P02 `T` = 180, P04 `H`, P08 `R_ref`; P31, P32, P42, P45 | 3.3, 3.4, 9.3; S9 |
| P37's shelf-life rule and P42's floors by class (D-0114, D-0115); P38's 1-day defaults (D-0116); every assumption range (section 0, 15) | 10.10 (T2.5a); 8.1, 8.2; 13.1 |

### 16.2 Changes made in env_spec round 1

S1 to S6 of v1 were done in env_spec round 1 (env_spec response P11). This is a record of that round;
later spec rounds have since rewritten some of these sections, section 18 among them.

- 15.4 cites protocol 8.1 and gives no levels;
- 12 pipeline bins and 61 age bins;
- "shelf-life divisor";
- section 7 cites protocol 5.4;
- section 18 cites 3.2 to 3.5, 5.3, 5.4, 9.3 and 9.4.

### 16.3 Requests to env_spec from v1.1, now answered

| # | Request | Answer (env_spec, committed at 4d08e27) |
|---|---|---|
| N1 | "not seen by the agent" should cover what the environment and wrapper emit, not what designers write into arms | Done. Spec 11 (a scope paragraph and item 3) and 14.2 say so. Designer knowledge falls under protocol 4.8 |
| N2 | a sealed world configuration for the S9 cost sensitivities | Done. Spec 12.1 defines variant worlds, with D-0061, sealed at G2, and an observed `disposal_rate`. Protocol 5.1 records `variant` |

### 16.4 What remains outside the protocol's reach

- The harness check C14 does not cover shift worlds (4.1). Closing that is a change to
  `tools/harness.py`, which is Hari's. The protocol's three controls hold until then.

### 16.5 What v1.5 needs from env_spec

- **One request from this protocol** (prof-or G1 r2 M6; D-0096, as carried by D-0102). env_spec 5.2's "Parity" bullet says
  the heuristic's price rule "can hold any allowed grid level as a static per-SKU price". Under class
  H* (4.10) it should say instead: the heuristic's price rule holds list plus a shared static offset,
  and moves each SKU to any allowed lower level through stock-triggered markdowns (protocol 4.10,
  T3.1).
- **Items the reviewers raised that are the spec's own** (sim-engineer):
  - the status line and header should name protocol v1.5 at the signed commit, and cite D-0093 where
    the header still says D-0083 (integrity-auditor G1 r2 minor; prof-stats r2 n5);
  - 5.3 item 2's "probability below 1%" should say "per run", with series-level multiplicity in the
    over-flagging sentence (prof-stats r2 n2).
- **v1.4's two requests are done** (ledger seq 483): the spec cites the protocol at the signed commit,
  and 14.6 lists T3.3's exact-DP report.
- **Already present**, checked for v1.5:
  - `spoiled_hist` in the observation, for `naive`'s write-off replacement (4.5);
  - `on_hand` by age, `pipeline`, `soldout_hist` and the book costs, for class H*, including its
    projected outdating (4.10), and for the censoring-aware forecast of `pto` (4.9);
  - 7.1's critical-ratio forms. H*'s shelf-life-aware ratio equals the one-day form at `SL` = 1 up to
    a holding term of about 5×10⁻⁴, and approaches the non-perishable form as `SL` grows;
  - 14.3's exact re-scoring formula, which S12 uses;
  - 14.7's table and 16 item 16's refusal tests, which the seal and the bite check use (4.1, 8.9).
