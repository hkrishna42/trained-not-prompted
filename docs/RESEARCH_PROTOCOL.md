# Research protocol (pre-registration)

**Status: v1.11.0, the fifth amendment of the pre-registered v1.6.5 (tag `prereg-v1`); the first four
are v1.7.0, v1.8.0, v1.9.0 and v1.10.0.** Written by
protocol-author in T1.5 from draft v0, on 23 December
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
- v1.7.0, the first amendment after Hari's signature (T1.11,
  `docs/review_responses/T1.11-amendment-1-draft.md`). It was written before any official run, before
  any arm had a score on a dev, test or shift world, and before any calibrated world existed. No M5
  value was read for any of it (D-0151). Known were development figures from constructed worlds with assumed
  values. Among them was `D` by lead-time level, with an earlier version of the reference planner: 9,533,
  18,294, 20,955 and 19,403 at +0, +2, +4 and +6 (R-20261225-113544-67ea15, seed 0), known when H4's
  second scale was written.
- v1.8.0, the second amendment (T2.4b, `docs/review_responses/T2.4b-amendment-draft.md`; D-0304). It
  settles the points that env_spec 5 left open and that writing T2.4's fitting code showed (D-0301,
  D-0302). Here it changes 3.4, 3.5, 4.10, 8.2, 8.6, 10.1, 10.10, 11.2, 13.1 and 15. No M5 sales or
  price value was read for it (D-0151). It was written before T2.4's first run that reads M5 sales,
  before any calibrated world existed, and before any arm had a score on a dev, test or shift world.
- v1.8.0 also holds T3.7c's text (`docs/review_responses/T3.7b-amendment-draft.md`; D-0306). It
  settles what this protocol left open to whoever writes the confirmatory analysis (D-0305): which
  attempts and pairs count, when a result may be computed, how a test is made, and the words for the
  outcomes that had none. Here it changes 1, 4.2, 5.1, 5.4, 5.6, 7.1, 7.2, 7.5 to 7.8, 8.4 to 8.6,
  10.1, 10.3 to 10.5, 10.8, 10.10, 11.1, 13.2, 13.4, 13.5 and 15. It was written before any arm had a
  score on a dev, test or shift world and before any official run. No M5 sales or price value was read
  for it (D-0151).
- v1.8.0 also holds T2.6d's text (`docs/review_responses/T2.6c-amendment-draft.md`; D-0308,
  D-0309). It settles what env_spec and this protocol left open about the worlds, what planning their
  generator showed (D-0305) and what the red team's first attack on the simulator found (event 2922):
  the world ID, the secret part of the world key, the spread label, S8's worlds, the check before the
  seal, when the worlds are frozen and written again, a ceiling for the dispersion, and what stays
  closed of the test stores. Here it changes 0, 3.2, 3.5, 4.1, 4.3, 4.8, 5.1, 6, 7.1, 7.5, 8.2, 8.6,
  8.8, 10.1, 10.10, 11.1, 11.2, 13.1, 15 and 16.1. No M5 sales or price value was read for it
  (D-0151). It was written before any world of the study existed, and before any arm had a score on a
  dev, test or shift world.
- v1.9.0, the third amendment (T2.9b, `docs/review_responses/T2.9b-amendment-draft.md`; D-0309,
  D-0310, D-0327, D-0366, D-0367). It settles the later points of the red team's first attack on the
  simulator (ledger events 2922, 2936 and 2971): the arm plays in a process of its own, what a file
  that a model writes may do, what the end of an episode can be worth, the main comparisons without
  the last four weeks, and what the two unit-cost directions measure. It also adds four rules that
  prof-stats asked for on reading the analysis code, settles seven places where the text was silent
  or could be read two ways, and writes down eight readings of that code (events 3088, 3141, 3148,
  3159, 3170, 3185 and 3186). It says how a figure gets into the paper that does not come from the
  test or shift worlds (events 3172, 3180, 3182, 3187, 3225 and 3226), and what the paper says of
  elasticities that rest on their department (event 3188). Here it changes 4.1 to 4.3, 4.7, 4.8,
  5.1, 7.1, 7.2, 7.5 to 7.8, 8.2, 8.5, 8.6, 9.4, 9.5, 9.8, 10.1, 10.3 to 10.5, 10.10, 11.1, 11.2,
  13.1, 13.2, 15 and 16.1. Known were the gains of end-games on made-up stores, on which 4.7's old
  gate fired, and a repeat of the calibration's fit on made-up sales, in which the standard errors
  of elasticities that rest on their department were too small. No M5 sales or price value was read
  for it (D-0151). It was written before any world of the study existed, and before any arm had a
  score on a dev, test or shift world.
- v1.10.0, the fourth amendment (T2.9b, `docs/review_responses/T2.9b-supplement.md`; D-0376, D-0381,
  D-0389, D-0372, D-0379, D-0380, D-0387). It holds what the last cross-check of the third amendment
  asked for (events 3564 to 3567, 3570, 3573, 3582, 3618 and 3619), three wordings kept from that
  amendment's last round (events 3255 and 3258), what stays closed for a small group (events 3503,
  3534, 3644 and 3654), what its own five reviews asked for (events 3674 to 3677, 3733, 3734, 3736,
  3750, 3756, 3767 to 3770, 3816, 3817, 3824 and 3890 to 3892), and four small points (events 3687,
  3706 and 3710). Here it changes 1 (H4), 4.5, 4.7, 4.10, 5.5, 7.1, 7.2, 7.5, 7.6, 9.4, 10.3 to
  10.5, 10.8, 10.10, 11.1, 13.1, 13.2, 13.4 and 15. No M5 sales or price value was read for it
  (D-0151). It was written before any world of the study existed, and before any arm had a score on
  a dev, test or shift world.
- v1.11.0, the fifth amendment (T2.9c, `docs/review_responses/T2.9c-supplement.md`; its rows in the
  changelog name the decisions). It settles points that the text left open, most of them in the rules
  for the time before an arm's freeze, and corrects sentences that notes in the ledger had marked for
  the next change. It changes no hypothesis, no metric, no test or shift world and no analysis; a row
  that can change the number of pairs of a test says so. No M5 sales or price value was read for it
  (D-0151); where a text was written with the counts of T2.4's first fit known, its row says so. It was
  written before any world of the study existed, and before any arm had a score on a dev, test or shift
  world.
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
    set-down). The lead's D-0177 binds T4.5's runner to produce and check the summary's eight counts;
  - from the first amendment: the decisions that the v1.7.0 rows below name;
  - from the second amendment: D-0304, which fills in D-0093's calibration rules and D-0084's envelope;
    and D-0306, on what the analysis plan left open.
  - from T2.6d's text in the second amendment: D-0308, on the worlds and on what stays closed of the
    test stores; D-0309, on the secret part of the world key, the dispersion ceiling and a book cost
    above list.
  - from the third amendment: D-0309 again, on the arm's own process, the end of an episode, the
    keep rule and the cost directions; D-0310, on the control of 4.7's gate and the one change of
    the end value; D-0327, on the analysis code (7.1, 7.2, 7.5 to 7.7, 8.5, 8.6, 10.3, 10.5);
    D-0366, on figures that do not come from the test or shift worlds (4.1, 4.3, 4.8, 7.1, 7.5, 7.8,
    9.5, 10.4, 10.10, 13.1, 13.2); and D-0367, on elasticities that rest on their department, with
    D-0329, on the numbers of small groups (8.2, 13.1). The first two replace the wrong-if clause of
    D-0053, whose rest stands.
  - from the fourth amendment: D-0376, on the cause of a missing episode, later closing notes, runs
    that start too early, the days that a retry keeps, repeats, and a model whose episodes could not
    all be made again (1, 4.5, 4.7, 5.5, 7.1, 7.2, 7.5, 7.6, 9.4, 10.3 to 10.5, 10.8, 10.10, 11.1,
    13.4); D-0381 and D-0389, on which failures use up a retry, who may leave one out, what has to
    hold with a corrected record or an early run, and what follows if somebody removes a file (1,
    7.1, 10.3 to 10.5, 10.8, 10.10, 13.1, 13.2, 13.4); D-0387, on what S7 says of selection, what
    4.10's rule of 20 counts, and which runs of T3.1 are cited (1, 4.10, 7.5, 10.10); and D-0372,
    D-0379 and D-0380, on what is held back for a small group (7.2, 7.5, 7.6, 13.1).
  - from the fifth amendment: the decisions that the v1.11.0 rows below name.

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
the round-10 reports ("r10"). v1.7.0 is the first amendment (T1.11). v1.8.0 is the second
(T2.4b); "gap" below is a point of T2.4a's list (`docs/review_responses/T2.4a-gaps.md`).
v1.8.0 also holds T2.6d's text. "T2.6c gap" is a point of T2.6c's list (`T2.6c-gaps.md` there),
"T2.6c V" one that the rulings on that list added (`T2.6c-words.md` there), and "T2.9a V" one that the
red team's first attack led to (`T2.9a-words.md` there). v1.9.0 is the third amendment (T2.9b).
"T2.9a X" is a later point of the same file. v1.10.0 is the fourth (T2.9b's supplement), and v1.11.0
the fifth (T2.9c).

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
| v1.7.0 | 0, 1 (H4), 7.5, 7.7, 8.4 to 8.6, 11, 15 | "declines", "rises" and "below `δ`" need both scales; one set of pairs for each family-direction | rl, adv T3.3 (events 2426, 2427) | D-0349 |
| v1.7.0 | 7.5 (S5), 8.4 | S5 covers H4's slopes and outermost levels with `NS_h`; two profit scales without `naive` join S5; the bound's looseness and the planner's ceiling by level | rl, or T3.3 (events 2425, 2426); stats T1.11 r1 | D-0350 |
| v1.7.0 | 1 (H4), 5.4 | what a larger or smaller `D` makes easier, 13.5's triggers and the flatness rule included | adv T3.3 (event 2427); stats, or, rl T1.11 r1 | D-0351 |
| v1.7.0 | 5.4 | what `D` is made of, always printed; `naive` stays | or, rl T3.3 r1 | D-0352 |
| v1.7.0 | 4.5, 5.4, 5.6, 7.1, 7.6, 8.4, 8.9, 10.6, 10.8, 11.1, 11.2, 13.1, 13.2, 13.4, 13.5, 15 | what the reference planner may play, two kinds of plan being order-up-to rules of the heuristic's kind; what NS = 1 means, in the abstract's sentences too; shares by kind of plan always printed; the planner is final; what is run again, and what the fallback is, if a reference arm is found faulty; a model whose episodes cannot all be made again still counts in H1, H3, H5 and the title rule | or, rl, adv T3.3 (events 2425 to 2427); or, rl, stats T1.11 r3, r4; adv, or (events 2535, 2541, 2543, 2545); aud, stats, rl (events 2555 to 2559) | D-0288, D-0295, D-0296, D-0355 |
| v1.7.0 | 1 (H4), 4.3, 7.5 (S4), 8.3, 8.6, 11.2, 13.1, 15 | the trained arm's action decoder counts stock on order; no sign is claimed for lead time against H* | rl T3.4; rl, stats, or T1.11 r1 | D-0258, D-0271, D-0353 |
| v1.7.0 | 7.5 (S14) | C2.2 without erratic short-life products | or T3.2 r2 | D-0287, D-0354 |
| v1.7.0 | 1 (H4), 4.8, 4.10, 5.1, 8.6, 10.1, 10.4, 10.10, 11.2, 13.5, 15, 16.5 | class H* strengthened; 13.5's clause on the items it leaves unstocked, with the count of `e_c` before its reason is printed, and the replay that count may need | or T3.1 r1, r2; or (events 2769, 2802); stats T1.11 r5, r6; aud (events 2805, 2823); rl (event 2824); event 2792 | D-0259, D-0268, D-0273, D-0300 |
| v1.7.0 | 8.9, 10.1, 10.7, 10.10 | the pilot starts with the reference arms alone, and the question of time is settled by a recorded decision before a compared arm plays; who sees figures by SKU, and what is held back from the authors; a row for T3.3b | adv T3.3 (event 2427); aud (events 2440, 2531, 2542, 2549); adv (event 2543); rl T1.11 r1 | D-0289, D-0356 |
| v1.7.0 | 4.3, 4.7 | two departures for T3.4's cross-check | rl T3.4 | D-0218, D-0262 |
| v1.7.0 | 5.1, 9.3, 9.4, 10.4 | fields and not SKUs; the retry; the outage limit; notes on fallback days; `served_model_mismatches` | T4.2, T4.2a | D-0209, D-0244, D-0248, D-0264 |
| v1.7.0 | 7.1, 9.4, 10.4, 10.8, 10.10 (T3.10, T4.7a, T6.1a) | finished episodes of a failed run; the key counts attempts; `run_id` is no part of identity; `fallbacks.jsonl`, and the policy-as-code arms' clock in reproduction; the reproduction sample is drawn by arm from three sets, each with its own seed; what is reported and what is left out | T4.2a; T3.7a; aud (events 2440, 2474, 2478, 2480, 2555); stats (events 2477, 2485, 2556) | D-0260, D-0264, D-0272, D-0289, D-0290, D-0293, D-0358, D-0359 |
| v1.7.0 | 1 (H1), 4.8, 13.1 | what the prompts withhold | rl T4.2 r2 | D-0249, D-0360 |
| v1.7.0 | 5.1, 5.4 | `hindsight_bound`; `by_sku.jsonl`, with `reference_report` and the profit by SKU | T2.8, T3.3; stats, rl T1.11 r1 | D-0200, D-0240, D-0289, D-0362 |
| v1.7.0 | 4.5, 8.8, 10.10 (T2.9), 13.1 | capacity and opening stock are at most `Q_max` cases; T2.6b may read shifted train and dev worlds | or T2.3a, T1.11 r1 (event 2442) | D-0361 |
| v1.7.0 | 4.3, 5.1 | two wordings: what 10.6 makes stale, and what `static_profit`'s rule hides | aud r11 minor; rl r5 minor | D-0363 |
| v1.7.0 | 4.3, 8.6 | the dev share of clipping: no direction and no cause claimed for the difference from it; the untrained-input share at a level is not put down to the shift | adv r11 E, event 2530; stats r11 n1 | D-0364 |
| v1.8.0 | 3.5 (L2) | the test stores' own reference-price term may be fitted on their data | gap 1; aud, stats (events 2827, 2833; aud T2.4b r1) | D-0304 |
| v1.8.0 | 3.5 (L2) | the zero share joins the item-store quantities | gap 9; stats (event 2833) | D-0304 |
| v1.8.0 | 8.2 | how the envelope's three parts are read; the demand level's envelope; what holds if no SKU is drawn; when an estimate rests on its own item's prices | gaps 6, 17; or, stats (events 2812, 2813, 2815) | D-0304 |
| v1.8.0 | 3.5 (spread label), 8.2 | under the zero-inflated form the demand level is that of expected demand, `α_i + log(1 - π_i)` | gaps 4, 6; stats (T2.4b r1, event 2877) | D-0304 |
| v1.8.0 | 8.2, 8.6 | a level's label when no SKU is drawn | N1; stats (events 2813, 2848) | D-0304 |
| v1.8.0 | 10.10 (T2.4) | T2.4 also reports the counts that 8.2 asks for | gap 17; or (event 2812) | D-0304 |
| v1.8.0 | 3.5 (split test) | P19, P20 and P22 come from the train-and-dev stores and the train windows only | gap 7; aud, stats, or (events 2809, 2815, 2817) | D-0304 |
| v1.8.0 | 3.5 (L2), 11.2 | a test store's list prices are its own, and may come from its own data | or (event 2812, C) | D-0304 |
| v1.8.0 | 10.10 (T2.4) | T2.4 reports the allowed price levels, and when it asks Hari about them | gap 19; or (event 2812, B) | D-0304 |
| v1.8.0 | 10.10 (T2.4), 13.1 | the 5% question on the dispersion floor reads the train-and-dev stores only; the two counts are reported apart | gap 14; aud, stats (events 2809, 2815) | D-0304 |
| v1.8.0 | 13.1 | the source counts that the clustered standard error would have led to are printed too, for the selected specification | gap 2; stats T2.4b r1, r2 | D-0304 |
| v1.8.0 | 4.10 | what the paper says beside H2: at attempt 0 `pto` starts every episode with its event and SNAP effects at zero; and if demand rises before events, that favours `ppo` over H* and over `pto` | gap 10; or, stats (events 2817, 2848, 2881, 2883; or T2.4b r1, r2; stats T2.4b r2) | D-0304 |
| v1.8.0 | 10.10 (T3.6) | T3.6 records whether the kept `pto` still starts its event and SNAP effects at zero | gap 10; or T2.4b r1, r2 | D-0304 |
| v1.8.0 | 10.10 (T2.5a) | SKUs are counted by shelf-life class and volume group | gap 3; or (event 2812) | D-0304 |
| v1.8.0 | 10.1, 10.10 (T2.4, T2.6) | the check before G2 comes after T2.6 has written the worlds; T2.6 checks that all world keys differ | gap 18; or (event 2812) | D-0304 |
| v1.8.0 | 3.4 | Foods is `cat_id` FOODS; ties in sales | gap 17; or (event 2812) | D-0304 |
| v1.8.0 | 15 | D-0304 joins the rows on the calibration rules and on the calibration envelope | | D-0304 |
| v1.8.0 | header, 11.1, 15, this changelog | T3.7c's lines and rows. "T3.7b gap" is a point of T3.7b's list (`docs/review_responses/T3.7b-gaps.md`), "T3.7b W" one that the rulings on it added, and "T3.7c F" one that this text turned up (both in `T3.7b-words.md` there). "T3.7c r1" and "T3.7c r2" are the first two rounds of its reviews | | D-0306 |
| v1.8.0 | 7.6, 13.2 | a sentence for a difference that is shown to be smaller than `δ`, also where an arm is ahead | T3.7b gap 1; stats (events 2845, 2876) | D-0306 |
| v1.8.0 | 1 (H1, H3), 7.5, 13.2 | the list of models and comparisons is closed at T4.3's decision; eight reasons for a model without a result | T3.7b gap 2; rl, stats (events 2843, 2845, 2876); T3.7c r1 rl m3 | D-0306 |
| v1.8.0 | 7.1, 10.1, 10.10 | when a note counts, and its form; runs made on another machine; stops 1, 4, 9 and 11, and which runs the stops cover; the brief's list, who makes and checks it, and when; one rule for the cap of a run; how a stop is resolved | T3.7b gap 3; aud, stats (events 2844, 2845, 2853, 2874); T3.7c F2, F13 to F15; T3.7c r1 aud M1, rl m6, m7; T3.7c r2 rl m1 | D-0306 |
| v1.8.0 | 5.4 | an anchor's episode is missing | T3.7b gap 4; stats (event 2845) | D-0306 |
| v1.8.0 | 7.5 | the error rate of "the model ahead" | T3.7b gap 5; stats (event 2845); T3.7c r1 stats m2 | D-0306 |
| v1.8.0 | 7.7, 10.3, 10.5, 10.8 | six blocks; nothing that reads a block is computed before the integrity-auditor has closed it; the form of the closing note | T3.7b gap 6; stats, rl, aud (events 2843, 2845, 2851 to 2853, 2874); T3.7c F2, F7; T3.7c r1 aud minor | D-0306 |
| v1.8.0 | 7.2 | exact ends for the interval, without a grid; how the sign vectors are drawn, and what a tie is | T3.7b gaps 7, 8; stats (event 2845); T3.7c r1 stats m5 | D-0306 |
| v1.8.0 | 7.2, 7.5 (S5), 7.6 | one sentence for each result that the second seed or a rerun changes, or that a rerun could not check; a rerun is under the condition for an arm's own errors too; when a result reached by filling in missing episodes may stand in the abstract; the order of the sentences after a result; the smallest p-value with the interquartile mean | T3.7b gap 9; stats (events 2845, 2876, 2917, 2962, 2981, 2982, 3010, 3011); T3.7c r1 stats B3, M3, m3, m4; T3.7c r2 stats B1, M1, m2, m3 | D-0306 |
| v1.8.0 | 13.2 | sentences for H2's outcomes that had none | T3.7b gap 10; stats (event 2845) | D-0306 |
| v1.8.0 | 7.2 | too few pairs left: the hypothesis stays in the count and is not supported | T3.7b gap 11; stats (event 2845) | D-0306 |
| v1.8.0 | 8.6, 13.2 | one sentence for each model when H1 is not supported, and one ending for a model that is not distinguished; the level of the intervals | T3.7b gap 12; stats (events 2845, 2962); T3.7c F10; T3.7c r1 stats B2 | D-0306 |
| v1.8.0 | 1 (H4), 7.6, 8.4 to 8.6, 15 | category Z; sentences for a rise without a crossing, for the outermost level whether its test rejects or not, and for no pair left; no interval for the crossings of R and M; the summaries count the family-directions that ran and name the others | T3.7b gap 13; stats, rl (events 2843, 2845, 2851, 2876, 2960); T3.7c F3, F4, F11; or (event 2950); T3.7c r1 or 2 to 4 | D-0306 |
| v1.8.0 | 7.1 | what the analysis run declares as its inputs | T3.7b gap 14; aud, stats (events 2844, 2845) | D-0306 |
| v1.8.0 | 7.1 (missing episodes), 7.5 (S5) | how S5's reruns are made; a missing episode of one training seed | T3.7b gap 15; stats, rl (events 2843, 2845, 2852); T3.7c r1 stats B1 | D-0306 |
| v1.8.0 | 7.5 (S4, S10 and the count of comparisons), 7.6, 13.2 | what "established" and "ahead" may say outside the confirmatory list | T3.7b gap 16; stats, rl (events 2843, 2845, 2876); T3.7c F5; T3.7c r2 stats m4 | D-0306 |
| v1.8.0 | 5.6, 10.1, 13.2, 13.5 | how the pilot's triggers are read, and the order of their sentences; what the paper calls itself if pricing was worth nothing, or if no markdown is possible; a sentence if most of the short or medium shelf-life SKUs are assumed | T3.7b gap 17; or (event 2842); T3.7c r1 or 5 to 7; T3.7c r2 or m3 | D-0306 |
| v1.8.0 | 4.2, 7.1, 7.5, 7.8, 8.5 | what counts as a secondary interval and as a test; `n - 1` in every spread | T3.7b gap 18; stats (event 2845); T3.7c F8 | D-0306 |
| v1.8.0 | 5.1, 7.1 | a run whose declared world family does not match; the sha256 of the world file in every episode record | T3.7b gap 19; aud, stats (events 2844, 2845, 2853); T3.7c r1 or 1, aud M2; T3.7c r2 or m1 | D-0306 |
| v1.8.0 | 1, 7.1, 8.5, 8.6 | a claim for an arm that lost episodes to its own errors has to hold with them scored at its lowest NS, on the planned pairs; a slope for each of its two arms in turn | T3.7b W20; rl, stats (events 2843, 2852, 2876, 2963, 2981); T3.7c F6, F12; T3.7c r1 stats B1, M3, rl m1; T3.7c r2 stats m1 | D-0306 |
| v1.8.0 | 7.1 | `ppo` with exactly its ten training seeds, on every pair and in every block that lists it; how many training runs each final seed took | T3.7b W21; rl, stats (events 2843, 2851, 2852); T3.7c F1 (events 2958, 2959); T3.7c r1 rl M2, m2 | D-0306 |
| v1.8.0 | 10.4 | the order in which the arms that call a model start, and a list of what started out of it | T3.7b W22; rl (events 2843, 2851); T3.7c F9; T3.7c r1 rl M1, stats M2; T3.7c r2 rl m2, aud minor | D-0306 |
| v1.8.0 | 13.4 | a title that names prompting needs H1 | T3.7b W23; stats (event 2845) | D-0306 |
| v1.8.0 | 7.5 (S9), 10.10 | who checks the closing notes and the cause of a retry; T6.3 and T7.2; which arms play S9 | T3.7b W24; aud, stats (events 2844, 2845, 2853) | D-0306 |
| v1.8.0 | 10.10 (T2.6, T2.12), 16.1 | the check that each world's file name, ID and hash agree; the two records and the index of the worlds; env_spec 13's world ID joins 16.1 | T2.6c gap 1; stats, aud (events 2875, 2878) | D-0308 |
| v1.8.0 | 3.5 (spread label), 8.6 | the label counts how many of a level's twelve test worlds lie inside the train-world range, and the count at zero shift stands beside it; for demand level the statistic holds the shift | T2.6c gap 2; stats (events 2875, 2879, 2886) | D-0308 |
| v1.8.0 | 0, 3.5, 4.3, 5.1, 7.1, 7.5 (S8), 10.10 (T2.6) | S8's twelve constrained-regime worlds: who makes them, their family, key and folder; `P_test` is the free regime; which keys have to differ; the row-count check counts S8's episodes apart | T2.6c gap 4; or, stats, aud (events 2873, 2875, 2888); stats T2.6d r1 | D-0308 |
| v1.8.0 | 10.10 (T2.6), 16.1 | every world is checked before the seal | T2.6c gap 5; aud (events 2878, 2888) | D-0308 |
| v1.8.0 | 3.2, 3.5 (L3), 4.1 (control 3), 4.8, 10.10 (T2.4, T2.6, T6.0), 11.1, 15 | L3 binds people and agents too: what stays closed of the test stores, until when, and who looks for a breach; which files an arm's author may not open, and what the author gets instead | T2.6c gap 6; aud, stats, or (events 2878, 2886 to 2888); aud, rl, stats T2.6d r1 | D-0308 |
| v1.8.0 | 8.8 | who makes the shifted train and dev worlds, and with what | T2.6c gap 7; or (event 2873); rl T2.6d r1 | D-0308 |
| v1.8.0 | 13.1 | a sentence on the share of the demand levels' uncertainty that the nominal worlds leave out | T2.6c gap 9; stats (event 2875) | D-0308 |
| v1.8.0 | 3.5 (a parameter draw), 11.2 | a draw covers elasticities and demand levels only; what else a test store has of its own | T2.6c gap 10; stats, or (events 2875, 2883); stats T2.6d r1 | D-0308 |
| v1.8.0 | 3.5, 10.1, 11.1, 13.1 | when the worlds may be written again, who approves it, and that the paper counts the writings; T2.5a's share check comes before the first world | T2.6c V11; or, aud (events 2873, 2878, 2887, 2897); or T2.6d r1 | D-0308 |
| v1.8.0 | 3.5, 4.1 (control 2), 6, 7.5 (S9), 8.2, 10.10 (T2.6, T2.12), 11.1 | the worlds, open and sealed, are frozen as soon as T2.6 has written them, and not at T2.12 | T2.6c V12; or, stats, aud (events 2873, 2875, 2888) | D-0308 |
| v1.8.0 | 10.10 (T2.6, T2.12) | a second agent runs the generator again and compares the hashes, in a registered run, and once more with the code that T2.12 freezes | T2.6c V14; stats, aud (events 2875, 2886, 2888); or, aud T2.6d r1 | D-0308 |
| v1.8.0 | 8.2 | levels are numbered from nominal outwards | T2.6c V15; stats (event 2875) | D-0308 |
| v1.8.0 | 5.1, 7.5 (S13), 10.10 (D-0103's row, T3.3b) | `static_profit` moves to `by_sku.jsonl`, and the scan reads both files; S13 cannot be recomputed from the public files | T2.6c V17, D-0307; stats, aud (events 2886, 2888) | D-0308 |
| v1.8.0 | 5.1 | `world_family` names all six families that the loader knows | or, aud T2.6d r1 | D-0308 |
| v1.8.0 | 4.1 (control 3), 10.1, 10.10 (T2.4), 11.1, 13.1, 16.1 | the world key takes a secret part, drawn once before T2.4 reads M5 sales or prices; the audit looks for keys in an arm's files; the paper counts the runs of the script | T2.9a V18; aud, stats, rl (events 2926, 2929, 2930, 2937, 2939) | D-0309 |
| v1.8.0 | 10.10 (T2.4), 13.1, 16.1 | a ceiling for the dispersion, and the count of the item-stores that it sets | T2.9a V19; stats, or (events 2928, 2929) | D-0309 |
| v1.8.0 | 15 | D-0308 joins the rows on the train-world spread and on the seal | | D-0308 |
| v1.9.0 | header, 15, this changelog | T2.9b's lines and rows | | D-0309, D-0310, D-0327, D-0366, D-0367 |
| v1.9.0 | 4.1, 9.4, 10.10 (T3.6, T4.2d), 11.2, 16.1 | in every scored episode the arm plays in a process of its own; what happens when an arm's process does not answer or ends; the audit reads the runner's record of it | T2.9a X1; aud, rl (events 2926, 2930, 2937, 2938, 2941, 3052, 3086, 3142) | D-0309 |
| v1.9.0 | 9.8, 10.10 (T4.6) | what a file that a model writes may import and do, checked before it is scored and enforced while it plays; what the model is told; when two crashes have the same reason | T2.9a X2; rl, aud (events 2926, 2930, 2937, 2938, 3052) | D-0309 |
| v1.9.0 | 4.7, 5.1, 10.1, 10.4, 10.10 (T2.9, T3.9, T4.8), 11.1, 13.1, 15, 16.1 | the tail; the gate of the end-game probe asks for a size, with a control in mid-episode, in place of the classical keep threshold, changed after the gate as signed was seen to fire on made-up stores (events 2922, 2936, 2971); what follows if it fires; `profit_before_tail` | T2.9a X3; or, stats, rl, aud (events 2928 to 2930, 2935, 2938 to 2940, 2974 to 2976, 3052, 3084 to 3086) | D-0309, D-0310 |
| v1.9.0 | 4.2, 4.7, 4.8, 9.5, 11.2, 13.1, 15 | an attempt is kept only if it also gains before the tail; the paper counts what only this condition refused | T2.9a X4; rl, stats (events 2930, 2937 to 2939, 2941, 3052) | D-0309 |
| v1.9.0 | 7.5 (S15, the count of tests), 7.6, 7.7, 11.2 | C2.1, C2.2 and H1's comparisons again without the last four weeks, treated as a rerun of S5 | T2.9a X5; stats, rl (events 2929, 2938, 2939, 3052, 3085) | D-0309 |
| v1.9.0 | 5.1, 7.7, 8.6, 11.2, 16.1 | what the two unit-cost directions measure, said beside them, with a check that no arm's play changed; mean prices beside the elasticity directions | T2.9a X6; or, stats (events 2928, 2929, 2935, 2939, 3052) | D-0309 |
| v1.9.0 | 7.1 (missing episodes), 7.2, 10.5 | what rounding leaves of zero counts as zero; in H4's condition 1 an estimate below `δ` by no more than 1e-12 counts as `δ`; a comparison without a pair left has no result, and S5's two reruns are not made for it; a failed episode whose retry a budget stop prevented also needs 10.4's decision | T3.7b r1 stats m1, m2; stats T2.9b r3 (events 3088, 3141, 3148, 3159) | D-0327 |
| v1.9.0 | 7.2 (`T_k`), 7.5 (S5), 7.6, 7.7, 8.5, 8.6 | seven places where the text was silent or could be read two ways: what stands for a rerun without a pair left; which family-directions the sentence on a nominal advantage below `δ` precedes, and what S5's rerun with `NS_h` says in its place; a sentence if a curve's category is another one against the gap without shift; the pairs without a `D_h`, and a sentence if pairs left out may be why a rerun differs; `T_k` on curves; the code's readings only fill gaps, on a list that is fixed before the freeze | T3.7b, the code held against the text; stats (event 3170) | D-0327 |
| v1.9.0 | 7.1, 10.3 | eight readings of the analysis code that settle a confirmatory pair or test: the planned pairs and levels come from the lists, and a number that is not the design's refuses the test; a refused attempt is not one of the two failures; stop 12 asks about every pair of the list; which causes a note may carry; a later closing note needs a decision, and both outcomes are printed; a start that the guard refused; a training seed of `ppo` missing for another reason; attempts are counted afresh by arm | T3.7b, the code held against the text; stats, aud (events 3185, 3186) | D-0327 |
| v1.9.0 | 4.1, 4.3, 4.8, 7.1, 7.5 (S7), 7.8, 9.5, 10.4, 10.10, 13.1, 13.2 | how a figure gets into the paper that does not come from the test or shift worlds: from official runs in four campaigns, which together hold every work that can be repeated from frozen files, each made once after a decision that lists it, with a label, and counted by the training run where one trains; as a count from the ledger; worked out from frozen files; and otherwise by the ID of the decision or report that records it, without its number, until Hari decides on design figures | T3.7b; aud, stats, rl (events 3172, 3180, 3182, 3186, 3187, 3225, 3226); T4.2d, T2.10 (events 3247, 3250); Q-041 | D-0366 |
| v1.9.0 | 8.2, 13.1 | two more counts, on drawn SKUs whose elasticity rests on their department; a sentence beside the envelope if more than half of them do; env_spec 5.2's fourth fixed sentence; what the report leaves out under D-0329 | T2.4a r1 stats major 1; stats (events 3184, 3188) | D-0367 |
| v1.10.0 | header, 10.10 (T3.5b, T3.6, T3.7f, T4.6, the integrity-auditor), 15, this changelog | the supplement's lines and rows | | D-0376, D-0381, D-0389, D-0372, D-0379, D-0380, D-0387 |
| v1.10.0 | 10.3 (the cause) | an arm's programming error stays the cause of an episode, whatever came after it, stale runs aside; the closing note also names the decision that gave the cause of a last failure | stats (event 3566); event 3573 | D-0376, D-0381 |
| v1.10.0 | 1 (H4's condition 1), 7.1 (an episode whose file somebody removed or changed; decisions on stops), 10.3, 10.4, 10.8, 13.2, 13.4 | such an episode of an arm that calls a model, or of policy-as-code, is not played again; a claim that involves its arm has to hold with the episode at its arm's lowest NS too, or at its highest, whichever speaks against the claim, with the arm's own errors scored beside it and without them, and H4's estimate too if `ppo` lost the episode; for the title a model is ahead without that episode or with it at its highest NS, each also tried with `ppo`'s own errors at its lowest NS; no claim reads a finished run of which a file is gone, and after a reviewed decision a new run takes its place, in which an episode whose record and answers are whole is played from file and any other is played anew if the arm's answers repeat; if one is then missing although nobody removed its file, and a result of it is still on file, every yes that involves the arm has to hold with that result too | aud (events 3736, 3891); rl, stats (events 3768, 3769, 3816, 3824, 3890, 3892); events 3750, 3770 | D-0389 |
| v1.10.0 | 7.1 (an arm's own errors), 13.4 | for the title a model counts as ahead if the test that favours it rejects on the episodes completed, also where its own errors take the claim away, or with the episodes that `ppo` lost to its own errors at its lowest NS | rl (event 3768); events 3756, 3770 | D-0389 |
| v1.10.0 | 10.3 (a later closing note), 1 (H4), 7.5 (S5, S10, S15), 7.6, 11.1, 13.4 | once a score or a profit of the block had been read, a test, an estimate, an interval or a rerun gives a yes only if it does under every closing note, and a model ahead under any of them bars a directional title; what an earlier note said of a run that stayed, and what a note without an outcome said, still binds, all its entries together; 7.1's checks are no reading, and a note corrected before any reading binds nothing | stats (events 3566, 3567, 3618, 3676, 3734, 3769); aud (event 3736) | D-0376, D-0381, D-0389 |
| v1.10.0 | 7.1 (after a simulator bug) | a new run is too early until the decision and its board review are both on file, and only a reviewed decision that says what had been seen sets it aside; if a score had been seen, a yes has to hold with both runs | stats (events 3566, 3676, 3734) | D-0376, D-0381 |
| v1.10.0 | 7.1 (an arm's own errors), 7.2 (`T_k`) | two counts of pairs are printed | aud (event 3564) | D-0376 |
| v1.10.0 | 4.7, 5.5, 9.4, 10.4, 10.5, 10.8 | a retry, or an episode that a budget stop broke off, plays from file the days that were already played; a model's last days without a reply or a timeout are asked anew, however the run ended; the reference planners and 10.8's reruns start from day 0 | aud (events 3565, 3674); rl (events 3570, 3619, 3677, 3733) | D-0376, D-0389 |
| v1.10.0 | 10.4, 10.5, 7.1 (form of a note, stops 3 and 4, training runs, retried episodes), 13.1, 13.2 | a failure uses up the one retry only where days that somebody may have seen are drawn anew; from an episode's second failure on a decision gives the cause; leaving an episode missing needs Hari; the file of the run before takes the place of a lost one; the session logs are searched before every retry whose file is lost, and a model's call log is checked for calls that are missing and for replies that were changed | aud (events 3674, 3736, 3767); rl (events 3677, 3733, 3768) | D-0381, D-0389 |
| v1.10.0 | 7.1 (official runs outside the test and shift worlds) | what may differ in a repeat; what the decision on a second training campaign says; both verdicts are printed | stats (event 3258); rl (events 3255, 3677) | D-0376 |
| v1.10.0 | 7.2, 7.5 (S10, S11, S13), 7.6, 13.1 | what is held back for a group of fewer than ten SKUs, and what stands in its place | aud, stats (events 3501, 3534, 3644, 3654, 3676); Q-042 (event 3503) | D-0372, D-0379, D-0380 |
| v1.10.0 | 4.5 | a model's earlier episodes count for 13.4 only if its new ones are incomplete | or (event 3582) | D-0376 |
| v1.10.0 | 7.5 (S7) | which dev scores carry the label of a selection, and that a fall from dev to test is not read as a weakness of an arm | stats (event 3706); rl (event 3733) | D-0387 |
| v1.10.0 | 4.10 (the check of the Poisson count) | the rule of 20 counts distinct item-stores, behind the share or behind the median | or T3.1 r3 J1; event 3710 | D-0383, D-0387 |
| v1.10.0 | 1 (H4), 4.10 | seven runs of T3.1 are cited by their repeats from main, which have the same figures | or T3.1 r3 J2; event 3687 | D-0387 |
| v1.11.0 | 4.2, 9.8 | where a pair has no gap, the keep rule's threshold takes the number of pairs left; 9.8 points to it and no longer repeats the formula | rl (event 3972) | D-0425 |
| v1.11.0 | 4.2 | the stop on `NS_h` looks at every pair with a bound above `naive`'s profit; an attempt above the bound stops its loop on any pair, until 4.5 has closed the failure | rl (event 3972); lead (event 3981) | D-0426 |
| v1.11.0 | 4.2 | no attempt is judged before the three reference arms have an episode on every pair; what holds if `hindsight` cannot be repaired, or if the bound is the normaliser | rl (event 3972) | D-0426 |
| v1.11.0 | 9.5, 10.10 (T4.4), 11.1 | a dev world without a gap, or with a small one by 5.4, or whose median gap is not above zero, is passed over for the prompts' evaluator and their guard, before attempt 0 is played; what holds if too few are left | rl (event 3972; T2.9c r1, r2) | D-0426, D-0507, D-0513 |
| v1.11.0 | 4.2, 9.5, 9.7, 9.8, 10.4, 10.10 (T4.4 to T4.6), 11.1, 15 | an attempt, an episode of the prompts' guard or a practice episode that the provider, the machine or the budget broke off waits and is played on, however often, and is lost only if a fixed test shows that it is itself the cause, and never for an error of the lab's account; the same for the calls of a reflection and of an iteration, and what a timeout or a refusal means there; anything else that ends a wait is a deviation; what takes attempt 0's place in any arm if it is a crash | rl (event 3972; T2.9c r1); lead (event 3981) | D-0427, D-0504 |
| v1.11.0 | 9.1, 9.7, 9.8, 10.4, 10.10 (T4.3 to T4.6), 11.1 | the model, its provider and the two names of their replies are fixed by T4.3's decision, from attempt 0 on; a reply under another name is never used in tuning or practice either, and its call is made again; a second name that turns out to be the same model counts only for calls made after that decision | rl (T2.9c r1, r2) | D-0504, D-0513 |
| v1.11.0 | 4.1, 15, 16.4 | the harness now refuses the shift and variant worlds as it refuses the test worlds, and counts campaigns on each; what it still does not see | lead (event 3921); Q-023 | D-0426 |
| v1.11.0 | this changelog | the v1.10.0 row on an episode whose file somebody removed names the last rule of 10.4's "A run that is set aside" too | stats (T2.9b r9 N2) | D-0389, D-0426 |
| v1.11.0 | 10.4, 10.10 (T3.6, T6.2), 11.1 | `ppo` is not frozen before its ten checkpoints repeat their actions; what may be changed for that, in which order, and without a look at a score; after a failure a larger test; `ppo-ref` is tested before its first episode in `shift-v1` and before it is frozen | rl (events 3570, 3614; T2.9c r1, r2, r4); T2.9b's round 4 | D-0428, D-0512, D-0520 |
| v1.11.0 | 8.9 | "mean order quantity" is units a SKU-day and units an order, side by side; a family changes neither if none of the three figures moves | stats (event 4510) | D-0495 |
| v1.11.0 | 10.1 | the pilot's attempts 1 to 5 are `tune` runs, as 4.2 has it for every attempt | stats (event 3496, D21) | D-0426 |
| v1.11.0 | 7.5 (S9) | none of the four costs doubles; each stands at the top of its range | or (event 3547) | D-0426 |
| v1.11.0 | 4.2, 10.10 (T6.0), 11.1 | a fault of the lab's own, outside what an attempt may change, makes no attempt a crash: the attempt is run again before its loop goes on, once prof-rl has reviewed the decision that shows the fault; what then stands of a model's answers and of the scores on file, and what holds if the fault is found late | lead (event 4184); rl (T2.9c r1) | D-0452, D-0505 |
| v1.11.0 | 4.3, 10.10 (T3.5), 11.1 | a training of `ppo`'s pilot is run again after a fault of the lab's own too; if attempt 0 crashes for any of its three seeds, the pilot is made once more with the first version that all three can train, and `E`, its doubling and the training term come from there; the loops of `pto` and of `heuristic` from attempt 6 on wait until it is read | rl, stats (T2.9c r1, r2) | D-0505, D-0513 |
| v1.11.0 | 9.7, 9.8, 10.10 (T2.7, T4.8, T6.0), 11.1; env_spec 14.2 | no model is told a figure from which an episode's length follows by accident: means per day, bands and two decimals; the instruction does not say how long the tail is; the policy files, and all six playbooks of the practice arm, are read for a probe of any form at their freeze; a kept policy file that does what 4.7 forbids is a deviation | rl (events 4232, 4280, 4393; T2.9c r1) | D-0465, D-0483, D-0508 |
| v1.11.0 | 9.8, 11.1 | what a complete policy file is: the one closed block of a reply, or a reply without a block that is Python and defines `make` | rl (event 4232) | D-0466 |
| v1.11.0 | 9.4 | a load of the policy file that failed is none of the two ends of its process | rl (event 4232) | D-0467 |
| v1.11.0 | 9.4 | `SystemExit` and its like, raised by a policy on a day, are an end of its process and no error of that day alone | rl (event 4232) | D-0467 |
| v1.11.0 | 9.7, 9.8, 10.10 (T4.5) | after a reply that was no complete file the model is told which of four things it was, with the form asked for; the time limit, the limit on output and the reasoning setting are fixed before iteration 0 for the call of 9.8, and before the first practice episode for the reflection's call | rl (event 4232; T2.9c r1, r2) | D-0468, D-0508, D-0513 |
| v1.11.0 | 9.8 | the model is told the mean NS and the NS per world of a refused attempt too, if it was scored; which opening that leaves | rl (events 4232, 4280) | D-0468 |
| v1.11.0 | 8.6, 10.10, 11.1, 13.1, 13.2, 13.5 | where most elasticities are assumed: a sentence in the abstract with its direction, the elasticity-down levels beside H2's result with what they do not show and what the signs of their points let us say of the lead, a reading note for RQ3, "calibrated" only with the number of SKUs, and the limitation on price sensitivity with its reasons. Written after the source counts were known (D-0469) and before any arm had a score | advisor, stats (events 4334, 4335, 4339, 4488; T2.9c r1, r2) | D-0479, D-0492, D-0510, D-0513 |
| v1.11.0 | 4.2, 6, 10.10, 12 | a classical arm with a random fit gets no extra term in its threshold, because the scored fit itself is frozen; two further fits after the freeze, for print only | rl (event 4393); stats (T2.9c r1) | D-0484, D-0509 |
| v1.11.0 | 9.6, 4.2, 4.8, 7.1, 7.2, 7.5, 7.8, 10.1, 10.9, 10.10 (T4.3, T4.4a), 11.1, 13.2, 13.4 | the cost rule is applied a second time once the arms of `llm-v1` are frozen and before the first official run of `tier1-v1`, with each arm at the cost of its frozen version, so the number of pairs of H1, H3 and H5 is that of the second decision; a raise of the cap after a test score, whatever it is for, changes no tested pair and adds no comparison to H3, while a prompted model that it keeps counts in H1 and C5.2; if the cap before it does not pay for 6 pairs, H1 is not tested and not supported, and the abstract says why; after a raise that brought further pairs the abstract also names every model that is ahead on all pairs played; a directional title needs H1's test against every model on the list, on at least six pairs each; the same calculation is a warning before each round of attempts, made by run-operator; the prompted models are tuned in rounds, with one number of attempts for all; what holds if not even 6 pairs fit; T4.3 measures an iteration of `pac` with the settings of its call | aud (event 4413); rl (event 4419; T2.9c r1 to r4); stats (T2.9c r1 to r4); lead (T2.9c r2 to r4) | D-0487, D-0511, D-0513, D-0517, D-0520 |
| v1.11.0 | 9.6 | once a test score has been computed, the API cap is not lowered before the last campaigns of the language models have ended | lead (T2.9c r2) | D-0517 |
| v1.11.0 | 7.1, 10.10 (the campaigns, T6.2) | the training runs of `ppo-ref` belong to `train-v1`, with a version for each family-direction and level, and the arm is frozen before its first episode in `shift-v1` | rl (T2.9c r3) | D-0518 |
| v1.11.0 | header, this changelog | the version, the header's entry and the pointers to it | | D-0426 |

## 0. Notation

| Symbol | Meaning |
|---|---|
| `a`, `w`, `s`, `k` | arm, world, evaluation seed, training seed (PPO and other trained arms only) |
| pair `(w,s)` | a world and an evaluation seed. Every arm faces the same demand shocks on a pair (env_spec sections 5 and 13) |
| `J(a,w,s)` | episode profit: field `profit` of the episode record (section 5.1). For PPO, `J(ppo,k,w,s)` |
| `D(w,s)` | `J(oracle,w,s) - J(naive,w,s)`, the normalising gap |
| `NS(a,w,s)` | `(J(a,w,s) - J(naive,w,s)) / D(w,s)`. Not clipped. Undefined when `D(w,s) <= 0` (section 5.4) |
| `P` | a set of pairs. `P_test`: the 12 test worlds in the free regime (7.5, S8) with seeds 0 to 9 (120 pairs). `P_LLM`: the language-model subset (section 6, cut by 9.6). `P_shift(f,m)`: the 12 test worlds moved to level `m` of family `f`, with the shift seeds (section 8.7) |
| `NS̄(a,p)` | the arm's score on pair `p`. For PPO and other trained arms, the mean over their training seeds of `NS(a,k,w,s)`; for every other arm, `NS(a,w,s)` |
| `d_p(a,b)` | the paired difference `NS̄(a,p) - NS̄(b,p)` |
| `Δ̄(a,b;P)` | the mean of `d_p(a,b)` over the pairs in `P`. **The confirmatory statistic** (7.2) |
| `IQM(a;P)` | `scipy.stats.trim_mean(x, 0.25)`, where `x` holds `NS̄(a,p)` for every pair in `P`. The per-arm summary; descriptive (7.3) |
| `α` | the one-sided error rate of a confirmatory test: 0.025 divided by the number of comparisons `k` in its family (7.5) |
| interval at `α` | the two-sided `1 - 2α` interval obtained by inverting the confirmatory test (7.2) |
| `δ` | 0.05 NS units, the smallest difference of interest (section 7.6) |
| `d°_{p,j}`, `A°_j`, `γ°_p` | the shift curve's paired difference, mean and slope on the nominal scale: the profit difference at level `j` divided by the same base pair's `D` at level 0 (8.4). `d_{p,j}`, `A_j` and `γ_p` are the same on the level's own scale |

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
only makes support harder, so it leaves error control unchanged. 7.1's condition for an arm's own
errors is a second gate of this kind.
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
- **Comparisons.** `Δ̄(ppo, llm-X; P_LLM)` for every prompted arm `llm-X` on 7.5's list (two or three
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
  what is matched and what is not, and the paper prints that table next to H1, with 4.8's list of what
  the frozen prompts withhold.
- Novelty: that prompted LLMs fall short of rules in store simulators is established (related_work,
  RQ1). H1 is new only as part of the three-way comparison.

### H3 (confirmatory; RQ2 as PLAN.md words it, reported as a replication): practice and policy-as-code

- **Claim.** This practice arm (one frozen playbook) and these policy-as-code arms (one frozen policy
  file each) close more of the gap than the same model prompted day by day.
- **Comparisons**, all on `P_LLM`: `Δ̄(llm-A-practice, llm-A)`, `Δ̄(pac-A, llm-A)`, and
  `Δ̄(pac-B, llm-B)` if pac-B is on 7.5's list. `k` = the number of these on the list (2 or 3); `α = 0.025/k`.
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
  - For each family-direction, the sign-flip test of 7.2 is applied to the per-pair slopes on two
    scales (8.4): `γ_p`, where each level is divided by its own `D`, and `γ°_p`, where every level is
    divided by the same pair's `D` without shift. Each test runs in both directions at
    `α = 0.025/9`.
  - If the lower test rejects **on both scales**, **"the trained policies' advantage over the tuned
    heuristic declines as `<family>` moves `<direction>`"**. If the upper test rejects on both
    scales, **"...rises"**. Otherwise neither word is used. If no test rejects on either scale, no
    change was established. In every other case one scale alone established a change, or the two
    established opposite changes, and 8.6 fixes the sentence.
  - **Why both** (D-0349). A shift moves `D` itself. The level's own scale reads a collapse of
    `naive` as a decline of our advantage. The nominal scale reads a larger or smaller store as a
    rise or a decline. Each guards against the other's fault.
  - H4a needs no nominal advantage, so it gives RQ3's first half, "how each arm's advantage changes",
    a confirmatory answer even when H2 fails or is not distinguished.
  - The "declines" side of H4a is the same pair of tests as H4's condition 2 below. H4a adds only the
    "rises" side. Across the 9 family-directions, the rate of any false directional slope claim is at
    most 0.025 in each direction. Asking two tests to reject together cannot raise it (8.4).
- **H4b: the break-even.** The rest of this section is RQ3's second half, conditional on a nominal
  advantage. "H4" without a letter means H4b where the two differ.
- **What support means.** H4 is supported for a family-direction when the advantage existed at a
  practical size, declined, and **fell below `δ`** by the outermost level. That is the testable
  meaning of "the advantage has gone". It is **not** a claim that the advantage reached zero. That is
  read from the curve, a description (category B, 8.5). The paper never words H4's support as "reached
  zero" (prof-stats N-M3).
- **Supported for `(f,d)`** if all three hold:
  1. **the advantage exists without shift, at a practical size:** H2 supports `ppo` against
     `heuristic` (C2.1), and C2.1's estimate `Δ̄` is at least `δ`. If `ppo` lost an episode of C2.1's
     planned pairs to a programming error, the estimate has to be at least `δ` twice: as it is, and
     with every such episode scored as 7.1's condition for an arm's own errors says. This is the only
     nominal test; H4 has no second one (8.4). If a block has more than one closing note, 10.3 holds
     too, and 10.4 if `ppo` lost an episode to a removed file;
  2. **it declines:** the one-sided test that the per-pair slope is negative (8.4) rejects at `α` on
     both scales;
  3. **it has fallen below the smallest difference of interest by the outermost level:** the
     one-sided tests that `A_J < δ` and that `A°_J < δ` (8.4) both reject at `α`.

  Conditions 1 to 3 are five tests in an intersection-union block for each family-direction, so no
  adjustment is made inside it. The `k = 9` adjustment covers the nine family-directions. Condition 1
  needs no second scale, because the two are the same without shift.
- **If C2.1 is supported but either estimate of condition 1 is below `δ`,** H4 cannot be supported for
  any family-direction: an advantage that was never of practical size cannot "fall below" it. The paper
  prints 8.6's sentence for the case, and reports the curves and categories descriptively.
- **Counts against**, for a family-direction:
  - condition 1 fails: no advantage of practical size at zero shift, so H4's question does not arise;
    categories R or U apply where C2.1 is not supported (8.5);
  - condition 2 fails: the advantage was not shown to decline on both scales;
  - condition 3 fails: the advantage was not shown to fall below `δ` within the range on both scales.
    This is category N if the curve stays above zero, reported with the sentence fixed in 8.6.
- **Locations are descriptive.** Where the point-estimate curve crosses zero (category B, 8.5) is an
  estimate with an interval. It is never a condition for support.
- **The size of the reference gap does not act one way.** A larger `D` makes condition 1 harder and
  condition 3 easier (5.4, D-0351). S5 repeats H4 with `NS_h`, whose gap is larger, and H4's slope
  tests on two profit scales without `naive`.
- **Summary.** The paper reports how many of the family-directions that ran, of nine planned, are
  supported, and how many fall in each category. It makes no claim that "H4 holds overall" beyond those
  counts.
- **Prior.** In pricing and inventory, a policy built on a moderately wrong model often loses little.
  The nearest retail precedent tested two levels per family and found no break-even (related_work,
  RQ3 section and sec. 5, item 4). "No break-even within the pre-registered range" is therefore a
  likely and acceptable outcome. Its wording is fixed in 8.6.
- **The lead-time direction is shaped by the training design; its sign is not known before data, and
  it stays confirmatory** (D-0153, D-0258; prof-rl G1 r5, T1.11 r1).
  - Every book and true lead time in training is 1 day, so no order is outstanding at any training
    observation (env_spec L20).
  - The trained policies hold the `pipeline` inputs at their fixed, empty value (4.3), so they
    cannot have learned to count stock on order. H* counts it by formula (4.10). Their action decoder
    counts it by formula too (D-0258), so neither arm re-orders stock already on its way. Both arms'
    order targets are for a lead time of 1 day: H*'s from the book value (4.10), the trained arm's from
    training. Which target loses more at a longer lead time is not known.
  - Two things are one-sided, and neither has a known sign or size (D-0271). The trained target is the
    output of a network, which at a longer lead time reads shelf states that in training never went
    with stock on order, while H*'s target is a formula. And the trained target is a share of a
    capacity of 21 days' sales, so for a non-perishable it can hold more cover than H*'s target.
  - A change of the advantage along lead time, in either direction, may therefore partly reflect how
    the two targets were set, and the paper says so beside the result.
  - T3.6's record of the frozen configuration says what the decoder reads, and whether the fixed feature
    map builds an inventory position from `pipeline`, through which the network would read stock on
    order (4.3, D-0159). If the frozen arm's decoder does not read `pipeline`, this bullet and
    8.6's sentences go back to v1.6.5's wording, in which part of a decline is built in.
  - H4's summary counts are given with and without lead time up (8.6, D-0161).
  - It stays confirmatory because RQ3 asks how wrong the simulator can be before its trained policy
    stops paying, and a simulator with a wrong lead time yields exactly such a policy. H1 is kept
    confirmatory with an expected result on the same ground.
  - 8.6 prints this beside the result.
- **The elasticity directions carry a fixed assumption of H\*, and stay confirmatory** (prof-or T3.1 r2 M1).
  - H* divides each day's sales by the lift its book elasticity gives, and chooses prices with the same value (4.10).
    `s_b` moves the true elasticity and leaves the book value, and H* does not learn the difference.
  - So part of any change in `A_j` along elasticity may be this fixed assumption in H*, and not a trained policy
    adapting well. Which way it leans against `ppo` is not known before data: the trained policies do not observe the
    true elasticity either.
  - On one small configuration with assumed rates and no trained policy (R-20261228-060450-adf509), H*'s estimate for
    fast short-life items ran from about 0.8 of the true rate at `s_b` = 1/3 to about 1.1 at 3. At 3, and at no other
    level, the first version of H*, without the correction, earned more, by 735 an episode (se 127, 10 seeds) of about 28,000. That is a
    gap between two weak policies, not the size of H*'s weakness: at `s_b` = 3 and margin 0.35 the best grid price,
    0.80 of list, earns 2.9 times list's gross profit a day with stock not limiting (R-20261228-060706-0a09df), and
    H* kept fast medium-life items at list on 99.8% of days. So up is the direction in which H* is weaker.
  - 8.6 prints a sentence beside the result.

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
assignment, the hashes and the per-state counts into its run output. They follow from the list of
stores alone, so 3.5 (L3) leaves them open. T2.1 checks the per-state counts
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

1. **Category:** Foods (`cat_id` FOODS). The simulator is a grocery store with perishables, so shelf life and spoilage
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
   Items with equal sales are ranked by `h(sku, item_id)`, ascending.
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

S8's twelve constrained-regime worlds and S9's variant worlds (7.5) are made from the 12 test worlds and
are not in the table.

- **A parameter draw** is one draw from the calibration's stated uncertainty in the
  elasticities and in that store-window's demand levels (env_spec 5.2, steps 4 and 5;
  its L25 says what is not drawn), seeded from the world key as env_spec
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
  - T2.6 gives each shift level a label that places it against the train-world spread. For elasticity
    and demand level, it takes a statistic of each of the level's twelve shifted test worlds. For
    elasticity it is the mean over SKUs of `log|β_i|`. For demand level it is the mean over SKUs of
    `α_i + ln(1 + s_D)`, plus `ln(1 - π_i)` under the zero-inflated form, each at the world's own
    values, its draw included. It counts how many of the twelve lie in the closed range of the same
    statistic over the 36 train worlds. The label is "inside" at twelve, "outside" at none, and
    otherwise "inside for `<k>` of 12 test worlds". The count at zero shift is always printed beside
    it, because test worlds can lie outside that range without any shift. A location `s` between two
    levels gets the count at `s` itself.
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
    (P22). **Item-store quantities of test worlds** (list price, level, trend, seasonal, weekday, event
    and SNAP effects, dispersion, zero share), and the department term `rho_g` of env_spec 5.1 fitted
    on the test stores only, may be estimated from test stores' own data up to day `T`. They are used
    only to build test and shift worlds. Any pooling inside such a fit stays within the test stores.
    **No test-store data enters a chain-wide quantity or a train or dev parameter.** The consequence
    for what "held out" means is stated in 11.2.
  - L3. No training run, tuning loop, prompt, practice episode or policy file reads test-store data,
    test-window data, or a test-world or shift-world configuration.
    - **L3 binds people and agents too.** The spread labels and every other number that T2.4 or T2.6
      takes from a test store stay closed. This covers the test stores' parameter file, every sealed
      world file, the sealed record, the secret part of the world key and every key of a test world
      (env_spec 13), the counts by test store that env_spec 5.1 and 5.3 ask for, and the rows of the
      raw sales and price files that belong to a test store or are dated after the last dev day.
      - Only programs read them: the fitting code of T2.4, the generator, the checks of T2.6, the
        loader in official runs, the frozen analysis code, programs that only copy or hash them,
        programs that leave out these rows of a raw file before they compute anything, and audits that
        print nothing but names, hashes and whether two things match.
      - No person or agent opens them, prints a number from them, or works out a key, a draw or the
        shocks of a test world (env_spec 13), until every arm that is to play a test or shift world is
        frozen or dropped by a decision and every block whose results use the number is closed (10.3).
        A block uses every number of the test stores whose worlds it plays; the spread labels are used
        by blocks 4 and 5 only, and the secret part by every block. If an arm is reopened (4.5, 10.6)
        or a block is cut (10.9) after such a number was opened, the decision names the number and who
        had seen it.
      - The open files and the logs name a test store by its ID, its windows and its files' hashes
        only. Of a check on a sealed world, or on the test stores' fit, they say only whether it
        passed and, if not, which world or fit, which field and which rule.
      - If a fault can be found only by opening one, a decision says so first. calibration-analyst or
        run-operator, who tune no arm, opens what is needed, and that is a deviation (12). The report
        on the fault gives no number from the file.
      - The outputs of official runs, and what the frozen analysis code prints from them, are not
        covered here: 10.2 and 10.3 say who may open them and when.
      - Nothing blocks a breach. At each arm's freeze the integrity-auditor searches every session log
        since the secret part was drawn (env_spec 13): the lead's, every subagent's and the arm
        author's. The search looks for the paths of these files. The run records of the draw, of T2.4
        and of T2.6 list them, and so does the `test-worlds` freeze. It also looks for any command
        that works out a key, a draw or the shocks of a test or shift world, or that draws a secret
        part other than by the script of env_spec 13, outside official runs and the registered runs of
        T2.4, T2.6 and the second agent (10.10).
      - The session logs are kept until every block is closed (10.3), and the integrity-auditor
        searches them again, in the same way, before each block's closing note. Hari states, in the
        note with which he signs G8, that he opened none of these files, and worked out no key, draw
        or shocks of a test world, before this rule allowed it. A breach is a deviation, and the paper
        calls this a rule of conduct.
  - L4. The reserve store is not used at all (3.6).
- **The split test (T2.6)** is a unit test over the world configurations and the calibration run's
  recorded inputs. It asserts that:
  1. test and shift worlds share no store-window and no parameter draw with train and dev worlds;
  2. the dev window and every train window are disjoint, and every window keeps the gaps of 3.3;
  3. the reserve store appears in no world and in no calibration input;
  4. every train and dev parameter, and every chain-wide quantity (P19, P20 and P22 included), was
     fitted only on train-and-dev stores' rows dated on or before the last dev day (L1, L2), and P19,
     P20 and P22 only on such rows dated on or before the last day of the last train window;
  5. the SKU rule (3.4) read no sales row of a test store or of the reserve store;
  6. no draw lies outside the spread rule's limits.

  Test and shift configurations are sealed as soon as T2.6 has written them (10.10).
- **Writing the worlds.** Every writing of the worlds is a registered run from committed code. Each
  one after the first complete set is made with the same secret part and so the same keys. It needs a
  decision, made before it, that gives its reason and uses no number of a test store, except what a
  refusal (env_spec 14.7) or an opening under L3 has shown. **Hari approves that decision before the
  run (12), unless it states that no test, shift, variant or constrained-regime world can change.** If
  it states so and the sha256 of any of those files differs afterwards, the new set is not used until
  he has approved it. What he is given names the fields that change and why, and no number of a test
  store. If a world is refused before a complete set exists, a repair that makes the code do what
  env_spec and this protocol say needs a decision that prof-stats and prof-or review; a change of a
  rule or a value needs Hari's approval. The paper gives the number of writings, those that ended in a
  refusal included, and the reason for each. The second agent's runs (10.10, T2.6), which must give
  the same hashes, are not counted. After G2 has passed there is no writing, except under 10.6, and
  Hari approves that one by the same rule. A new secret part would be a new set of test worlds. None
  is drawn after the first complete set exists.

### 3.6 The reserve store

The reserve store's data are not fitted, plotted, summarised or used in any run before G7. After G7, a
reviewer-requested check may use it only through a decision that Hari approves, and every result from
it is labelled post hoc.

## 4. Arms, budgets, seeds and world lists

### 4.1 The arms

The table gives every arm's tuning budget, training or inner budget, campaign, pairs and the number of
test episodes. Campaign names are fixed: `tier1-v1`, `llm-v1` and `shift-v1`, plus `sft-v1` for the
stretch tier. For official runs outside the test and shift worlds, 7.1 has four more names and rules
of their own.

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
The harness counts campaigns and not runs, for each arm and for the test and the shift worlds apart
(`tools/harness.py`, the official-run check and check C14). A further campaign of an arm on the same
worlds needs a decision that names the arm. A retry and `shift-v1` are therefore within the
one-campaign rule.

- **"One official evaluation per arm"** (PLAN.md section 4) means one pre-registered campaign per arm
  and world family. Inside `tier1-v1` an arm has its free-regime runs, its S8 constrained-regime runs,
  and any 10.4 retries. The paper states the runs per arm (prof-rl G1 minor).
- **What tells a retry from a second look** is the uniqueness key of 7.1 (prof-rl G1 M3).

**The seal on test, shift and variant worlds** (prof-rl r2, prof-rl G1 B1; Q-023). The harness refuses
`--worlds test` and `--worlds shift` to every run that is neither official nor an analysis, and asks
an official run there for G2, the arm's freeze and a campaign. C14 reports any run that the ledger
holds against this rule. Variant worlds are declared as `shift` (D-0082). Two things it does not do:

- It reads the family that a run declares, and not the files that the run loads. So an official run
  that declares another family, or none, is not counted on these worlds.
- It lets an analysis run declare them. That opens none of them, because the loader serves them to
  official runs only.

So three controls hold the seal beside the harness, and the paper reports the third:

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
   freeze, made at T2.6 (10.10), so check C6 fails if any of them changes.
3. **A named audit.** The integrity-auditor lists from the ledger and the run folders:
   - every run with `worlds = shift` whose kind is not `official`;
   - every non-official run whose configuration hash matches a sealed test, shift or variant
     configuration;
   - **every run, of any kind, whose episode records show a `declared_worlds` that does not match
     the `world_family` loaded, as env_spec 14.7 defines a match** (prof-rl G1 B1; env_spec 14.3
     carries both fields);
   - every run whose episode records carry a shift factor on a train or dev base, other than
     `ppo-ref`'s training and the bite check of 8.9 (8.8);
   - every forbidden name or value in what the runner recorded as given to an arm's process in a
     scored episode, or in its parent's command line (env_spec 14.5; D-0309);
   - at each arm's freeze, every world key and every use of `SeedSequence` in the arm's files. The
     keys of train and dev worlds stand in files that programs may load (env_spec 13; D-0309);
   - every run that built an arm view with `train=True` on a small configuration (env_spec 14.5,
     14.6) whose parameters are copied from a dev, test, shift or variant world, found by comparing
     its configuration with theirs (prof-rl G1 r5 minor). 4.3's "train worlds only" forbids it, and
     the view's own refusal does not catch it;
   - at each arm's freeze, from every session log since the secret part of the world key was drawn
     (env_spec 13): every opening of a file that 3.5 (L3) keeps closed, every opening by that arm's
     author of a file that 4.8 keeps closed, or command of that author's that shows what such a file
     holds, and every command that works out a key, a draw or the shocks of a test or shift world, or
     that draws a secret part other than by the script of env_spec 13, outside official runs and the
     registered runs of T2.4, T2.6 and the second agent (10.10).

   The audit runs at each `./h freeze add arm:*`, before T3.7, before T6.1, before each block's
   closing note (10.3), and again before G6.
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
- **What is on file first.** No attempt is judged before `naive`, `oracle` and `hindsight` have an
  episode on every pair of the evaluator, and this is checked before attempt 0 is played. If a decision
  under 4.5 records that `hindsight` cannot be repaired, its episodes are not asked for and the stops
  that read its bound (below) fall away, for every arm alike, and the paper says so. If the fallback
  of 5.4 is in force, the bound takes the place of `oracle` in `D` here too, and no episode of
  `oracle` is asked for.
- **The keep rule** compares attempt `i` with the version currently kept, on the evaluator's own
  pairs. Let `d_e` be the paired difference in NS on evaluator episode `e`, and `m_i` the mean of the
  `d_e`. Attempt `i` is kept if and only if `m_i > c` and it also gains before the tail (below the
  table). Here `c` is the noise threshold for that arm:

  | Arm | `c` | Why |
  |---|---|---|
  | `heuristic`, `pto`, `pac` | `2 · sd(d_e) / √30`, from the attempt's own 30 paired differences | the comparison is paired on the same shocks. What can mislead is an improvement specific to these 30 episodes, and its standard error is on exactly this scale |
  | `ppo` | `2 · sqrt( sd(d_e)² / 30 + 2 σ̂²_train )`, where `σ̂²_train` is the sample variance of the three pilot seeds' dev scores (T3.5) | two training runs differ by training noise even with the same seed and a small change; `2σ²_train` is the variance of that difference |
  | `llm-*` prompts | 0 | 9.5 |

  Every standard deviation divides by `n - 1`. Pairs with `D` at or below 0 are listed and left out,
  and 30 becomes the number of pairs left, in both rows that have it.

  **An attempt must also gain before the tail** (4.7). Let `e_e` be the paired difference in profit
  summed over the days before the tail (`profit_before_tail`, 5.1), divided by the same pair's `D`,
  on the same pairs as the `d_e`. Attempt `i` is kept only if `m_i > c` and the mean of the `e_e` is
  above 0. This holds for every arm of the table, the prompts of 9.5 included. The guard of 9.5 does
  not use it. The budgets table gives, for each arm, the number of attempts that only this second
  condition refused, and for each of them `m_i` and the mean of the `e_e`.

  A classical arm whose inner fitting uses randomness fixes the fitting seed at 0 for every attempt.
  It has no further term: what is frozen is the fit that was scored, by the hash of its fitted
  numbers, and it is not fitted again, while PPO is trained again with new seeds (4.3). If the frozen
  version has a random fit, it is fitted twice more after the freeze, with fitting seeds 1 and 2, and
  the dev scores of the three fits are printed. They decide nothing (D-0484, D-0509).

  This replaces the noise band of the `lab-autoresearch` skill for this experiment. The skill's band
  was the range of three evaluations on different seed sets, which is not on the scale of the paired
  comparison it gates.
- **The full budget is used.** An arm stops before `N` only if 9.6 or 10.4 ends the loop of an arm whose
  attempts call a model, or if:
  1. three attempts in a row crash for the same reason; or
  2. the score looks implausible: a dev score above 1, an improvement of more than 0.25 over the kept
     score in one attempt, or `NS_h` above 0.95 on any dev pair; or
  3. the attempt earned more than the hindsight bound on any dev pair.

  The second case triggers a red-team audit, not a discard. The loop resumes with the remaining
  attempts once the audit closes; a simulator bug found by the audit is handled under 10.6. The third
  case is a validity failure, and the loop resumes once 4.5 has closed it. The stop on `NS_h` is
  looked for on every pair of the evaluator on which the bound is above the profit of `naive`, also
  where `D` is 0 or less, and the third case on every pair.
- A crash counts as an attempt. Unused attempts are reported. If attempt 0 is a crash, 9.8's rule for a
  loop without a scored file holds for every arm: the first attempt that is scored becomes the kept
  version, whatever its score, and takes attempt 0's place, also in 9.5's guard. For `ppo` the three
  scores behind the training term then come from that version, trained with seeds 0, 1 and 2, before a
  later attempt is judged (4.3).
- **An attempt that is broken off is no crash** (D-0427). This holds for every arm of the table above
  if what broke the attempt off is a failure that 10.4 names, or a budget stop (10.5). The attempt
  keeps its number and waits, however often this happens, and no later attempt of its loop starts
  before it has ended.
  - If its evaluator calls no model, it is run again from the beginning with the same file (for `pac`
    the one on record, unless another model or provider than 9.1's wrote it), after a note in 7.1's
    form. If its evaluator calls a model, it goes on from file, as 10.4 says under "Tuning and
    practice".
  - From the second failure on, a decision gives the cause. It makes the attempt a crash only if the
    attempt is itself the cause: run a third time it fails again, and the version kept so far, run
    right after it on the same machine, does not. While no version is kept, `naive` is run in its
    place. Where a model is called, 10.4 has a test of its own for this.
  - The run that ended ok is the attempt, or, if the attempt is a crash after all, the last run that
    was broken off. The others are none, and neither is that of the kept version or of `naive`. A
    decision names them before the arm is frozen, and the budgets table (13.1) gives their number and
    includes their cost.
  - What 9.4 says of the process of a policy file in the loop of 9.8 stays as it is, and so does what
    T5.1's memo says of a configuration of 4.6 that is cut short.
- **A fault of the lab's own makes no attempt a crash** (D-0452). Such a fault lies in the command that
  started the run, or in any code, setting or file that the run used and that an attempt may not
  change, installed packages included, or in the lab's account with a provider (10.4). An attempt may
  change the arm's one editable file, whose hash is recorded for attempt 0 (below), and at a prompt its
  call parameters too (9.5). A crash that comes from an error there counts, however small the error is.
  The rule holds for every arm of the table above, also if only this attempt meets the fault, for
  instance with a request that the lab's code built wrongly and the provider rejects.
  - Whoever runs the loop records the cause of a crash before the next attempt starts.
  - First a decision names the fault and its repair (for code the commit, and a test that fails before
    it and passes after it). It says when the fault was found, and what had been seen of the attempt's
    scores. prof-rl reviews it. If prof-rl does not agree that the fault is the lab's, the attempt is a
    crash.
  - Then the attempt is run again, under its number and with the same file, before any further attempt
    of its loop starts, and is judged against the version kept by then. Several are run in the order of
    their numbers. A loop that had stopped for such crashes goes on.
  - What a model had answered stands and is played from file (10.4), in each episode up to the first
    day whose prompt the repair changes. From there on the calls are new.
  - The decision also says whether the repair can change a score or a verdict that is on file, for any
    arm. If it can, the attempts behind it are stale, and 10.6 says what follows. The same holds for a
    fault of the lab's own that ended no run. One in the simulator falls under 10.6 as before, and one
    in a reference arm under 4.5.
  - A fault that is found late is treated in the same way, until the version that the loop ended with
    goes into the guard of 9.5, into the training of `ppo`'s final seeds (4.3) or into the freeze. After
    that the attempt stays a crash, and the paper says so. Before that the integrity-auditor reads the
    cause of every crash of the loop, so that every arm is searched alike.
  - The run that the fault ended is no attempt. The decision says so, and the budgets table (13.1)
    gives the number of such runs and includes their cost.
  - The same holds for an episode of 9.5's guard, a practice episode and a call of 9.7 or 9.8. For
    official runs 7.1, 9.4 and 10.4 stay as they are.
- For `heuristic`, attempts 1 to 5 run in the Phase 2 pilot (10.1). They count towards its 30, and
  its loop in T3.6 continues from attempt 6.
- A tuning attempt may change only the arm's editable file. It never changes the evaluator, the world
  sets, `E` or the keep rule.
- **Attempt 0 is fixed by hash** (prof-rl G1 r2 B3, D-0095).
  - For every arm, the attempt-0 file is committed, and its SHA-256 recorded in a decision, before
    that arm's first dev-world run that writes a score. For `heuristic` that run is in the pilot
    (T3.3a), and for `ppo` it is T3.5's pilot (4.3).
  - Every dev-world run of attempt 0 records that hash.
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
  - **It runs once.** A training of it is run again only if an infrastructure failure under 10.4 broke
    it off, with its prior ledger note, or if a fault of the lab's own ended it, under 4.2's rule; both
    with the same file and seed. A poor or puzzling curve is never a reason. The one other repeat is an
    official run that the decision of 7.1 lists for a printed figure. It chooses nothing: `E`, its
    doubling and the training-noise term of 4.2 stay those of the first runs.
  - **If attempt 0 is a crash** (D-0505), the pilot is made once more, as here, with the first later version
    of the file that can be trained and scored with all three seeds. `E`, its doubling and `σ̂²_train`
    then come from there, and that `E` holds for every arm from then on (Parity, below). If only some of
    the three seeds crash, attempt 0 is a crash, and so is a later version in its place. The crashed
    versions count towards the 30, each as one attempt, and no attempt is judged before that pilot is
    read. No attempt of `pto`, and none of `heuristic` from 6 on, starts before that pilot is read. Nor
    does one start before attempt 0 of `ppo` has its score (below) or is a crash, since only then is it
    known whether that pilot is needed (D-0513).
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
    their worlds carry no shift and no S9 variant. Every use of the term in this protocol and in
    env_spec means this (prof-or G1 r8 n3, prof-stats G1 r8 m2).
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
    see a held input move. The hold acts on network inputs only. The action decoder, a fixed
    formula with no learned weights, reads the observation as the arm view gives it; under the
    registered layout its inventory position is on hand plus the true pipeline (D-0258). T3.4 and T3.6
    record what the decoder reads. The feature map runs on the unheld observation. Only its outputs in `C`
    are held: `pipeline` passed through, or a feature built only from fixed fields, such as total
    stock on order. A feature that also reads an unheld field, such as an inventory position, is not
    held (prof-rl, prof-stats G1 r7 minors; prof-or G1 r8 n1).
  - **Why.** An input that is constant in training gives its first-layer weights no gradient, and a
    normaliser's statistics no spread. When it then moves, its effect on the action is set by the
    initialisation, a normaliser's epsilon or its clip, not by training. No dev score can show this.
    Held at its fixed value, it has no effect. `C` holds only what the design fixes, so it is the same
    for every seed, and it never hides stock or a price on any unshifted, unvaried world. At the
    lead-time levels it does hide the stock on order from the network, by design (below; prof-advisor
    G1 r7 m1), but not from the action decoder (D-0258).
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
        10.6, which applies in full: every official run is redone, the tuning attempts made under the
        faulty version are stale, and every affected arm's loop restarts unless 10.6's reviewed decision
        says otherwise. The paper reports: "In `<n>`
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
        saw. The difference between the two shares can have either sign. It mixes the change of store,
        window and draw, the selection named in the next bullet, evaluation noise and, at a shift
        level, the shift. The paper does not apportion it (D-0364; prof-advisor G1 r11). No threshold
        is set. The paper prints both shares with the per-seed range, and draws no conclusion beyond
        that.
      - **The dev share may differ from a fresh window's.** The dev pairs are the ones tuning selected
        on (prof-or G1 r10). Tuning selected on NS, not on clipping, so the direction is not known and
        the paper claims none (D-0364; prof-stats G1 r11).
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
  - **What it means for the results.** The trained policies' network meets such a shift only through
    its effect on inputs that are not held. At the lead-time levels the action decoder also counts the
    stock on order (D-0258). 8.6 says so beside every affected result. `ppo-ref` (8.8)
    trains with the input varying, so its transfer gap shows what that would have given.
  - **Part of the arm** (prof-rl G1 r8 minor). The hold, the structural-scale substitution, the
    normaliser and the action decoder are part of the frozen arm. The paper's method section describes `ppo` as the network
    behind them, never as the bare network.
- **The library cross-check of T3.4** (prof-rl G1 M4). Its agreement rule is fixed now, before T3.4
  starts:
  - **The library:** Stable-Baselines3 PPO. It is not yet a dependency: T3.4 adds and pins it in
    `uv.lock` before the check, and records the version in T3.4's run.
  - **The reduced environment:** an env_spec 14.6 small configuration shaped like a train world, with
    5 SKUs and 60-day episodes. No train world existed when T3.4 ran, so it was one constructed
    configuration at the sealed observation shapes, t34-reduced-1 (D-0218, D-0262).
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
    replaces the prehistory's demand (section 8), up to the opening limit of Q_max cases (D-0361);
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
- **What `oracle` plays on each SKU** (D-0288, D-0295, D-0355). SKUs are independent, so it plans them
  one by one. Every plan uses the world's true parameters.
  - `exact`: where the dynamic programme fits a fixed work budget, the planner plays its solution.
  - Elsewhere it plays the best of these kinds of plan:
    - `restricted`: the dynamic programme over orders that keep the inventory position under a cap;
    - `age-blind`: a dynamic programme on total stock, kept under a number of days of mean demand. It
      ignores how old the stock is. Where the lead time is above one day, it also takes the demand
      before today's order lands as certain, at its mean at list price; for a non-perishable that and the
      limit are the main things that separate it from the exact plan;
    - `base-stock`: an order-up-to rule at list price, only where the lead time is above one day. It
      orders up to a fixed number of days of mean demand, chosen from a grid;
    - `age-aware`: for perishables only, an order-up-to rule with expiry-triggered markdowns. It
      orders up to the expected demand of the lead time and one more day, plus a safety factor times
      that demand's standard deviation, and does not count units expected to expire unsold. The price is
      the static price that earns most when stock does not limit and nothing spoils. On a day when units
      close to expiry exceed the demand expected before they expire, it is zero, one or two grid steps
      lower, the same number on every such day.
  - "Best" means the highest mean profit when every candidate is simulated on the same demand paths.
    The paths are drawn from the true model with a fixed seed. They are not the episode's shocks.
  - D-0295 fixes the grids and the constants.
- **The age-aware and base-stock rules are of the same kind as `heuristic` (4.10),** which orders up to a
  level too. So four conditions hold (event 2427, D-0288; prof-or T1.11 r3 for the base-stock rule):
  - **They are defined on their own.** Ledger events 2427, 2432 and 2497 and D-0295 define the age-aware
    rule, and D-0235 and D-0295 the base-stock rule. Their code imports nothing from the heuristic arm,
    and they do not follow later changes to 4.10.
  - **No `θ`, tuning attempt or arm score was read for them, and none will be.** The age-aware rule's
    author had read development profits of two versions of class H* on assumed values, and took the range
    of that rule's safety factor from the range of 4.10's `Δz` (events 2427, 2428). The planner's code is
    written by baseline-engineer, who also writes `heuristic` and `pto`.
  - **The paper says that the reference planner may play such rules,** and gives the share of SKUs and
    of `D` where it does (5.4).
  - **They have no preference.** They are simulated against all the other candidates.
- **The planner is final** (D-0288, D-0295). A large gap, on any world, is reported and does not reopen
  it. Only a validity failure does:
  - a brute-force check fails;
  - a candidate's value, computed exactly, is above the exact optimum by more than 1e-9 of the optimum's
    gain over naive, or its estimated value departs from its exact value by more than 4 of its own
    standard errors;
  - an arm beats the hindsight bound on a pair;
  - a re-plan has no known cause;
  - or the planner cannot run on the calibrated worlds in the time set below.

  The planner is repaired first, and 5.4 is the fallback:
  - **For the first four,** no official run on test or shift worlds starts while the failure is open. If
    a decision before the first such run records that `oracle` cannot be repaired, the fallback of 5.4
    applies, provided that the hindsight bound is sound. The dev scores are then recomputed with the
    bound, and tuning is treated as after a repair (below). If no sound normaliser is left, the choice is
    an amendment (5.4). A fault in `hindsight` or `oracle-list` that cannot be repaired, whenever it is
    found, does not by itself change the normaliser: the figures that need that arm are given as not
    available, with the reason.
  - **For the last,** the question is settled once, before any compared arm plays a dev world. The
    run-operator projects the CPU time of the planner runs in `shift-v1` as 8.7 does, at seeds 0 to 4,
    from the costs measured in T3.3 and in the first runs of T3.3a (10.1). If it exceeds 14 days on the
    recorded machine, the planner may be made faster only in ways that leave every plan the same. If that
    is not enough, the fallback of 5.4 applies.
  - **Once an official run on test or shift worlds exists,** the normaliser does not change. A fault in
    `oracle` or `naive` that cannot be repaired then is stated wherever a score that reads it is reported,
    with raw profit beside it, and `NS_h` where the fault does not touch it (S5).

  A decision that a fault cannot be repaired closes the failure. That decision, and any decision to use the
  fallback, is reviewed by prof-or, prof-rl and prof-stats and approved by Hari. The decision to use the
  fallback also fixes the words of every sentence and every always-reported item that names the reference
  planner, its kinds of plan or the naive-to-oracle gap. It changes words only: every threshold and trigger
  stays. A figure that the fault makes unsound is given as not available, with the reason, and so is a
  trigger that reads it.

  A validity failure is handled under 10.6. Where the fault lies in the code of a reference arm (`naive`,
  `oracle`, `oracle-list` or `hindsight`) and not in the simulator, 10.6 is applied so (D-0355):
  - **The reference arms.** The runs of every reference arm that the fault touches are made again, on dev
    worlds too, and every score that read them is recomputed from the filed profits.
  - **Tuning.** Every decision that read a dev score is worked out again from the filed runs by its own
    rule, and, where that rule compares with a kept version, against the version that was kept at the time:
    the keep rules (4.2, 9.5), the guard on the prompt (9.5), the early stops (4.2), the flatness rule
    (4.3) and the choice of configuration in 4.6, each with its noise terms where it has them. An arm whose
    decisions all come out the same keeps its attempts, and the decision under 10.6 says that the scores
    its author saw were different. For any other arm, and for an arm trained on a score that read the
    faulty runs, the rule of 10.6 on tuning attempts applies, unless the next point does.
  - **Once an official run on test or shift worlds exists,** no loop of an arm already frozen restarts, and
    no frozen arm changes. The paper lists every decision that would have come out differently, and prints
    beside every comparison with such an arm: "`<arm>` was tuned with scores from a reference arm later
    found faulty (`<decision>`). With the repaired scores, `<n>` of its `<N>` tuning decisions come out
    differently, so it may be weaker than the version those scores would have kept." Beside a comparison
    of `ppo` with such an arm, it adds: "That would favour the trained policies." For an arm trained on
    such a score, the second sentence reads: "It was not trained again." `<N>` is the number of keep
    decisions that read a dev score, plus one each for the guard, the flatness rule and the choice in 4.6
    where the arm has them; an early stop is counted, in both numbers, only if it comes out differently.
  - **Official runs of the other arms** are made again, from the same frozen files. For an arm that calls no
    model, every record must match the earlier one as 10.8 asks. For an arm that calls a model the new
    episodes are a second draw: they enter the analysis, and the earlier ones, scored with the repaired
    reference arms, are printed beside them. An episode that cannot be made again is missing (7.1); the
    earlier score never stands in for it. A model whose new episodes are incomplete stays one of the models
    that H1 must hold against; if its test cannot be made or does not reject, H1 is not supported against
    it. The same holds for C5.2 of H5, and for each comparison of H3, whose `k` stays as it was.
    Where the new episodes of a model are incomplete and its earlier ones, scored with the repaired
    reference arms, put it ahead of `ppo` under H1, it still counts as ahead for 13.4.

    If, before the first official run on test or shift worlds, Hari has approved a harness that can tell
    these runs from stale ones, they stay and are not made again.
  - **Both versions are printed.** Every confirmatory result is given with the scores before and after the
    repair. The result is the one after it, and the paper says where the two conclusions differ.

  The repair removes the fault and changes nothing else.
- **Evidence of the oracle's quality** (prof-or G1 M3). T3.3 reports, before the oracle becomes the
  normaliser:
  - the optimality gap of `oracle` and of `oracle-list` against exact dynamic programming, on the
    largest single-SKU instances it can solve exactly: short shelf life, short lead time, the full
    `T` = 180, with prices free and with prices at list;
  - the pricing share on those instances computed exactly, next to the planner's own (5.6);
  - the gap between the plan it chose and the exact optimum, by kind of plan, on small instances where
    the work budget is forced down so that other kinds can arise. They bound nothing at full size;
  - on its constructed full-size world, with assumed values, each kind's share of the SKUs and of the
    oracle's gap over `naive`, without shift and at lead time +2, +4 and +6.

  Each report names the kinds of plan it covers; a kind that is never chosen there is named as not
  measured. A gap measured on one kind is never quoted for another.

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
  quality is checked in both price modes (above). Each of the two chooses its own plan for each SKU, so
  the kinds can differ on the same SKU. Under list prices the age-aware rule has the same safety
  factors and no markdown.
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
  One exception, for T3.4's library cross-check only (D-0262): its checkpoint episodes were played in
  the training process, each with a new environment, arm view and frozen policy. The policy is
  feed-forward, with frozen weights and normaliser and a greedy action that draws no random number,
  and an order-invariance test and T2.8's runner gave the same results. Every other run, T3.5's pilot
  and T3.6's attempts included, follows the rule.
- **For each kind of arm:**
  - learned weights are read-only;
  - within-episode state, such as `pto`'s online estimate, a heuristic's counters or policy-as-code
    variables, starts empty each episode;
  - language-model notes start empty (9.3), and no conversation, cached reply or provider-side
    session carries over (D-0015 turns off prompt retention). A retry of the same episode (10.4) is
    no other episode.
- **The check.** The episode runner (`experiments/evaluate.py`) has an order-invariance test, written
  by test-engineer before the runner, test-first:
  - for each arm without model calls, run one dev world's episodes in two different orders;
  - compare each episode's record hash between the two orders. They must match exactly;
  - a static check confirms that the runner starts a new process for each episode.

  The test passing is a precondition of T3.6, T3.7 and T4.7.
- **No end-game.** The episode length and the day index are not observation fields (env_spec 11,
  item 5, D-0046). But the calendar date, and with it the year, is observable (D-0053). Section 3.3
  publishes every window exactly, so on any world the date reveals the days remaining. The dev
  windows matter most: the tuning loops optimise against them, and a keep rule that reads only the
  whole score would keep an end-of-window run-down without anyone having designed it (prof-rl r2).
  Therefore:
  - no arm's design or state may use a count of days since reset to change behaviour near the end;
  - no arm, and no designer, may key behaviour to the calendar dates on which **any** published window
    ends: train, dev or test (3.3). This applies to every arm, `pac` and the language-model arms
    included;
  - **The tail is the last 28 days of an episode** (days 152 to 179, counted from 0): whole weeks,
    and longer than the longest shelf life (21 days, env_spec P36) plus the lead time of one day.
    Both are the ones in the books, which is what an arm can plan on. If a decision changes P36 or
    the default lead time, the tail becomes the smallest number of whole weeks that covers their sum
    and one day more, and never less than 28 days. In a world whose shelf lives are shifted a unit
    can keep longer than the tail. The gate of T2.9 (below), 4.2's second condition and S15 (7.5)
    use worlds without a shift only.
  - **T3.9 runs the checks for every arm.** It compares each arm's actions in the tail of each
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
    lets a small end-game through, and prompt attempts are kept with `c` = 0. The second condition
    of 4.2 refuses an end-game that is kept for its own sake, but not one that comes with a real
    improvement. T4.8 therefore also compares, for each prompted model, the end-of-window behaviour
    of every kept prompt with attempt 0's on the evaluator's dev episodes, and reports any end-game
    the loop kept. T3.9 makes the same comparison, kept version against attempt 0, for every tuned
    arm of tier 1 but `pac-A` and `pac-B`, which are tuned later. For those two T4.8 makes it, with
    the checks on window-end dates.
    - For T3.9's comparison, and T4.8's of `pac-A` and `pac-B`, run-operator plays both versions
      again on the evaluator's pairs, in registered `dev` runs that keep the trajectories and are no
      tuning attempts (4.2). Every row of `episodes.jsonl` must equal the first run's, `run_id`
      apart. No new score is read, and the episodes and store-days are listed apart in the budgets
      table (13.1). A row that differs is reported with its cause.
- **The end-game probe before G2** (T2.9; D-0053, whose wrong-if D-0309 and D-0310 replace). The red
  team's scripted stock-up and run-down policies are run on the dev evaluator's 30 dev episodes as
  well as on train worlds.
  - For each scripted end-game and each probe policy, two paired differences in NS are taken on
    every episode `e`, both divided by the same `D`.
    - `d_e`: the policy with the end-game at the true end, less the same policy without it.
    - `c_e`: `d_e` less the mean gain of the same edit at three pretended ends, days `T - 112`,
      `T - 84` and `T - 56`. The edit is the same code with 68, 96 or 124 as its end day in place of
      `T` = 180. Where the red team's scripts have no such version for an edit or a probe policy,
      T2.9 writes it first, and checks that at the true end it plays exactly as the red team's own,
      if there is one. Each pretended end is an episode of its own, played to day `T`, and after the
      pretended end the policy goes on as it is without the edit. Its gain is taken over the whole
      episode.

    `u` is the smaller of `mean(d_e) + 2 · sd(d_e) / √30` and `mean(c_e) + 2 · sd(c_e) / √30`, with
    `sd` as in 4.2. Pairs with `D` at or below 0 are listed and left out, and 30 becomes the number
    of pairs left. The largest `u` over all end-games and probe policies decides. For each of them
    T2.9 reports both upper ends, the gain at the true end and at each pretended end, the number
    tried, and the verdict of the gate as signed at G1, which fires if `mean(d_e)` exceeds
    `2 · sd(d_e) / √30` (13.1). The probe bounds the end-games that were tried, not the best one
    possible.
  - **Size.** At or below 0.01, a fifth of `δ`, the probe passes. Above that and at or below 0.025,
    half of `δ`, the store stays as it is only by a decision that prof-or, prof-rl and prof-stats
    review, and that gives the sizes. Above 0.025 it is a simulator finding: the terminal valuation
    or the window design changes before G2, by decision, board review and Hari's approval. The two
    limits are not raised after the figures are seen. The change tried first is the one in D-0310.
    If a repeated probe finds more than 0.025 with it as well, no other end value is tried. Hari
    then decides, on the board's advice, whether the store keeps the end value it has today. If it
    does, if he declines the change, or if the store takes the changed end value although the
    repeated probe found more than 0.025 with it, S15 (7.5) is printed in the same sentence as each
    result of H1 and H2, and a result that S15 does not confirm is not called established. S15
    confirms a result if its own classification, by 7.6, holds the same yes. If its test could not
    have rejected, or no pair is left, it does not confirm it. That decision gives the words for
    this, those of 13.2 and 13.4 included, and Hari approves those words before any tuning loop
    starts.
  - **An edit that gains in both places.** What it gains in mid-episode too is better stock control
    and no fault of the end. If it gains more at the true end, only the excess counts. It is listed
    as such, and the gain is no reason to change the store. The control does not allow an arm to use
    such an edit near the end only: the rule against end-games and 4.2's second condition hold as
    they stand. T2.9 names each edit whose upper end at the true end is above 0.01 and whose `u` is
    not. That is no advice to an arm: an author who takes the idea up after an arm's attempt 0 is
    fixed does so in one of its counted attempts (4.2).
  - **Nothing before the tail.** For an edit that begins inside the tail, the gain in profit over
    the days before the tail is exactly 0; anything else is a fault of the script. An edit that
    begins earlier is checked if its `u` is above 0.01: its mean gain over the days before the tail,
    divided by the same pair's `D`, is then not above 0.000001. If it is, the tail is too short and
    becomes the smallest number of whole weeks that passes, and a decision records it. This is
    checked on the edit at the true end only.
  - No tuning loop and no pilot starts before the probe passes, or before the decision, or before a
    repeated probe after a change.
  - **What is played.** The probe policies on dev worlds are fixed rules that are no arm of the
    study. T2.9's brief names them and the scripted end-games before a dev world is played, and none
    of the red team's first set (ledger event 2922, finding 3; listed in event 2942) is dropped, its
    simple base-stock rule included. Its N1 to N3 (ledger event 2942) and the milder stock-up at
    shares 0.3 to 1.0 of N1's level, in steps of 0.1 (ledger event 2971), are in the set, on every
    probe policy and each with its control. The milder stock-up never orders less than the policy
    does, so at 1.0 it is not N1 and counts for itself. Two more are in the set. N4: from day
    `T - 28` on, no order for a non-perishable SKU whose stock on hand and on order covers its own
    mean daily sales (over the days of the visible history that did not sell out, as in N1's code)
    times the days left, both counted as the stock-up counts them. N5: the stock-up, no markdown on
    stock that outlives the episode, no order on the last day, and N4, all together. The red team's
    code is in `tests/redteam/scripts/` (commit 0d6b8d4): the first set in `p3_endgame.py` and
    `p12_close_endgame.py`, N1 to N3 in `p14_endvalue.py`, the milder stock-up in `p14c_mild.py`. An
    end-game added to `heuristic` is probed on 30 train pairs that the script names before it runs,
    since no arm is scored on dev worlds before its attempt 0 is fixed (4.2). Its `u` counts like
    the others. The gains of the other probe policies on train worlds are reported and decide
    nothing.
  - For `D`, run-operator plays `naive` and `oracle` on the same pairs, in runs of their own. They
    are not the first runs of 10.1, which come after T2.12. T2.9 prints gains, and no profit, no `D`
    and no level of a score.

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
| Within-episode memory | its own state, reset each episode, which holds stocked days older than the `H` days the observation shows: up to `w` of them for `heuristic`, all of the episode's for `pto` | none beyond the observation, unless recurrent (4.3); a feed-forward `ppo` cannot use those older days | its own state, reset each episode | notes, at most 2,000 tokens | notes, plus the frozen playbook |

Every keep rule in the table also asks for a gain before the tail (4.2).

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
  shift worlds. So until an arm is frozen, its author opens no world file, neither of T2.6's
  two records and neither of T2.4's parameter files. Programs that the author runs may load
  train and dev worlds as env_spec 14.7 allows, but show the author no true parameter and no
  key of one. "Open" in 10.10 means outside the seal, and not free to that author.
  run-operator or calibration-analyst gives the author T2.6's list of fixed inputs (10.10),
  the event names and the shift levels in a file of their own, without a draw or any fitted
  value. An opening is a deviation (12), and 4.1's audit looks for it. The authors of
  `heuristic` and `pto` build the demand model's form into their code. The authors of
  the language-model prompts, the practice reflection prompt and the policy-as-code instruction may
  therefore state the same form in their prompts, without coefficients. That keeps the language-model
  arms from being the only ones denied knowledge their competitors' designers have. env_spec's rules
  text (14.2) is unchanged; what it may say is the spec's. The prompt is the arm's own design, like
  the heuristic's code.
- **What the prompt withholds is printed beside this table** (D-0249, D-0360). Attempt 0's prompt gives
  the demand model's form in words. It says that an item's true price sensitivity can be higher or
  lower than the chain's estimate, and that there is a limit to how far a price cut can lift demand. It
  does not give five things its designer may know:
  - how far the true sensitivity usually lies from the estimate. `pto`'s attempt 0 has this as a prior;
  - the size of the limit on the lift, 8 (env_spec P25). `pto` and `heuristic` have it in their
    formulas;
  - how large the level, trend, weekday, SNAP, event and season effects usually are. `pto`'s attempt 0
    has a prior spread for each;
  - the limits on the draws of the sensitivity (3.5);
  - the margin band (env_spec P30), which neither `heuristic` nor `pto` uses at attempt 0.

  `ppo` is given none of them as a number, but meets their effects in its training worlds. Every item
  that another arm uses, the first three above all, is expected to favour H1, if anything, by an amount
  that was not measured. T4.4 records, for each frozen prompt, which of the five it still withholds, and
  the paper prints that list.
- **Reported per language-model arm, next to H1:**
  - attempts used and attempts kept;
  - `n_e`;
  - every attempt's dev score, in the form of 13.2, since tuning runs are not official;
  - the cost step reached at T4.3, the one after the last freeze and, after a late raise of the cap, the
    one on whose pairs the tests are made (9.6);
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
triggered by expiring stock (prof-advisor G1 B1; D-0092, as revised by D-0096, D-0097, D-0098, D-0101, D-0102, D-0268 and
D-0273).

**How the class was developed.** It was redesigned twice before any calibrated world existed, D-0261
and then D-0268, on one small configuration with assumed rates. Seven variants, (a) to (g), were
played on it and all are reported (R-20261225-022402-5cefa8, R-20261228-060206-8df500). D-0268 was
written after the first run's profits had been seen. The triggers were two rules on estimates and
dropped days, committed before that run. No further rule is tried on that configuration.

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
H* runs only on worlds with `H >= 7`. Every official world has `H >= 14` (env_spec P04). A small configuration with `H < 7`
(env_spec 14.6) is not used for H*.
`L_i` is the SKU's book `lead_time` and `SL_i` its book `shelf_life`, with 0 meaning non-perishable:

| Quantity | Formula |
|---|---|
| Book lift `Λ_i(m)` | `min(m^(−b̂_i), Λ_max)`, with `m` a price multiplier, `b̂_i = list_price / (list_price − unit_cost)` the size of the book elasticity (env_spec 11) and `Λ_max` = 8 (env_spec P25): demand at `m` over demand at list |
| Estimation days | of the days of the episode so far, the `H` days of prehistory included, the last `w` of those on which the SKU had stock to sell: `soldout_hist` = 0, or sales above 0. They need not be consecutive, and the calendar plays no part. A day that opened with no sellable stock, which env_spec 10 also flags as sold out (D-0100), says nothing about demand and is never used. The arm remembers these days as it observes them, which 4.8 allows (its own state, reset each episode). The prehistory gives `H` of them at day 0 (env_spec 8), so there is always an estimate, however long a later stockout lasts |
| Demand at list on an estimation day | that day's sales divided by `Λ_i` of the multiplier charged (`price_hist`). On a sold-out day demand was at least the sales `x`, so `E[X given X >= x]` takes their place, with `X` Poisson and its mean what yesterday's estimate gives for that day, `ρ̂_i ω_{i,v} Λ_i`. One such step a day; on day 0 the starting estimate is the mean of the sales as they stand. Marked-down days and sold-out days are corrected, not dropped |
| Rate at list `ρ̂_i` | the mean of that over the estimation days, and at least `1/(2H)`, half a sale per history. Without the floor, a SKU with no sale in its window has `S_i` = 0 and is never stocked again once its shelf is empty |
| Demand rate `μ̂_i` | `ρ̂_i · Λ_i(m_base)`, with `m_base` the multiplier at the SKU's base index |
| Spread `σ̂_i` | the sample standard deviation of demand at list on the estimation days, around its weekday means `ρ_i ω_{i,v}` (`ρ_i` is the mean before the floor), times `Λ_i(m_base)`, and at least `√μ̂_i` |
| Weekday factors `ω_{i,v}` | if `θ.weekday` is on, one profile per department (`category`): demand at list of its SKUs on weekday `v`, over what their own means `ρ_i` expect on those same days, both on the estimation days; otherwise 1. Where that is undefined, the department keeps its last defined value within the episode, or 1 if it has none (D-0102) |
| Value of a case `V_i(j; ρ)` | for a perishable: `p m_j E − c n − d c (n − E) − K`, with `E = E[min(n, X)]` and `X` Poisson with mean `ρ · SL_i · Λ_i(m_j)`. `n` is `case_pack`, `p` `list_price`, `c` `unit_cost`, `d` `disposal_rate` and `K` `order_fee`. It is what one case is expected to earn over its shelf life at index `j` |
| Base index | `5 + b`, clipped to the allowed range. For a perishable, the allowed index at or below that with the highest `V_i(j; ρ̂_i)`. It equals `5 + b` whenever a case sells through |
| Case rule | a perishable is ordered only if `V_i` at its base index is above 0. Otherwise the SKU is dropped: it gets no order, and what is on its shelf is sold as usual. A non-perishable has no case rule |
| Second look | a dropped SKU is ordered all the same, by the ordinary rows, on a morning when none of its `H` days of history had stock to sell and some allowed index at or below `5 + b` would pay at twice its estimate, `V_i(j; 2ρ̂_i) > 0`. The look ends by itself when the case arrives, and the days it sells on join the estimation days |
| Critical ratio `CR_i` | from book values, with `g = 1 - unit_cost/list_price`, `r = holding_rate`, `d = disposal_rate` and `π_L = 0`. If `SL_i` = 0, env_spec 7.1's non-perishable form, `g / (g + r(1-g)/365)`. If `SL_i >= 1`, `g / (g + (1-g)(1+d)/SL_i + r(1-g)/365)`: a unit is written off only if it is still unsold after `SL_i` days, so its write-off cost is spread over them. At `SL_i` = 1 it equals 7.1's one-day form up to a holding term of about 5×10⁻⁴, and it rises towards the non-perishable form as `SL_i` grows, as 7.1 says it must |
| Lead-time demand | `μ_L = μ̂_i Σ ω` over the next `L_i + 1` days, and `σ_L = σ̂_i √(L_i + 1)` |
| Reorder point `s_i` | `μ_L + (z(CR_i) + Δz[c]) · σ_L`, with `z` the standard normal quantile. The reorder point carries the lead-time protection, as in any (s,S) policy (prof-or G1 r3 B4; D-0098) |
| Reorder quantity `q_i` | `EOQ_i = √(2 · order_fee · μ̂_i / (holding_rate · unit_cost / 365))`. `q_i = m_Q[non-perishable] · EOQ_i` if `SL_i` = 0, and `m_Q[perishable] · min(EOQ_i, μ̂_i · SL_i)` if `SL_i >= 1`, so that the shelf-life cap applies to perishables only |
| Order-up-to level `S_i` | `s_i + q_i`. For a perishable, `max(s_i, min(s_i + q_i, m_cap · μ̂_i · (L_i + SL_i)))`: the cap applies to `S_i` and never pushes it below `s_i`. `m_Q` = 0 gives `S_i = s_i`, pure base-stock |
| Expiring stock `E_i(k)` | on-hand units with at most `k` days of shelf life left, read from `on_hand` by age |
| Projected outdating `W_i` | for a perishable, `max(0, max over k = 1..min(L_i + 1, SL_i) of (E_i(k) - μ̂_i · k))`: under FIFO, the units due to expire within `k` days that expected demand will not reach. It is an outdating-adjusted inventory position, after the estimated-withdrawal idea of Broekmeulen and van Donselaar (2009). The formula is ours: nobody in the lab has read that paper's formulas (prof-or G1 r2 M5, r3 M8). It removes nothing from the shelf. 0 for non-perishables |
| Order | for a SKU that the case rule or the second look allows; any other gets no order. Inventory position `IP_i` = all `on_hand` units plus all `pipeline` units, and `IP'_i = IP_i - W_i`. If `IP'_i <= s_i` and `IP'_i < S_i`, order `min(ceil((S_i - IP'_i) / case_pack), Q_max)` cases: the fewest that bring `IP'_i` to at least `S_i`, capped at `Q_max` (env_spec 6, P07; D-0097), since an order above it is outside the action space and a failed run (9.4). Otherwise none. Capacity clipping applies as for every arm |
| Markdown threshold `ψ_{i,k}` | `m_ψ · μ̂_i · k`: what is expected to sell within `k` days at the base price |
| Price | the SKU's own base index, as above. For each band `k = 1..3` with `E_i(k) > ψ_{i,k}`, the base index minus `D_k`; a band with `D_k` = 0 marks nothing down. If `IP_i > S_i + m_O · μ̂_i`, the base index minus `D_O`. The lowest index among those triggered is charged, clipped to the SKU's allowed range (env_spec 6) |

`c` is the SKU's shelf-life class: short, medium or non-perishable (env_spec 2). Non-perishables have
no expiry bands; only the overstock trigger can mark them down.

**Constants of the class, never tuned:** `Λ_max` = 8, the floor `1/(2H)`, `H` empty days before a second look and its
factor 2, and the Poisson count, in `V_i` and on sold-out days.

**Worked numbers** (arithmetic on assumed values, run R-20261228-060445-0e421f; `p` = 4, `g` = 0.35, `K` = 0.25,
`n` = 4, `d` = 0, indices 2 to 5 allowed, `x = ρ SL / n`):

- Poisson's `V_i` breaks even at `x` = 0.564. With average demand, `min(n, ρ SL Λ)`, it would break even at 0.343. Under
  env_spec 5.1's negative binomial at size 2 the true break-even is 0.578 at a 21-day life and 0.669 at a 3-day life, so
  average demand would keep ordering SKUs that lose money on every case.
- At the floor with `H` = 28 (`ρ̂` = 1/56), unit cost 3 and `L` = 1, a non-perishable has `s_i` = 0.58 and `S_i` =
  2.66: one case when its shelf is empty, and nothing more. A perishable at the floor does not pass the case rule with a
  case of 4 or more and a shelf life of up to 21 days.
- Where the estimate settles in the long run, if every day opens with the same stock and demand is negative binomial of
  size 2, at 3 or 10 a day: with 15% to 16% of days sold out, 0.69 to 0.75 of the true mean if sold-out days are
  dropped, and 0.92 to 0.93 as above; with 34% sold out, 0.48 to 0.56 against 0.82 to 0.85.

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
measurement: `m_Q` = 1 for both classes and `Δz` = 0, `g` = 0.25, order fee 0.5, holding rate 0.25 and unit
cost 2. The non-perishable's `L` = 3 is a world shifted by `d_L` = +2 from the 1-day default
(env_spec P38).

| SKU | `μ̂`, `σ̂`, `L`, `SL` | `μ_L`, `σ_L` | `s_i` | `q_i` | `S_i` | v1.5.1's `s_i` |
|---|---|---|---|---|---|---|
| non-perishable | 5, 3, 3, 0 | 20, 6.0 | 37.2 (`z` = 2.87) | 60.4 (EOQ) | 97.6 | -23.2 |
| 5-day perishable | 10, √10, 1, 5 | 20, 4.5 | 21.4 (`z` = 0.32) | 50 (`μ̂ · SL`) | 60 (the cap) | -28.6 |

At attempt 0 a perishable has `m_Q` = 0, so the 5-day item's `S_i` is its `s_i`, 21.4.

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
  reported as a property of H* in this store, beside the two kept values of `m_Q`.

**Tuned: the shared parameters `θ`, at most 15 values.** Attempt 0 uses the values in the last column,
fixed now:

| Parameter | Meaning | Range | Attempt 0 |
|---|---|---|---|
| `Δz[c]`, one per class | additive safety-factor offset | -2 to +2 | 0 |
| `m_cap` | perishable cap on `S_i`, in expected sales over lead time plus shelf life | 0.5 to 2 | 1 |
| `m_Q[perishable]`, `m_Q[non-perishable]` | reorder-gap multipliers; 0 is pure base-stock | 0 to 2 each | 0, 1 |
| `D_1 >= D_2 >= D_3` | markdown depth of expiry bands 1 to 3, in grid steps; 0 is no markdown | 0 to 5 | (2, 1, 0) |
| `m_ψ` | markdown threshold multiplier | 0.25 to 4 | 1 |
| `m_O`, `D_O` | overstock trigger, and its depth in grid steps | `m_O` 1 to 30 or off; `D_O` 1 to 3 | off |
| `b` | highest base price, as an offset from list, in grid steps | -2 to +2 | 0 |
| `weekday` | weekday factors on or off | on, off | on |
| `w` | number of estimation days | 14 to `H` | `H` |

The count is 15: `Δz` 3, `m_cap` 1, `m_Q` 2, `D` 3, `m_ψ` 1, `m_O` 1, `D_O` 1, `b` 1, `weekday` 1, `w` 1. The number of bands, `K` in v1.6.5, is no longer a parameter, because three bands with `D_3` = 0 play exactly as two.

**Why attempt 0 gives a perishable no gap.** Its case already holds about two days of sales, and more for a slow SKU
(env_spec P34, P42), and the order fee is 0.25, so the gap can save at most 0.25 a day. In return it fills the shelf to
its cap, where any shortfall in demand spoils.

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
- **The static price is list plus one shared offset `b`, except where a case outlasts its demand** (prof-or G1 r2 M6;
  D-0096, as carried by D-0102; prof-or T3.1 r1 M3; D-0268).
  - Where stock can be matched to demand, list is each SKU's static optimum at the point estimate (env_spec 5.2), and
    the correction for inventory costs is second order, about 0.3% (prof-or G1 m2), far below one grid step.
  - That argument fails where a case holds more than a shelf life of demand, `x < 1`. The rest of the case spoils, so the
    best fixed price is lower. With average demand it is the price that clears the case, `x^g` of list: 0.77 at `x` =
    0.48 and `g` = 0.35, two grid steps below list. The base-index row computes it from observed fields.
  - A SKU's static optimum also moves with its world's elasticity draw, or under an elasticity or unit-cost shift. None
    of these is observable at day 0 (env_spec 11), and finding them needs price experiments, which this class does not
    do.

  So env_spec 5.2's parity sentence changes (16.5). Per SKU, prices still move to any allowed
  lower level through the markdown triggers. That the class cannot capture the elasticity draw's static
  gain is a fourth limit, below.

**Seven limits, stated before any data.**

- **Markdowns are weaker here than in the source.** With FIFO picking and one price per SKU per day
  (env_spec L7), a markdown also discounts fresh units. It helps only by raising total demand. Fadda
  et al.'s 8.8% gain over plain base-stock may therefore not carry over. Tuning may set every `D` to
  0, and the paper reports the kept `θ`.
- **A practitioner might tune per SKU on that SKU's own history.** Here per-SKU values come from
  formulas with shared multipliers. That is the form that transfers to a new store-window, and the
  form 30 attempts can tune. `ppo` is likewise one policy for every store-window, not one per SKU
  (felizardo2025, abstract only, finds item-level tuning beats one global setting; prof-advisor G1
  r2). The paper keeps this parity argument in its baseline paragraph.
- **A sold-out day still reads a little low** (prof-or G1 r2 m6; D-0268). Its demand is filled in from a Poisson count,
  and env_spec 5.1's demand varies more, so the estimate stays below the true rate, and further below the more often the
  shelf runs out. On one small configuration with assumed rates (R-20261228-060206-8df500, not a result about any
  store), short-life SKUs at 1 a day or more were sold out on 21.2% of days and read at 0.921 of their true rate. The
  version that dropped sold-out days (D-0261) read 0.616. `Δz` can offset it.
  - **The spread reads low too** (prof-or T3.1 r2 m1). A filled-in day carries its expected demand and no variation of
    its own, so `σ̂_i` is understated. The effect on orders is small at short lives, where the safety factor is small.
  - **How low the rate reads depends on dispersion, which every run so far assumes** (prof-or T3.1 r2 M2; D-0273). In
    arithmetic on the same configuration's rates, with a shelf that sells out on at most 20% of days, the median SKU at 1
    a day or more reads 0.91 (short life) and 0.92 (medium) at dispersion size 2, 0.75 and 0.72 at 0.5, and 0.54 and
    0.54 at 0.25 (R-20261228-060701-77c4a9). The check is under the case rule below.
- **No learning of a SKU's own price response.** Where a world's elasticity draw moves a SKU's static optimum, H* keeps
  the base index its book values give, giving up a static gain of a few per cent at typical draws. The paper states this beside H2 as a property of the class, not a fault of its
  tuning. The sales correction rests on the same book value: with a true elasticity of size `b`, a day charged at `m` reads `m^(b̂_i − b)` times its
  demand at list, too high after a markdown if the SKU is more price-sensitive than its book value and too low if less.
  - **The size of the static-price gain it gives up is registered** (prof-or G1 r3 M7). In NS units it can exceed `δ`, so part of a C2.1
    difference could be this gain. S13 (7.5) computes it on every test pair from the true
    parameters, through env_spec 14.3's record (D-0100), and prints it beside C2.1 with a fixed sentence.
  - **The size of the error in the correction,** on the same small configuration with elasticities drawn as env_spec 5.2 step 4 draws them, at an
    assumed spread of 0.5 and no department loading (R-20261228-060259-8d9f3d and R-20261228-060711-d00f53, not a result
    about any store). `r` is true over book elasticity. Short-life SKUs at 1 a day or more: −3.0% of true demand on
    average for `r` below 0.833 and +4.2% above 1.2. Slower ones, whose base price sits below list nearly every day:
    −22.3% and +31.5%, and −28.0% to +59.6% at the ends.
  - **What it touches.** While a SKU stays at one price the error cancels in its orders. It does not cancel in the choice
    of base price, the case rule or the second look. A slow perishable that pays only because it is more
    price-sensitive than book is almost never stocked.
  - **Under the elasticity shift** (prof-or T3.1 r2 M1; 8.1). `s_b` moves every true elasticity and no book value, so the
    correction is wrong in the same direction for every SKU. On the same configuration, elasticities at book times
    `s_b`, attempt 0 (R-20261228-060450-adf509, not a result about any store): over the episode's six 30-day blocks,
    short-life SKUs at 1 a day or more read 0.79 to 0.89 of their true rate at `s_b` = 1/3, 0.90 to 0.95 at 1 and 1.08
    to 1.12 at 3. The slower ones, priced below list nearly every day, fall to 0.72 in the last block at 1/3 and rise to
    1.45 at 3. The estimate does not grow without limit at any level: its largest rise from the third block to the
    last is 0.09, for the slow short-life SKUs at 3. For slow SKUs at `s_b` of 1 and below it is still falling when the
    episode ends, by 0.07 to 0.12 over the same blocks, and at 1.442 by 0.04 to 0.09 (the last limit below).
    Short-life write-offs go from 11.1% at 1/3 to 7.4% at 1 and 2.5% at 3, and lost demand from 22.1% to 23.3% and
    38.3%.
  - **At `s_b` = 3 this class earned less than the one it replaces:** 735 less an episode (se 127), of about 28,000, in
    all 10 seeds. At the other five levels and at `s_b` = 1 it earned 3,286 to 7,213 more. **That is
    a gap between two weak policies, not the size of H*'s weakness** (prof-or, ledger event 2213, point 1b). At `s_b` = 3 the best grid price for
    margin 0.35 is 0.80 of list, and with stock not limiting its gross profit a day is 2.9 times that of list (1.02
    against 0.35 of list price per unit of list demand; arithmetic, R-20261228-060706-0a09df). H* cannot see this: it
    keeps fast medium-life SKUs at list on 99.8% of days.
  - T2.4's fitted spread and loadings replace the assumed ones before the paper quotes a size.
- **The public calendar is not used** (prof-or T3.1 r1 m1). Holidays, events and SNAP days are observed for `F` days
  ahead, and H* ignores them: 28 days of history cannot teach a rule per SKU what a holiday does. `pto` does read the
  calendar (4.9). The paper says this beside H2, with the event, run-up (if env_spec's E = 3) and SNAP effects T2.4
  fits as its scale. It also says that `pto` sees the dates, but at attempt 0 it starts every episode with an estimate
  of zero for each event and SNAP effect, with a prior spread, and learns it from that episode alone, while `ppo` has
  met such sizes in its training worlds, at other stores; and it says, from T3.6's record, whether the kept `pto` still
  starts so. For the language models, 4.8 says the same beside H1. If env_spec's E = 3 is selected, it adds that a rise
  in demand before events is expected to favour H2 in both comparisons, by an amount that was not measured (D-0304). H*
  does not see it coming, and afterwards those days stay among its estimation days, so it can order too much.
- **Orders plan for base-price demand** (prof-or T3.1 r1 m3). On a day H* marks a SKU down it sells faster than `μ̂_i`, so
  the reorder point runs slightly short on those days.
- **The case rule drops some slow perishables that would pay, and keeps a few that do not.** It judges one case, at an
  estimate from `w` days, and takes demand as Poisson. On the same configuration, SKUs that pay at their true rate were
  dropped on 10.4% (short) and 10.8% (medium) of SKU-days, and on 10.8% and 8.9% with drawn elasticities. That is above
  or near the 10% set before the first of these runs. With book elasticities most of it came from the two SKUs nearest
  break-even, where a case earns next to nothing either way, but two medium-life SKUs that pay clearly were dropped on
  31% and 24% of their days.
  - **It is read again from the pilot** (prof-or T3.1 r2, ruling 5). Calibrated worlds may hold more slow sellers. T3.3a
    reports the unstocked share of 13.5 by class for that reason, and for slow perishables the arm's estimate by 30-day
    block. It gives the estimate as a ratio to its first block, which needs no true parameter (4.8). The arm does not
    write its estimate out, so T3.3a reads it as the development scripts do, without changing the arm.
  - **The estimate of a slow perishable falls over the episode** (prof-or, ledger event 2213, point 3). On the same configuration at book
    elasticities, SKUs under 1 a day went from 1.00 of their true rate in the first 30 days to 0.84 in the last (short
    life), and from 0.95 to 0.73 (medium). The likely cause, not proved, is the case rule. A SKU that reads low by chance
    is dropped, gets few new stocked days and keeps the low reading, while a high reading is soon corrected.
    - *For it* (R-20261228-060706-0a09df, exploratory, from the shift run's filed rows): medium-life SKU-episodes dropped
      at least once fell by 0.29 (se 0.08), from 0.91 to 0.62, and those never dropped by 0.08 (se 0.06), from 1.02 to
      0.93. True demand was 1.01 and 0.99 of its mean, so weak demand is not the reason.
    - *Against reading it as proof:* being dropped is itself a sign of a low estimate. The two groups are mostly
      different SKUs, the slower ones being the dropped ones; only 2 of the 8 are in both. And from the third block to
      the last they fell alike, by 0.14 (se 0.05) and 0.10 (se 0.06). Nearly every slow short-life SKU-episode was dropped, 78 of
      80, so that class offers no comparison.
    - Two of these medium-life SKUs pay clearly (`x` = 0.85 and 1.15). They end at 0.64 and 0.73 of their true rate, are dropped on
      31% and 24% of days, and earn 11 and 29 an episode. Calibrated worlds may hold more like them. No new rule is tried
      on this configuration.
  - **The Poisson count is checked before attempt 0 plays a dev world** (prof-or T3.1 r2 M2; D-0273). Where demand is
    more erratic, a case needs more demand to pay than Poisson says, and H* buys SKUs in between at a loss. After T2.4,
    on the train and dev nominal worlds, a registered run reports for each perishable class the share of SKUs H* would
    order at their true rate although no allowed price pays at their fitted dispersion, and the median reading of the
    limit above. A share above 10% or a median below 0.80 in either class means the count is revisited by decision. The
    share of SKUs reading under 0.80 is printed beside each median, since a median can hide them. If
    a class has fewer than 20 distinct item-stores behind its share, or behind its median, one or
    two of them decide that figure, so the counts are reported and prof-or rules on it. An
    item-store counts once, however many of those worlds hold it (D-0383). If the count is not
    revisited, the figures are written here.
  - **A slow perishable's base price moves with its estimate** (prof-or T3.1 r2 m4). In the shift run at `s_b` = 1, SKUs
    under 1 a day changed base price 0.13 (short) and 0.31 (medium) times a week on average, and 0.85 times for the
    highest SKU. With markdowns they changed price 0.44 and 0.52 times a week, 2.69 at the highest. Short-life SKUs at 1
    a day or more changed price 2.74 times a week, nearly all of it markdowns.

**`basestock`,** a rung of the sanity ladder (T2.8), keeps the estimate this class had in v1.6.5, with its
zero-estimate rule. It is not a compared arm, and leaving it alone keeps its hash.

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
(section 14.3), which the runner reads after truncation. Arms never read it. There are two
exceptions:

- `hindsight_bound` comes from the reference arm itself, which hands it to the runner at the end of the
  episode (D-0200, D-0240);
- `held_input_days`, `untrained_input_days`, `clip_input_days` and `clip_input_days_by_field`
  compare the episode's observations with the evaluated checkpoint's `C`, `C_run` and normaliser
  (4.3), which the runner reads from the arm's files (prof-stats G1 r9 m2).

Both are described below.

| Group | Fields |
|---|---|
| identity | `arm`, `run_id`, `campaign`, `world_id`, `declared_worlds` (the run's `HARNESS_WORLDS`, or null), `world_family` (the family loaded: train, dev, test, shift or variant, or small for a small configuration of env_spec 14.6), `base_world_id` (the base world of a shifted, variant or constrained-regime world; null otherwise), `shift_family` and `shift_level` (null if not shifted), `variant` (the S9 parameter ID and value under env_spec 12.1; null if none), `eval_seed`, `train_seed` (null unless the arm is trained), `world_sha256` (the sha256 of the world file, taken by the runner from the bytes that it then plays), `privileged` (true only for `oracle`, `oracle-list` and `hindsight`) |
| outcome | `days_run` (always 180), `pricing_regime` (free or constrained, env_spec P47), `profit` (`J`), `revenue`, `cogs`, `spoilage_cost`, `disposal_cost`, `holding_cost`, `order_cost`, `lost_sales_penalty`, `terminal_adjustment`, `purchase_cost`, each as env_spec 14.3 defines it. The code asserts env_spec 14.3's profit identity, cash identity and the link between them. Also `profit_before_tail`: the sum of the daily reward over the days before the tail (4.7); null if the episode is no longer than the tail |
| operations | `demand_units` (true demand, capped as env_spec 5.2 says), `sales_units`, `lost_units`, `sku_days`, `stockout_sku_days` (SKU-days with `lost_units > 0`), `received_units`, `spoiled_units`, `received_units_by_class` and `spoiled_units_by_class` (for each of short, medium and non-perishable SKUs, the sums of `received_units` and of `spoiled_units` over that class's SKUs, for 13.5's spoilage check; D-0118), `unstocked_sku_days_by_class` (for each of those classes, the SKU-days that begin with nothing on hand and nothing on order and on which the arm orders nothing, the same for every arm; 13.5, D-0268), `price_change_sku_days` (SKU-days whose price index differs from the day before; day 0 is compared with the prehistory's list price), `above_list_sku_days` (SKU-days priced above list), `median_sku_price_changes_per_week` (each SKU's price-change days divided by its weeks, then the median over SKUs), `peak_stock_value` and `mean_stock_value` (end-of-day on-hand at true unit cost, summed over SKUs; the maximum and the mean over days) |
| validity | `price_clips`, `order_clips` (SKU-days clipped, env_spec section 6, as the view's flags show them, the same for every arm; D-0178), `order_qmax_setdowns` (language-model arms only: SKU-days on which the reply's order exceeded Q_max and the wrapper set it to Q_max, written by the language-model arms' runner; null for every other arm; env_spec 14.2, D-0178), `order_clips_by_class` (for each of short, medium and non-perishable SKUs, the clipped SKU-days and the SKU-days, for H*'s clip rate, 4.10), `fallback_days_parse`, `fallback_days_refusal`, `fallback_days_timeout`, `fallback_days_transport`, `fallback_days_exception`, `fallback_sku_fields` (section 9.4), `notes_truncations`, `held_input_days`, `untrained_input_days` and `clip_input_days` (`ppo` and `ppo-ref` only, per training seed: days on which an input of the held set `C` differed from its fixed value, days on which an input of the run's set `C_run` differed from its training value, and days on which any network input outside `C` and `C_run`, after the normaliser, sat at the normaliser's clip, null if it has none; `clip_input_days_by_field` holds, for each env_spec 10 field and each feature-map output, the clipped input-days (summed over days, that field's network inputs outside `C` and `C_run` at the clip) and the input-days (those inputs times the episode's days); null for every other arm; 4.3, D-0159, D-0170, D-0172) |
| model calls | `api_calls`, `input_tokens`, `output_tokens`, `cost_usd`, `served_model_mismatches` (arms that call a model). An episode with a mismatch is stopped and leaves no record (10.4), so in a written record `served_model_mismatches` is 0. It is null while no served name is frozen yet, which can happen only before T4.4's freeze. The mismatches themselves are read from `result.json`'s `infrastructure_failure` (D-0248) |
| reference | `hindsight_bound` (`hindsight` only; null otherwise): the sum of the proven bounds, which is `J_hindsight` in 5.4. The `profit` of hindsight's episode is only what its plan earned, and is never used in its place (D-0200, D-0240) |

- Each official run also writes one trajectory per episode under `trajectories/` (or `blobs/` if
  large), with the action, price, order, sales, lost sales, spoilage and stock per SKU-day. These
  serve the audits (T3.9) and the failure taxonomy (T4.8), and S10, S12, S14 and 8.6's mean prices,
  not the confirmatory tests.
- **`by_sku.jsonl`** (D-0289, D-0362). Every run of `naive`, `heuristic`, `oracle`, `oracle-list` or
  `hindsight`, of any kind, also writes this file: one JSON object per episode,
  written when that episode's record is written, with the identity fields above and three more.
  - `profit_by_sku`: each SKU's realised profit, from the per-SKU reward terms of env_spec 14.3. The
    values add up to the episode's `profit`.
  - `reference_report` (the reference planners only; null for `naive` and `heuristic`): what the planner
    says it did. For `oracle` and `oracle-list`: the stated expected profit and its standard error, the
    re-plans, and for each SKU the planning method, the value and its error. For `hindsight`: for each
    SKU the proven bound, the best plan found, the method and the solver's status.
  - `static_profit`: per SKU, the expected window profit at each allowed grid index, at true
    parameters with stock not limiting, null outside the allowed range (env_spec 14.3, D-0100). It is
    written only in `naive`'s official episodes and is null in every other line, so no tuning author
    sees per-SKU static optima. S13 reads it (7.5).
  - The file holds true-parameter quantities, so on dev worlds 10.1 says who may not open it. On
    constructed worlds the author of `heuristic` and `pto` had read such figures while building the
    reference planner (event 2440).
- `result.json` holds run-level summaries computed from `episodes.jsonl`. The analysis reads
  `episodes.jsonl`, and `by_sku.jsonl` for 5.4's and 8.4's figures by SKU and for S13. For S10, S12 and S14 it also
  reads the official trajectories, from which each arm's profit by SKU is rebuilt with the world's true
  costs. The rebuilt values must add up to the episode's profit. 8.6's mean prices come from the
  trajectories too.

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
- This rule reads only T3.3's validity checks and 4.5's list of validity failures, never a comparison
  between arms. One item on that list compares an arm's profit with the hindsight bound. T3.3's exact-DP
  quality report (4.5) does not change it: it decides only how the paper words what the oracle is. T3.3
  records the outcome as a decision.
- **The model-oracle is a reference, not a bound** (4.5). NS = 1 means "as good as a planner that
  knows the true parameters, and that may play a rule of the heuristic's kind on items it cannot plan
  exactly". It does not mean optimal. NS above 1 is possible without any bug.
- **What `D` is made of, by kind of plan, always printed** (D-0288, D-0355). Over `P_test`, over the
  pilot's dev pairs (10.1) and at every shift level, the paper prints for each kind of plan in 4.5:
  - its share of the SKUs: the SKU-pairs on which `oracle` chose that kind on the morning of day 0,
    divided by all SKU-pairs;
  - its share of the gap: the sum of `J_i(oracle) - J_i(naive)` over those SKU-pairs, divided by `Σ D`;
  - beside the share of the gap, the mean over pairs of the pair's own share.

  At lead times above one day the paper also prints the two order-up-to kinds together, with both shares,
  as the part on which the planner played a rule of the heuristic's kind. Beside the share of the
  age-aware rule it prints how many of those plans have a markdown step of zero.

  The pairs are those with `D > 0` in the free regime; at a shift level, 8.4's one set of pairs for that
  family-direction. The pairs left out are listed. The same holds for the next bullet on what `D` is
  made of (D-0352). A SKU that is re-planned later keeps its kind of day 0. The sentence below takes the
  pooled shares.

  The kind comes from `reference_report` and the profits from `profit_by_sku` (5.1). The number of
  re-plans is printed with them. No threshold is attached, and nothing changes because of a figure.
  Across shift levels a share can move because SKUs change kind, so it is not read as the planner getting
  better or worse.

  The paper prints this sentence where it introduces NS: "A score of 1 means as good as a planner that
  knows each item's true demand and cost parameters. It does not mean optimal. On `<share of SKUs>` of
  the items on the test pairs, which gave `<share of D>` of the naive-to-oracle gap, that planner
  played an order-up-to rule with expiry-triggered markdowns, the same kind of rule as our tuned
  heuristic, set with the true parameters." If it played the rule on none, the last sentence is replaced by: "That
  planner may also play an order-up-to rule with expiry-triggered markdowns, the same kind of rule as
  our tuned heuristic, set with the true parameters. On the test pairs it chose no such rule at the
  start of an episode."
- **Once fixed, the normaliser never changes, except by the rule of 4.5 for a validity failure, and never
  once an official run on test or shift worlds exists.** If the model-oracle turns out to be beaten on many dev
  or test pairs, that is reported as a finding about the anchor, with `NS_h` beside it. Changing the
  normaliser at that point would read arm scores, which this rule forbids.
- The hindsight bound is reported in every table as a secondary metric:
  `NS_h = (J - J_naive) / (J_hindsight - J_naive)`, with `J_hindsight` the field `hindsight_bound`
  (5.1), never the profit of hindsight's own episode.
- **`D(w,s) <= 0`:** NS is undefined on that pair for every arm. The pair leaves every NS analysis; it
  stays in the raw-profit analyses; it is listed and counted.
- **An anchor's episode is missing.** A missing `naive` or `oracle` episode leaves `D` unknown, and the
  pair is treated as one whose `D` is 0 or less: NS is undefined on it for every arm, S5's imputations
  do not touch it, and it is listed and counted with its own reason. A missing `hindsight` episode does
  the same to `NS_h` only, and a missing `oracle-list` episode to the pricing share only.
- **What `D` is made of, always printed** (D-0085, D-0352). SKUs are independent, so `D` splits by SKU:
  `D_i = J_i(oracle) - J_i(naive)`, from `profit_by_sku` (5.1). Over `P_test`, over the pilot's dev pairs
  (10.1) and at every shift level, the paper prints:
  - `s_loss`: `Σ D_i` over the SKU-pairs with `J_i(naive) < 0`, divided by `Σ D`; and beside it
    naive's losses alone, `-Σ J_i(naive)` over the same SKU-pairs, divided by `Σ D`;
  - `s_3`: the share of `Σ D` that comes from the three SKUs with the largest summed `D_i`;
  - the share of `Σ D` from each shelf-life class;
  - beside each pooled share, the mean over pairs of that pair's own share, since NS weights pairs
    equally.

  The paper prints this sentence where it introduces NS, whatever the figures are: "On the test pairs,
  `<s_loss>` of the naive-to-oracle gap came from items on which the naive rule lost money, and
  `<s_3>` from three of the fifty items. The naive rule re-orders every unit it writes off, so on
  short-lived items it keeps buying stock that spoils. To that extent, a score between 0 and 1 is a
  measure of not doing that." No threshold is attached, and nothing changes because of a figure.
  - **Beside each of 13.5's two pilot triggers** the paper prints the same quantity over the SKU-pairs
    with `J_i(naive) >= 0`: for each pair, both sums run over those SKUs only, and the mean is taken
    over pairs. Pairs whose `D` over those SKUs is 0 or less are listed and left out. It selects
    nothing.
- **Why `naive` stays as it is.** A less wasteful rule would make `D` smaller and NS differences larger,
  ours included. S5 repeats the tests on two profit scales that do not contain `naive`.
- **Small gaps.** Every pair with `D(w,s)` below 0.1 times the median of `D` over that world's seeds
  is listed with its NS values. It stays in every analysis, and the per-world normalisation of S5
  shows its influence.
- **NS above 1 or below 0** is kept as it is. NS above 1 is reported and examined in T3.9. `NS_h`
  above 1, which means an arm beat the hindsight bound, is a bug (10.6).
- **What the size of `D` does to the tests** (D-0351). `D` is common to every arm on a pair, so it
  never changes the sign of a pair's difference. It does set the size of every difference in NS. If
  `D` is larger by the same factor on every pair and at every level, every NS difference shrinks by
  that factor. Then:
  - H4's condition 1 (`Δ̄(C2.1) >= δ`) is harder to meet;
  - H4's condition 3 (below `δ`), "practically equivalent" (7.6) and a "flat" training curve
    (`|Δ_flat| < δ/2`, 4.3), and so "converged", are **easier** to meet;
  - a test against zero, the slope tests included, is unchanged. If the factor differs between pairs,
    the pairs are weighted differently and such a test can move in either direction. S5 is the check.
- **13.5's two pilot triggers read levels, not differences,** so they depend on what made `D` larger
  (D-0351). A stronger reference planner makes `NS_dev(heuristic) >= 0.9` harder to meet; its effect on
  `PS_dev <= 0.1` is not signed. A weaker naive rule makes both **easier** to meet.
- **So neither a stronger reference planner nor a weaker naive rule is conservative everywhere.** The
  paper says this beside H4, beside any "practically equivalent" or "converged", and beside 13.5's two
  triggers.
- **A `D` that is too small at the far levels only,** as when the reference planner loses more there,
  enlarges `|A_j|` at those levels. For a positive advantage that works against "declines" and
  condition 3, and towards "rises". The nominal scale of 8.4 does not use the far level's `D`, and all
  three words need both scales.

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
- for arms that call a model: fallback counts by type, the set-downs to Q_max
  (`order_qmax_setdowns`, D-0178), served-model mismatches, `api_calls`, tokens and `cost_usd` per
  episode; for an episode with days from file (10.4), the cost per episode adds what the cited runs
  booked for the days that were used;
- for every arm, from the ledger: tuning attempts used, store-days used, and, for language-model arms,
  total tuning tokens and cost.

### 5.6 The pricing share (secondary, D-0073)

Under env_spec 5.2, list price is every SKU's static optimum at nominal, ignoring inventory costs. So
whatever pricing is worth here is dynamic: markdowns against spoilage and overstock, draws away from
the point estimate, and the small second-order gain that spoilage, holding and order costs give a price
slightly above list (prof-or G1 m2). The pricing share measures how much of the gap that is.

- **Per pair:** `PS(w,s) = (J(oracle,w,s) - J(oracle-list,w,s)) / D(w,s)`. Equivalently,
  `PS = 1 - NS(oracle-list)`.
- **Summary:** the mean and the IQM over pairs, with the descriptive bootstrap of 7.3. `PS_dev` is the
  mean over the dev pairs with `D > 0`. The IQM is printed beside it and selects nothing.
- **Where it is measured:**
  - on the dev evaluator's 30 dev pairs, in the Phase 2 pilot (10.1);
  - on `P_test`, in `tier1-v1`.
- **The rules of 5.4 apply:** `D(w,s) <= 0` makes the pair undefined, and small gaps are listed.
- **It can be negative.** The model-oracle is a reference, not an optimum, so the list-price oracle can
  beat it on some pairs. Such values are reported as they are.
- **It is the pricing value this planner realises,** not the pricing value of the store (prof-stats
  G1 m2). A planner that prices poorly gives a small `PS`. So `PS` is always printed beside:
  - the oracle's own `NS_h` on the same pairs;
  - T3.3's exact-DP pricing share on solvable instances (4.5);
  - the share of SKUs by kind of plan, for `oracle` and for `oracle-list` (5.4, D-0355). Where `oracle`
    plays the age-aware rule, it prices by one static price and markdowns of at most two grid steps.
    There `PS` holds what that rule's pricing earns, not what a full price plan would.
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
| Fitting seeds of a stochastic classical arm | 0 for attempts; 1, 2 after the freeze, for print only | section 4.2 |
| LLM dev evaluator; its fresh-dev guard | 1000; 1030 | section 9.5 |
| Practice episodes | 1020 | section 9.7 |
| Phase 2 pilot (10.1) | the dev evaluator's pairs: 6 dev worlds, seeds 1000-1004 | D-0073 |
| `P_LLM` | seeds {0, 1} on 12 or 6 worlds, or {0} on 6 worlds | cost rule, 9.6 |
| Shift study | 0 to 9, or 0 to 4 under the compute rule; the same set at every level, `j = 0` included | section 8.7 |

**`P_LLM`.** For each test store and each test window, take the one of its two worlds (draws) with the
smaller `h(llm-subset, world_id)`. That gives six worlds: two per store, one per window per store. T2.12
computes the six and records them in its decision. The cost rule then
says whether `P_LLM` is all 12 test worlds with seeds {0, 1}, these six with seeds {0, 1}, or these six
with seed {0}.

Every seed that runs is reported. No seed is replaced, dropped or added.

## 7. Analysis plan

### 7.1 What enters the analysis

- The input is every official run in the named campaigns, and every episode record in them. Nothing is
  filtered except by the rules written here: undefined NS (5.4), and episodes not completed (10.4),
  those with a second served-model mismatch (9.4) among them. The
  analysis reads the ledger up to its own start and prints the sequence number and hash of the last
  event it read.
- **Row-count check.** The analysis asserts that the number of episode records per arm and campaign
  equals the count this protocol expects (sections 4.1, 7.5 and 8). It lists every missing or extra
  record. A mismatch is reported, never silently fixed.
  - **For `tier1-v1`** the two pricing regimes are counted apart, by `pricing_regime`. In the free
    regime the count is 4.1's. In the constrained regime each arm that S8 lists (7.5) and that runs
    has `12 · 10` episodes, and `ppo` ten times as many, for its 10 training seeds. `oracle-list` has
    none there.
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
  - "Completed" means that the record comes from a run the harness records as ok (10.4).
  - **Attempts are counted, not only completed episodes** (D-0272, D-0359). For each key the analysis
    reads every official run in the ledger, ended or not, in any campaign. A run's episodes and their
    order are read from its recorded command.
    - An attempt is a finished record in the run's `episodes.jsonl` or, if the run did not end ok, the
      first of its episodes without one. One run is at most one attempt for a key.
    - A run that ended without an `episodes.jsonl` played nothing and is no attempt. A run that never
      ended and has none, or whose folder is missing, counts as an attempt at every episode in its
      command.
    - For an arm that calls a model, `result.json`'s `playing` is a cross-check.
  - **Every attempt after the first needs a ledger note made before it started.** Before means a lower
    sequence number in the ledger than the new run's start. The note gives the failed run's ID, the new
    run's episodes, and the cause as the failed run's files show it (exit code,
    `infrastructure_failure`, or the last lines of its log). One note serves one run. It begins with one
    of these:
    - RETRY 10.4: the failed run and its cause under 10.4;
    - REPLAY 10.5: the run that ended in a budget stop, and Hari's answer that raised the cap;
    - REPLAY 9.4: the run that failed by a programming error in another of its episodes (9.4, 10.4).
  - **A note counts only if all of these hold.** A run whose note does not count has no note (stop 1).
    - It was filed by run-operator, in the form below.
    - The harness records the cited run as failed, with its end before the note, or still records no
      end for it when the analysis runs.
    - For every episode of the new run, the cited run is the latest earlier run of that arm, not stale,
      that holds the episode in its command and was an attempt at any episode.

    The analysis lists for each note the cited run's exit code, its `infrastructure_failure` and the
    cause named. It does not judge the cause. The integrity-auditor checks every note against the cited
    run's files before a comparison that reads the new run is computed, and files the result.
  - **The form of a note.** The first line of the note has this form, and a program reads nothing else
    of it:

    `RETRY 10.4 | arm=<arm> | failed=<run ID> | plays=<all, or all-but:<episode>,...> | cause=<word> | shown=<exit:<code>, infrastructure_failure, or log> | files=<ledger, lost, or sha256:<name>:<hash>,...>`

    REPLAY 10.5 and REPLAY 9.4 have the same fields. REPLAY 10.5 adds `answer=<question ID>`, and
    REPLAY 9.4 adds `broke=<episode>`. RETRY 10.4 adds `decision=D-<number>` if the failure that it
    cites is an episode's second or a later one under 10.4. An episode is written
    `<world ID>/<evaluation seed>/<training seed, or ->`. `all` means every episode of the cited
    run. The cause is one of `machine-lost`, `out-of-memory`, `disk`, `provider-outage`,
    `served-mismatch`, `budget-stop`, `programming-error`. The first five belong to RETRY 10.4,
    `budget-stop` to REPLAY 10.5 and `programming-error` to REPLAY 9.4. The question that `answer`
    names has Hari's answer before the note is filed, the decision that `decision` names gives the
    cause and is in the ledger before the note, and the episode that `broke` names is one at which
    the cited run failed. A note that breaks one of these does not count (stop 1). A file that
    counts as lost from some day on, and not before it (10.4), is written
    `files=lost:<day>,sha256:<name>:<hash>,...` with that day, and what is said of `files=lost`
    holds for it. A note serves the first later run of that arm that is an attempt and holds exactly
    those episodes. If two notes fit one run, the later one counts; it too is filed before that run
    starts, so that no cause is changed once a retry has been seen. A note that does not fit the
    form does not count. It can be put right only by a new note filed before the run starts.
  - **Runs made on another machine.** For an imported run the start is the time in its run ID, compared
    with the note's time stamp. Its end is that time plus the seconds the harness recorded for it. Such
    a run counts as later than a note only if the note's sequence number is lower than that of the
    run's `run import` event, and the time in its run ID is later than the note's. The analysis prints
    both for every imported run that a note serves. A remote run that left no manifest cannot be
    imported. A decision filed before any new run of its episodes names it, its command and what is
    left of its folder. It then counts as an attempt at every episode in its command, and a note may
    cite it as a run without an end. Every other official run made on another machine is imported,
    failed ones included, before a comparison that could read it is computed.
  - **Which runs the stops cover.** The stops apply to the blocks that the analysis run reads (10.3),
    and to every official run that holds an episode of no block, those outside the test and shift
    worlds apart (below). A case in any other block is listed and stops nothing.
  - **The analysis stops, and lists the case, on any of these:**
    1. an attempt after the first without such a note, or, with or without a note, any attempt at a key
       that already had a completed episode, from a run that is not stale, when the attempt started;
    2. a note under 10.5 whose cited run shows no budget stop;
    3. for an arm that plays one episode in each run, more than two attempts for one key that did
       not end in a budget stop with their files kept; for every other arm, more than two attempts
       for one key that did not finish; an attempt that ended in a failure which 10.4 does not
       count, by the cause and the files that the next note names, is left out of both numbers;
    4. an episode on the brief's list without a completed record that counts, unless it has failed
       twice, as 10.4 counts, or once by a programming error, or 10.5, a decision under 10.4, or a
       decision that resolved another of these stops, by the rule below, with the outcome that the
       episode is missing covers it. An attempt that stop 1 refuses is not one of the two failures.
       Whether the last failure counts is read from the decision that the closing note names (10.3,
       10.4);
    5. a run whose arm in the ledger differs from its record's;
    6. for an arm that calls a model, a configuration or prompt whose hash is not the frozen one, or
       more than one of either under one name;
    7. for an arm that calls a model, a run that does not record a live model;
    8. for an arm that may play several episodes in each run (10.4), a replayed episode that differs from
       the earlier finished record, 10.4's exception for `hindsight` apart;
    9. an official run on test, shift or variant worlds whose command does not match its line on the
       brief's list (below), or whose files differ from the hashes in the ledger, or in the note where
       the harness recorded no end, a file that is absent counting as different; or any official run
       whose command sets a `HARNESS_` variable. For 9 and 10, a run is on such a world if its ledger
       entry, its command or its episode records say so;
    10. an official run on test, shift or variant worlds whose recorded freezes lack `arm:<arm>`, or
        show another tree for it than the arm's other runs that count;
    11. an attempt at an episode of a block that started after a closing note of that block, unless a
        decision under 10.6, filed after that note and before the attempt, made an earlier attempt at
        the same episode stale;
    12. in a block that is read and whose list holds episodes of `ppo`: a pair of that list,
        whichever arm plays it, for which the list does not hold exactly the ten frozen training
        seeds of `ppo` (4.3), or one of the ten without any completed episode that counts in that
        block. In block 1 only episodes on `P_test` count for this, in block 4 only those on the
        shift levels.
  - A stop is resolved by a decision, not by the analyst. The checks of this section run first and by
    themselves, in a mode that prints no score, and a stop is resolved on that output. The decision
    names the stop, the runs, the episode and one of three outcomes: the record counts, the record is
    not used, or the episode is missing. It says whether any score of that episode was known. No
    outcome may allow what the rest of this point forbids. prof-stats and the integrity-auditor review
    it and Hari approves it. The analysis reads these decisions, and the IDs of the runs that 10.6 made
    stale, from the file given as its run's `--config`, and refuses a decision that is not in the
    ledger. A second completed episode without a note is a second look. It is reported, it is never
    used, and the first completed episode stands. This holds with a note too. An attempt without its
    note is never used, even where no earlier attempt completed (10.4). The one exception is an
    episode that is played again because a file of its finished run is gone or changed: 10.4's
    decision takes the place of the note, and the new record counts, unless 10.4 says that it is not
    used. No decision makes a record count from a run that 10.4 sets aside.
  - **The brief's list** is one file for each block of 10.3, committed, with its sha256 in a decision.
    Both files of `tier1-v1` are on record before that campaign's first official run, every other file
    before its block's first. T4.3's decision (9.6) is on record before the files of `tier1-v1` are, so
    that no list names an arm that it drops. If Hari releases `tier1-v1` before that decision (10.1),
    the file of block 1 is on record without it, and the file of block 2 waits: T4.3's decision and
    then that file are on record before the first official run of block 2. A run holds episodes of one
    block only. Until the block is closed a later change needs a decision, and no line is ever removed
    or altered. Once it is closed the file does not change, and the hash in the closing note is that of
    the file.
  - **A command matches its line** if it equals it, two things apart.
    - The episodes. The run plays exactly those of its line, or exactly those that its note names, each
      once and in the line's order. Every world file in the command is the path that the list gives for
      that episode.
    - The cap of an arm that calls a model. The line's cap is set by one rule for every arm that calls
      a model, which the list's decision states: at least the highest cost of any full-length episode
      that the arm played on a dev world with its frozen prompt and parameters, plus 38 times the
      largest reserve of one call in those episodes. The run's cap is never below the line's. It is
      above it only if a REPLAY 10.5 note of the same campaign, filed before the run started, names an
      answer of Hari's that allows it.
  - **After a simulator bug or a fault in a reference arm** (10.6, 4.5), the runs made stale are listed
    and counted apart. For an arm whose runs were made stale, attempts are counted afresh under the new
    freeze, if 10.6's decision and board review were on file before its first run. The analysis
    judges this by arm: it refuses a new run of an arm that started before the decision and its
    board review were on file, and refuses the configuration if an old run of the same episodes is
    named neither as stale nor as standing. A new run that started too early is set aside only by a
    decision that says whether any of its scores had been seen, which prof-stats and the
    integrity-auditor review and Hari approves, and its scores are printed beside the later ones. If
    any had been seen, each result is also worked out with the early scores in the place of the
    later ones on the same episodes, and 10.3's rule for more than one closing note holds for the
    two outcomes. Each of the two is worked out under every closing note that binds (10.3). A profit
    counts as a score here. Where the two differ, the sentence is: "Some episodes were played again
    before the decision on the repair and its review were on file, and a score or a profit of theirs
    had been seen (`<decision>`). With those runs the result is `<classification>`, and with the
    later ones it is `<other classification>`. We claim only what holds with both."
    For an arm whose runs stay (4.5), the count goes on.
  - **What this cannot see:** a run in another clone or ledger, a process stopped or a file removed
    on purpose and noted as lost, a file cut short where the harness recorded no end and neither a
    provider's record nor `api_calls` shows it (10.4), and a training run repeated before its
    checkpoint was frozen. The paper prints, for each
    arm, the attempts that did not finish and their causes, and, for each final training seed of `ppo`,
    `ppo-ref` (at each of its levels) and `sft-small`, how many training runs were started.
- **What the analysis run declares.** Its `--inputs` are the runs whose records enter a result, and no
  others. It stops if a record that enters a result comes from a run that is not listed, or if a listed
  run did not end ok or is stale. Every other official run is read for the checks of this section only.
  The run writes a table of them: run ID, status, whether stale, what was read, and why it is not an
  input. It also stops if a run that ended ok, is not stale and holds a completed record is neither an
  input nor in that table. A score from a run in that table (a first attempt's NS, 10.4; the scores
  before a repair, 4.5) is printed only in a table that names the run and its status, and is never
  registered as a claim.
- **Official runs outside the test and shift worlds** (D-0366). Whether a run is on such a world is
  read as for stops 9 and 10. A figure from dev or train worlds, or from the calibration, enters the
  paper only from an official run made for it (`docs/INTEGRITY.md`, the claims ledger). An official
  run on dev or train worlds, or on none, belongs to no block. The uniqueness key and the stops of
  7.1 do not apply to it. In their place each of its campaigns holds one completed episode for each
  arm, version (by its hash) and pair (where it trains, one completed training run for each version
  and training seed, as said below); a second is a second look (7.1), reported and never used. It is
  listed in the table of runs that are no input, with its campaign, and it is an input only of the
  claims that print its figures. That a score from a run in that table is never registered as a
  claim (above) holds for the other runs there.
  - **Which runs.** Each carries one of four campaign names: `pilot-v1`, `dev-v1`, `train-v1` or
    `calibration-v1`. A decision filed before a campaign's first run lists what it plays, trains or
    fits, each with the hash of its files, and every figure that this protocol prints from that
    work, by section. The four decisions together hold every work of this protocol whose printed
    figures can be played, trained or fitted again from frozen files, among them T2.9's probe with
    the old gate's verdicts, 8.9's check on shifted dev worlds, T3.5's pilot, the dev score of PPO's
    tuning seed, 4.10's check of the Poisson count and T2.10's realism report. This asks for no paid
    model call, for no machine rented for the repeat alone, and for no repeat of an attempt that a
    tuning loop refused: a figure that needs one falls under 13.2. A decision may leave out another
    such work only because it cannot be repeated from frozen files, and it says why. From a work
    that a decision lists, no figure that the protocol names is left out, and none is added after a
    figure of the campaign is seen. prof-stats and the integrity-auditor review the decision before
    the first run.
  - run-operator makes them from the main checkout after T2.12, only from files whose hashes the
    ledger held before the run started: in a freeze, in a decision, or in the record of the run that
    kept them. A run that trains or fits does so from code and a config held in the same way. 10.1's
    rule on who may open the files of a dev run holds for these runs too.
  - Each campaign is made once. A second needs a decision before it and is reported. 10.4's rule on
    retries holds, and no run is repeated because its figure is poor.
  - **Training runs.** Where a campaign trains, the unit is the training run. There is one completed
    run for each version (its code, config and budget, by their hashes and the number of store-days)
    and training seed that its decision lists; for the final policy these are the seeds 100 to 109,
    in `train-v1` (4.3). For `ppo-ref` the version also names the family-direction and the level; its
    seeds are 200 to 202, in `train-v1` too (8.8).
    Completed means that the harness records it as ok. All that a run plays,
    its dev checkpoints included, belongs to it.
    - The first run for the final policy starts after the loop of T3.6 for `ppo` has ended, with the
      kept code and config in a freeze or a decision. Nothing seen in the final policy's runs
      changes the config, `E`, `K` or a threshold.
    - A run that the machine ended (10.4) is started again from the beginning, with the same seed,
      code and config, after a ledger note in the form of RETRY 10.4 (above), which gives the failed
      run, its cause and what shows it, and which the integrity-auditor checks against the run's
      files before any figure of the new run is used. In it `plays=all` means the whole training
      run, and the note serves the next start of the same version and training seed. It is not
      continued from a saved state, and no checkpoint, curve or score of a run that did not end ok
      is used. As from an episode's second failure on (10.4), a third or later start needs a
      decision first, which gives the cause and which the note names; here it also says whether any
      score of that seed had been seen. No seed is left out or
      replaced (4.3, 6). The paper gives the number of starts for each seed (above). The checkpoints
      that both runs reached are the same byte for byte, as the next point says of a repeat; if they
      are not, its rule on a mismatch holds.
    - A curve that falls or collapses is a result and no fault.
    - A fault in the code that ends a run, or that the check at the freeze finds, follows the rule
      of 4.3 on a recorded bug fix: every affected seed is trained again from the fixed code. Apart
      from 10.6, this is the one reason to make a campaign's training again once it has ended ok in
      that campaign. The decision that a second campaign needs for such a fault names the bug and
      the commit, the seeds it affects and how that was shown, and what had been seen of any seed's
      curve or score. The runs before the fix are listed with the reason, and none of their figures
      is used.
  - Where a run repeats an earlier dev run, its files are the same byte for byte, apart from fields,
    table cells and log lines that hold a clock time, a duration, the memory used or a value worked
    out from one of these (an action, a count of days or a score is never such a value), the run's
    own ID and those of the runs it
    reads, the commit it ran from, paths on the machine (its own folder and the random one of
    env_spec 14.5 among them), the host's name, the name of the campaign, what the runner writes in
    the official run alone (5.1: the trajectories, and `static_profit` for `naive`), and what 10.4
    allows for `hindsight`. If they are not, no figure of either run is used until a decision, which
    prof-stats and the integrity-auditor review, names the cause. A bug in frozen code falls under
    10.6. Any other cause, such as a library or a machine, leaves the official run's figures in use,
    and the difference is printed beside them. Such a repeat is no tuning attempt (4.2) and no rerun
    of T3.4's check (4.3), and every choice and verdict stays the one made on the earlier run. If
    the figures of the repeat would give another verdict, the paper prints both.
  - The figure is printed with "on development worlds", "on training worlds" or "from the
    calibration" beside it. A figure from constructed cases, such as the 20 cases in S14's sentence,
    names the cases instead. A learning curve from dev checkpoints and the count of flat ones carry
    the label of the worlds on which they are scored, the development worlds. Where a fixed sentence
    has none of these words, they follow the figure in brackets.
  - A number that an analysis run works out itself from files under a freeze, read by their frozen
    hashes, such as 3.5's labels and truncated masses from the frozen worlds and parameter files,
    rests on no other run. The run copies no number from another run's record. Where T2.6's record
    holds the same number, the run checks that the two agree and stops otherwise.
  - A count that reads only what the harness itself writes into the ledger (events, run kinds,
    tasks, seconds, the costs it books) is a record of the work and not a result of a run, and it
    may be a claim of the final analysis run, with "from the ledger" in its text. A figure that
    needs the own output files of a run that is not official, such as the store-days of a tuning
    run, falls under 13.2.
- **Declared against recorded world family.** The analysis also asserts that every official run's
  `declared_worlds` matches its loaded `world_family`, as env_spec 14.7 defines a match. A mismatch is listed and
  reported as a deviation (4.1, control 3). The episodes of such a run count if all of these hold: none
  of the stops above applies to it; gate G2 had passed before it started; every world file that it
  played, identified by its sha256 and not by its path, is one of the files under the `test-worlds`
  freeze that the run records; and the integrity-auditor's report shows how the loader let it through,
  and that the frozen simulator, unchanged while it ran, played the episodes. Otherwise it is a stop
  like those above. The report is filed before any comparison that reads the run is computed, and it
  names no score. The scores are never a reason. The run is never played again because of the mismatch.
- **Missing episodes.** A missing episode of arm `a` on pair `(w,s)` drops that pair from comparisons
  that involve `a`, and from `a`'s own IQM. Paired comparisons use the pairs both arms have. Each
  comparison uses its own pairs, and its number of pairs is printed with it. For PPO, `NS̄` uses the
  training seeds that do have the pair, which changes that pair's estimand. Such pairs
  are listed, and S5 repeats every PPO comparison on the pairs where all 10 seeds are present. Every
  confirmatory comparison with a missing episode, of one training seed or of a whole pair, is also
  reported twice more (S5): once with that episode scored as NS = 0, the naive anchor, and once with
  the lowest NS of any completed episode of that arm on the comparison's planned pairs, at the same
  shift level and over all its training seeds. A comparison or family-direction without a pair left
  has no result, and these two are not made for it. For `ppo` the score goes to the training seed
  that lost the episode, and the average is then taken over all ten.
- **An arm's own errors.** A one-sided test of 7.5 or 8.5 favours one of its two arms: `ppo` when its
  lead rises, the other arm when that lead declines or is below `δ`. Of 7.6's two equivalence tests,
  the one that the difference is above `-δ` favours the arm named first, and the one that it is below
  `δ` favours the other. Both are under this condition.
  - A slope test (H4a, and H4's condition 2) moves with what was lost at either end of the curve. It
    therefore counts as favouring each of its two arms, whichever way it points, and the condition is
    applied for each of them in turn: once with the episodes that `ppo` lost to its own errors filled
    in, at every level, and once with those of the other arm.
  - The planned pairs of a comparison are `P_test`; `P_LLM` at the cost step of 9.6's second
    decision, or after a late raise of the cap at the step on whose pairs 9.6 has the tests made; or,
    for H4 and 8.5, the 12 test worlds with the shift seeds of 8.7 at every level from 0 to `J`. The
    analysis reads them, and the levels, from the lists of 10.3: every pair that the list holds for
    `ppo` or the classical arm (H2); for `ppo`, `heuristic` or `pto` (H4 and 8.5); for the prompted
    model (H1); for the arm named second (H3); and for `sft-small` (H5). An episode that the list
    holds for only one of the two arms is missing for the other. If the number of pairs read in this
    way is not the design's, the analysis computes no test of that family. The design's number is
    120 for H2, that of the same step for `P_LLM` (after a late raise the list holds further pairs; they
    are left out of the tests and do not count here), and 12 times the number of shift seeds in 8.7's
    decision at each level for H4 and 8.5, with the levels that 8.2's decision and any cut under
    10.9 leave. The number of planned pairs makes H3 and H5 confirmatory or descriptive (section 1),
    and pairs lost later do not change that.
  - If the favoured arm lost an episode on a planned pair to a programming error (9.4), also where the
    pair dropped out because of it, the claim is made only if the same test, at the same `α`, also
    rejects with every such episode scored at that arm's lowest NS (S5) and with those pairs back in
    the set. A training seed of `ppo` that is missing for another reason stays out of the average
    over its seeds. A pair that is out for another reason, because NS is not defined on it (5.4) or
    the other arm has no episode there, stays out. If the favoured arm has no completed episode at
    that shift level, no lowest NS exists and the claim is not made. Both p-values and both
    intervals are printed. The number of pairs on which a seed of `ppo` is missing for a reason
    other than its own errors is printed beside both p-values.
  - If only the first test rejects, the claim is not made, the comparison is classified as if that test
    had not rejected, and the paper says, in the abstract too where the comparison is there: "On the
    episodes it completed, the test favoured `<arm>`. It no longer did once the `<n>` episodes that
    `<arm>` lost to its own errors were scored at its lowest result (`<estimate>`, `<level>` interval
    `<lo>` to `<hi>`), so we do not make the claim." Every rule that reads the classification, H4's
    condition 1 and 8.5's categories included, reads it after this condition. The one exception is
    the title: for 13.4 a model counts as ahead if the test that favours it rejects on the episodes
    completed, also where its own errors take the claim away. The same holds if that test rejects
    with the episodes that `ppo` lost to its own errors scored at `ppo`'s lowest NS and with their
    pairs back in the set. If only that rejects, the results say: "With the `<n>` episodes that
    `ppo` lost to its own errors scored at its lowest result, `<model>` would be ahead of these
    policies, so the title claims no lead."
  - For a slope the sentences are instead: "On the episodes completed, the advantage was established to
    `<decline | rise>` as `<family>` moved `<direction>`, measured `<against each level's own reference
    gap | against the same pairs' gap without shift | both against each level's own reference gap and
    against the same pairs' gap without shift>`. This was no longer established once the `<n>` episodes
    that `<arm>` lost to its own errors were scored at its lowest result, so we do not make the claim."
    If it fails for both arms, the second sentence is: "This was no longer established once the `<n>`
    episodes that `<A>` lost to its own errors were scored at its lowest result, nor, taken separately,
    once the `<m>` episodes that `<B>` lost to its own errors were scored at its lowest result, so we
    do not make the claim." If the arms for which it fails are not the same on the two scales, each
    scale has its own two sentences. A scale on which the test did not reject as it is has none.
  - If practical equivalence fails only by this condition, the sentence "On the episodes it completed,
    ..." is not used for the equivalence. The paper says, in place of 7.6's sentence: "On the episodes
    completed, the difference from `<arm>` was smaller than `<δ>`. This was no longer established once
    the `<n>` episodes that `<the arm or arms>` lost to their own errors were scored at the lowest
    result, so we do not claim it."
- **An episode whose file somebody removed or changed** (10.4; the cause `file-removed`, 10.3). A
  claim that involves its arm is made only if the same test, at the same `α`, also rejects with the
  pair of every such episode back in the set and the episode scored at its arm's lowest NS where the
  test favours that arm, and at its arm's highest NS where it favours the other. A secondary
  interval is said to exclude zero (7.6) only if it also does so with these episodes scored in this
  way, on the same side. A pricing claim holds for a source (S10) only if it does so in this way
  too. For a slope both scores are tried at every level by itself, and the claim has to hold in
  every combination.
  - Which arm a test favours is as for own errors; an interval that excludes zero favours the arm in
    front. The lowest and the highest NS are taken as for own errors too, among the completed
    episodes of that arm on the comparison's planned pairs. A result of the removed episode itself
    that is on file elsewhere counts among them, that of a retry which is not used (10.4) included.
    If there are none, the claim is not made. Where a result of the removed episode stands only in a
    run that is set aside (10.4), the decision that the episode is missing quotes it from a file
    that still has its hash, and the analysis reads it there. Episodes that the favoured arm lost to
    its own errors go in together with these, at its lowest NS, and the condition above still has to
    be met by itself. This condition has to be met without them too. If both arms lost their episode
    on a pair, each to a removed file or, for the favoured arm, to its own errors, the pair goes
    back in with both scores. A pair that is out for any other reason as well stays out. Every
    p-value and every interval is printed.
  - For 13.4 a model counts as ahead if the test that favours it rejects with the pair left out, or
    with the episode at that model's highest NS, in both cases without the episodes that it lost to
    its own errors. Each of the two is also tried with the episodes that `ppo` lost to its own
    errors scored at its lowest NS and with their pairs back in the set, and one of the four is
    enough. Where the model's episode is scored at its highest NS, this includes a pair on which the
    model's file was removed and `ppo` lost its episodes to its own errors: it goes back in with
    both scores. If the test rejects with the episode at that NS but not with the pair left out, the
    results say: "With the `<n>` episodes of `<model>` whose files had been removed or changed
    (`<decision>`) scored at its highest result, `<model>` would be ahead of these policies, so the
    title claims no lead." If it does so only with `ppo`'s episodes scored too, "and the `<m>` that
    `ppo` lost to its own errors at its lowest" follows "highest result". If `ppo`'s alone are
    enough, the sentence above on own errors stands in its place.
  - If the test rejects only with these episodes left out, the claim is not made, the comparison is
    classified as if the test had not rejected, and the paper says, in the abstract too where the
    comparison is there: "On the episodes completed, the test put `<A>` ahead of `<B>`. It no longer
    did once the `<n>` episodes of `<arm>` whose files had been removed or changed (`<decision>`)
    were scored at its `<lowest | highest>` result (`<estimate>`, `<level>` interval `<lo>` to
    `<hi>`), so we do not make the claim." If episodes of both arms, or own errors, went in, the
    second sentence names each group. For a slope and for H4's condition 3 the sentences on own
    errors above are used instead, each group named as here, with its scores. If practical
    equivalence fails in this way, the paper says in place of 7.6's sentence: "On the episodes
    completed, the difference from `<arm>` was smaller than `<δ>`. This was no longer established
    once the `<n>` episodes of `<arm>` whose files had been removed or changed (`<decision>`) were
    scored at its lowest and at its highest result, so we do not claim it."
  - In 7.5 (S15 and the count of tests), in 7.6 (the order of the sentences, and how a rerun is
    classified) and in (a) of 13.2 this condition is treated like the one above, with the highest NS
    where this point has it.
- **Retried episodes.** The result of the run that ended ok is used. An earlier attempt's NS, where
  one exists, is listed next to it.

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
  `numpy.random.default_rng(20261223)`, and `p = (1 + #{Δ̄(ε) >= Δ̄}) / (1 + 100,000)`. Every
  comparison starts a new generator from the seed and draws
  `integers(0, 2, size=(100000, n), dtype=numpy.int8)` once, where 1 flips the pair. Both directions,
  the equivalence tests, every shift `θ` and, in H4, both scales use these vectors. Pairs stand in
  order of base `world_id`, then evaluation seed. A flipped mean that differs from the observed one by
  no more than 1e-12 times the mean of the absolute values of the values tested, `d_p` less the
  shift, counts as equal to it, in the exact test too.
- What rounding leaves of zero counts as zero, in a difference, in a difference less the shift and
  in a slope. A value is such a remainder if it is at most 1e-12 times the sum of the absolute
  values it comes from: the two scores (for an arm with more than one training seed, the mean of its
  seeds' absolute scores), the difference and the shift, or each level's difference times its weight
  in the slope. The mean of the pairs' differences or slopes, or their interquartile mean where S5
  takes it, is such a remainder if it is at most 1e-12 times the mean of their absolute values,
  after the rule above has been applied to each of them. This holds for the estimate of every
  comparison, at each level of a curve (8.5), in each resample there, and for one training seed
  (`T_k`). For H4's condition 1 (section 1), an estimate that is below `δ` by no more than 1e-12
  counts as `δ`.
- The opposite direction uses `Δ̄(ε) <= Δ̄`. The equivalence tests use `d_p - δ` and `d_p + δ` (7.6).

**The interval at `α`** is the set of shifts `θ` for which neither one-sided test on `d_p - θ` rejects
at `α`. For the mean with a fixed set of sign vectors, each p-value is monotone in `θ`, so the set is
an interval.

The ends are exact. For the claim that `a` is ahead, a sign vector counts at shift `θ` exactly when `θ`
is at or above the mean of the `d_p` that it flips; the vector that flips nothing always counts. So
each p-value changes only at those means, and each end is one of them. The same sign vectors serve
every `θ`. A test rejects when `p` is at or below `α`, and the interval includes its ends, so it leaves
out 0, or `±δ`, exactly when the test there rejects. An end is "no bound" if no shift is rejected on
that side, which is so below 6 pairs at 0.025, below 7 at 0.0125 and 0.0083, and below 9 at 0.0028. If
rounding would print an end as 0 or as `δ` although it is not, more digits are printed. An interval is
named by its level, `1 - 2α`: 95% in H1, 97.5% in H2, 99.4% in H4.

The decision is always the test at `θ = 0`, never a reading of the interval. S5's rerun with the
interquartile mean prints p-values and no interval, since that statistic need not be monotone in the
shift.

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
  - With the interquartile mean of the differences as statistic (S5) it is `2^g / 2^n`, with
    `g = floor(n/4)`, because the `g` smallest differences are trimmed whatever their sign. That is
    above 0.025 below 7 pairs, above 0.0125 and 0.0083 below 9, and above 0.0028 below 11. So at six
    pairs this rerun can never confirm a supported H1, and 7.6 says what is printed.
  - A family's status comes from the design: the cost step of 9.6's second decision (without a raise
    that came after a test score) and the cuts of 10.9. If missing
    episodes or 8.4's pair rule later leave a test with too few pairs to reject, the hypothesis stays
    confirmatory, counts among the comparisons and is not supported. Beside it, and in place of any
    detectable difference, stands: "With `<n>` pairs left, this test could not have rejected, whatever
    the differences were." A family-direction with no pair left is reported as without a result, and
    gets no category.

**The scope: these trained policies** (prof-stats N-B1; D-0062, as carried by D-0077).

- `NS̄(ppo,p)` averages the 10 frozen seeds. The test is conditional on those 10 policies. Every
  confirmatory sentence is about **these trained policies**, the ones the paper releases.
- **No sentence claims anything about the training procedure as such** ("training in the simulator
  yields policies that..."). A procedure-level claim needs a test whose variance carries both the
  seed and the pair components. The two-condition rule of v1.1 did not: at equal components its size
  is about 0.055, against a nominal 0.025, by prof-stats's normal approximation. No such test has been
  checked on constructed null data, so none is pre-registered.
- **Seed variability is shown, not tested.**
  - For each seed `k`, `T_k` is the mean of `NS(ppo,k,p) - NS̄(b,p)` over the comparison's pairs
    that have an episode of that seed. For a curve (8.4) each seed has four such values: the mean of
    its slopes, over the pairs that have an episode of it at every level, and its mean difference at
    the outermost level, over the pairs that have one there, each on both scales.
  - The 10 values `T_k`, the number of them above zero, and each seed's IQM are printed next to
    every comparison that involves PPO, except in the rows for which 7.6 holds the seed values back.
    For a curve the number above zero is given for each of the
    four, and the seed's IQM is that of its NS at the outermost level. Beside each `T_k` stands the
    number of pairs it rests on.
  - The paper describes them in words, without an interval and without a claim.

**Monte Carlo error** (prof-stats m3). When `n > 16`, the test is rerun with
`numpy.random.default_rng(20261224)`. Seed 20261223 decides. A classification that differs under the
second seed is reported as "Monte Carlo-unstable", with both p-values. 7.6 says what a classification
is, and where the sentence stands.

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

- Where a family makes directional claims both ways (H2, H3, H4a), the rate of any false directional
  claim is up to 0.025 in each direction, 0.05 in all (prof-stats G1 m3). H1 differs. That the policies
  are ahead of every model is one claim, at 0.025. That a model is ahead is tested for each model at
  0.025, so the rate of at least one false claim of that kind can reach 0.05 with two models and 0.075
  with three. We keep 0.025 for each: dividing it would make a finding against our own policies harder
  to report. The paper says so next to H1. The same holds in H5 for a model found ahead of the
  fine-tuned model, at 0.0125 for each.
- The equivalence tests (7.6) run at the same `α`.

| Family | Comparisons | Pairs | `k`; one-sided `α` |
|---|---|---|---|
| H2 (primary) | C2.1 `ppo` against `heuristic`; C2.2 `ppo` against `pto` | `P_test` | 2; 0.0125 |
| H1 (secondary family) | C1.A, C1.B (C1.C): `ppo` against each `llm-X` | `P_LLM` | intersection-union; 0.025 |
| H3 | C3.1 `llm-A-practice` against `llm-A`; C3.2 `pac-A` against `llm-A`; (C3.3 `pac-B` against `llm-B`) | `P_LLM` | 2 or 3; 0.0125 or 0.0083 |
| H4a | for each of the 9 family-directions, the slope test in both directions, on two scales that must both reject (8.4) | `P_shift` | 9; 0.0028 per direction |
| H4b | for each of the 9 family-directions, the outermost-level test, on two scales that must both reject (8.4); condition 2 is H4a's lower side; condition 1 is C2.1 | `P_shift` | 9; 0.0028 |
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

  These are comparisons, not tests: the opposite-direction tests, the equivalence tests and H4's
  second scale are on top.
  The paper states both numbers that ran.

  The two tests of 8.5 at the outermost level are pre-registered, at H4's `α`, but they read one scale
  and belong to H4's description. They are counted among the tests and not among the comparisons, 8.6
  may use the word "established" for them, and they never appear in the abstract.
- **The list is closed at T4.3's decision.** The models and comparisons of H1, H3 and C5.2 are those
  that T4.3's decision keeps (9.6, 10.9). Nothing later shortens the list or changes a `k`: not a
  budget stop, a model that is no longer served, episodes that were not completed, or a repair (4.5). A
  comparison whose test cannot be made, or does not reject, is not supported. Under 10.9, H3 as a whole
  may still become descriptive, and H5 as a whole may still be dropped before the first official run of
  `sft-v1`. If 9.6's second use reaches cut 6, H3 and H5 as a whole become descriptive.
  Where the cap was raised after a test score had been computed, the step that the cap before that raise
  gives counts. If T4.3's decision came with that raise or after it, the list for H3 is the one that this
  cap gives, and that sets its `k`. The list for H1 and C5.2 is still the one that the decision keeps,
  because one model more can only make them harder to support. If that step is cut 7, H1 is not tested,
  and its comparisons are not supported (9.6).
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
  - the H4 analysis of `ppo` against `pto`, by the same rules. Each of 8.6's sentences opens here with
    "Secondary analysis:". For a slope or a shifted level, the word "established" reads "found at the
    99.4% level" and the words "ahead of" read "above". In N's sentence for the outermost level, "and
    not an established result" reads "and not a result found at the 99.4% level". The nominal
    comparison is C2.2 and keeps its words. Where "ahead" stands without "of", the other arm is named:
    "was found above the planner at the 99.4% level", and "was not found above the planner at the 99.4%
    level" for the negative. Where the planner is the one ahead: "the planner was found above the
    trained policy at the 99.4% level". No S4 result is in the abstract. 8.6's sentences on what the tuned
    heuristic reads or assumes are left out here; in the lead-time sentence only the words
    `, as the tuned heuristic does` are left out. Beside the lead-time curve this one takes the place of
    8.6's last sentence for lead time: "`pto` re-plans with the lead time it observes, and the trained
    arm's order target does not, so part of a decline here may be built into the design" (D-0353);
  - the transfer gap (8.8);
  - the LLM transfer set (8.10).
- **S5** (robustness of the analysis), for every confirmatory comparison; if a block has more than
  one closing note, 10.3 holds too:
  - recomputed with `NS_h` (D-0350). The same test at the same `α` and on the same pairs is rerun; a
    conclusion differs if the classification differs. The rerun is secondary. A conclusion that differs
    is worded as 7.6 says, "This depends on the normaliser: ...", with both results printed (7.6 says
    what is printed if a rerun could not have rejected or has no pair left). For H4 this covers every
    slope test and every outermost-level test, on both scales of 8.4, with the level's own `D_h` and
    with the base pair's `D_h` without shift, where `D_h = J_hindsight - J_naive`. A pair on which
    `D_h` is not above zero or not known, for a curve at any of its levels, is left out of this
    rerun, listed and counted (5.4). If this rerun, or the one that divides by `J_oracle`, leaves
    out a pair of the main analysis and changes the classification, the sentence "This depends on
    ..." is followed by: "With `<rerun>` there were `<n>` pairs, against `<m>` in the main analysis,
    so the pairs left out may be the reason." It stands wherever that sentence stands. For `NS_h`,
    H4b is worked out again as a whole, condition 1 included, and the paper says which condition
    changed. Under the fallback of 5.4 this rerun is left out, and the two profit scales are the
    check of the normaliser;
  - on two profit scales without `naive`, for the tests against zero and H4's slope tests only, since
    `δ` is defined in NS units (D-0350). For H4, the one slope test on a profit scale is compared with
    H4a's classification: declines, rises, or neither. The classification is compared on the pairs of
    the main analysis; raw profit over all pairs is printed beside it if any pair has a `D` of 0 or
    less. The rerun and its wording are as for `NS_h`:
    - raw profit `J`, in currency;
    - each paired profit difference divided by the pair's `J_oracle` without shift. Pairs with
      `J_oracle <= 0` are listed and left out;
  - with the IQM of paired differences instead of the mean. The rerun with the interquartile mean is
    7.2's test with that mean (section 0) as its statistic, for the observed and for every flipped
    vector;
  - with per-world normalisation (anchors averaged over that world's pairs in the analysis);
  - with missing episodes imputed as 7.1 says;
  - for comparisons involving PPO, on the pairs where all 10 seeds are present (7.1).
- **S6:** the secondary metrics of 5.5, per arm, including the price-plausibility label.
- **S7:** the dev-test table. For each arm it gives the final dev score next to its test IQM and
  mean.
  - For PPO there are two dev scores: the tuning seed's, which carries the winner's curse of 30
    selections, and the mean of the 10 final seeds on the same dev pairs.
  - For each prompted model there are three: the kept prompt's evaluator score, labelled with the
    winner's curse of its 8 selections; and the kept prompt's and attempt 0's scores on the guard's
    fresh dev pairs (9.5). They come from tuning runs, which are not official, so they stand here in
    the form of 13.2.
  - The dev scores of `heuristic`, `pto`, `pac-A` and `pac-B` come from the pairs on which their
    attempts were kept or dropped (4.2), so they carry the same label, each with its number of
    attempts. The 10 final seeds of `ppo` are new, but their configuration was chosen on these pairs
    with the tuning seed, and their row says so, with the number of attempts; the row of `sft-small`
    says that it was chosen by dev score among `<n>` configurations (4.6). The dev worlds also
    differ from the test worlds in store and window. So a fall from dev to test is not read as a
    weakness of an arm, and the falls are not compared between arms.
- **S10** (elasticity sources, env_spec 5.2): every confirmatory comparison, split three ways by the
  SKUs' elasticity source:
  - `data` (P11);
  - `weak` (P27, drawn at an imprecise estimate);
  - edge, meaning `edge_inelastic`, `edge_elastic` or `wrong_sign` (P27, set at the band edge with
    `r = 1`).

  For each subset, `J`, both anchors and NS are recomputed from the per-SKU reward terms of env_spec
  14.3. SKUs are independent (env_spec D-0035), so their profits add. This checks the rival
  explanation in 11.2 that clipping at the band edge exaggerates price response.

  5.4's rules apply to each subset's own denominator: a pair with `D <= 0` on that subset is
  undefined there, and small gaps on that subset are listed. The list by pair of a subset is held
  back if the subset has one to nine SKUs, or if the list of such a subset would follow from it
  (D-0372, D-0380). If the subsets with one to nine SKUs have fewer than ten between them, the list
  of the smallest subset with ten or more is held back too; of two of the same size, the first in
  the order `data`, `weak`, edge. In its place the public files give the number of pairs left out
  for a `D` of 0 or less, the number with a small gap, and that the list by pair is held back
  because the group has fewer than ten items, or, for a larger group, because the one of a group
  with fewer than ten items would follow from it. The full list and, where 7.6 holds them back, the
  10 seed values are in a closed file on the lab's Mac, which the integrity-auditor can open. S11
  and S13 by source are printed for every source or for none: for none as soon as a source that has
  items has fewer than ten (Q-042). The paper and the public files then say so, with each source's
  number of items. Each subset's SKU count is printed beside its results, since the edge subset may
  hold few SKUs (prof-stats r3, r4).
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
    `naive`'s official test episodes in `tier1-v1`, through the `static_profit` field of `by_sku.jsonl`
    (5.1). Beside S13 the paper says that a reader cannot recompute it from the public files (D-0307).
  - **S13 adds nothing.** The simulator writes the record into an episode that runs anyway, and the
    analysis reads only files of official runs. So S13 adds no reader of the privileged channel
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
  - **If one to nine SKUs have a drawn elasticity** (`data` or `weak`), S13's figures are held back
    (D-0372) and stand in the closed file. In the place of the sentence above, beside C2.1, stands:
    "Class H* cannot learn the gain of setting each SKU at its best static grid price, by
    construction (4.10). How large that gain is on these test pairs is not public, because it rests
    on `<n>` items with a drawn price elasticity; so we cannot say here how it compares with C2.1's
    difference." If no SKU has a drawn elasticity, nothing is held back: S13 is then zero by
    construction, up to the rounding of cents (env_spec 5.2), and is printed with its fixed
    sentence.
  - **What it is not.** It is not an estimate of how much of C2.1's difference came from pricing. No
    arm's prices are read.
  - It is secondary and decides nothing.
- **S14: C2.2 without erratic short-life products** (D-0287, D-0354). Descriptive; it decides nothing.
  - **The class,** by test world: SKUs whose true dispersion is 0.5 or less and whose book shelf life is
    1 to 5 days. Under a zero-inflated family the dispersion is the plain size with the same variance,
    `(1 - π) / (1/k + π)`.
  - **The figure.** For each pair, `ppo`'s profit minus `pto`'s, summed over the SKUs outside the
    class (S10's per-SKU reward terms) and averaged over `ppo`'s training seeds, divided by the pair's
    whole `D`. The mean over `P_test` is `<x>`. It is printed with its unadjusted 95% interval from 7.2
    and counted among the secondary intervals. The denominator is C2.2's own, so C2.2's difference
    minus `<x>` is what the class contributes.
  - **The sentence, always printed beside C2.2:** "We compared `pto` with the exact optimum on 20
    single-product cases that the reviewer set after its code was final, with the true demand
    parameters given. It missed the standard fixed beforehand, a mean of at least 0.97 and at least
    0.95 of the optimum in every case. The mean over the 19 cases worth stocking was `<mean>`, but
    three fell short, at `<case 1>`, `<case 2>` and `<case 18>`. They are the only three with both very
    erratic demand (dispersion 0.5 or less) and a shelf life of five days or less. We noticed this
    pattern after the run, and we do not know its cause. On such products, part of any lead of `ppo`
    over `pto` may be the planner's own shortfall and not something that training added. They were
    `<n>` of the `<N>` product-and-world combinations in the test worlds. Without them, C2.2's
    difference is `<x>` (95% interval `<lo>` to `<hi>`) instead of `<difference>`. This weakness leans towards our claim: it can make a lead look larger, and it
    cannot explain a tie or a loss."
  - **Beside S4's lead-time curve of `ppo` against `pto`:** "At a lead time of two days, `pto` earned
    `<case 18>` of the optimum on an erratic product with a four-day life. On the two other cases with
    longer leads, a ten-day life at three days and a non-perishable at four, it earned `<case 19>` and
    `<case 20>`. For erratic short-life products `pto`'s curve may therefore lie too low, which leans
    towards the trained policy."
  - **Beside S4's shorter-life curve:** "Shorter lives bring more products into the class on which
    `pto` missed its standard: `<n_J>` of the `<N>` product-and-world combinations at the outermost
    level by their true life, against
    `<n>` without shift. For them `pto`'s curve may lie too low, which leans towards the trained
    policy."
  - Every angle-bracketed figure is filled from a claim. D-0287 also counts the class on T2.6's train
    and dev worlds, and reopens the question of a third round for `pto` above 5% of SKUs or 2% of
    expected sales value.
- **S15: the main comparisons without the last four weeks** (D-0309). C2.1, C2.2 and every H1
  comparison are repeated, with the same test and the same `α`, on the profit before the tail (4.7;
  `profit_before_tail`, 5.1), for the arms and both anchors alike. The pairs are those of the main
  comparison. A pair whose `D` before the tail is at or below 0 is left out as well, and the number
  of such pairs is printed. Stock is valued at cost each day, so no term is added. Under the
  fallback of 5.4, whose bound cannot be cut at a day, S15 is worked out on raw profit before the
  tail, for the tests against zero only. Secondary and descriptive. If a block has more than one
  closing note, 10.3 holds too.
  - If the classification differs, the paper says: "This depends on the last `<four>` weeks of the
    episode: without them, the result is `<other classification>`." `<four>` is the length of the
    tail in weeks (4.7). Where 7.6 names the rerun, S15 is "the profit before the last `<four>`
    weeks". 7.6 says where the sentence stands, and what is printed if S15 could not have rejected.
  - An episode that an arm lost to its own errors is scored here by 7.1's rule with that arm's
    lowest NS before the tail: the lowest of any completed episode of that arm on the comparison's
    planned pairs, over all its training seeds. This takes the place of 7.6's rule on the profit of
    a lost episode, because that is a profit of the whole episode. Under the fallback of 5.4 such an
    episode has the profit before the tail `J' + r · D`. `J'` is `naive`'s profit before the tail on
    that pair, and `D` is the pair's whole gap. `r` is the lowest value, over the same completed
    episodes, of the arm's profit before the tail less `naive`'s, divided by the whole `D` of its
    pair.
- **The split is required for every claim about pricing.** That covers any sentence that attributes an
  arm's advantage to its prices, every result of the elasticity family, S8, and the
  price-plausibility label. Each such claim appears with S10's three-way split beside it. A pricing
  claim that holds for one source only says so. A claim holds for a source if its 95% interval there
  lies on the same side of zero as the confirmatory result. If a block has more than one closing
  note, 10.3 holds too.
- **S8** (pricing regime, env_spec P47): every frozen tier-1 arm (`naive`, `heuristic`, `pto`, `ppo`,
  `pac-A`, `pac-B`, `oracle`, `hindsight`) is run again under the constrained regime, on twelve
  worlds made from the test worlds (below), with seeds 0 to 9 (120 pairs), inside
  campaign `tier1-v1`. Reported: each arm's NS under both regimes, and S1's comparisons under the
  constrained one. The arms are not retuned for it. It shows how much of each arm's score depends on
  daily or above-list prices. `pricing_regime` is fixed at 0 in every unshifted, unvaried world, so
  PPO holds it at 0 (4.3, D-0159). S8's constrained-regime episodes are themselves varied for that
  rule (4.3, D-0167). PPO's held-input days there, expected on every day, and its untrained-input
  and clip-input shares are reported with S8, never with C2.1. **For the trained policies, S8 therefore measures how their
  scores hold up when the simulator clips the prices of a policy that cannot see the regime, not
  how they adapt to it** (prof-or G1 r6 M1). 8.6's sentence for held inputs goes beside their S8
  results.
  - **Its worlds** (D-0308). T2.6 builds these twelve worlds, and they are sealed with the test
    worlds, in a folder of their own, `sealed/constrained`. Each equals its test world except for the
    regime, its ID and `base_world_id`. Its family is test, and it keeps the test world's key. Where
    this protocol counts, picks or averages over the test worlds, or speaks of `P_test`, it means the
    twelve in the free regime, whose `base_world_id` is null. Its rules on the seal, on who may open a
    world and on official runs (3.5, 4.1, 7.1, 10.2) hold for S8's worlds too.
- **S9** (operating costs at the top of their ranges): every frozen tier-1 arm on the 12 test worlds
  with seeds 0 to 4, with one parameter at a time at its upper range end:
  - holding rate P31 = 0.40;
  - order fee P32 = 1.00;
  - perishable minimum case, P42's perishable value = 12 (D-0114);
  - disposal cost P45 = 0.10.

  These worlds are built and sealed with the shift worlds before G2, and run in `shift-v1`. They answer
  what happens to the ranking if one of these costs stands at the top of its range. S9 plays the arms
  that S8 lists; `oracle-list` plays in neither.
  - **What they measure for the trained policies** (prof-or G1 r6 M1). The holding-rate, order-fee
    and disposal variants move store terms that the design fixes in every unshifted, unvaried world.
    PPO holds them at their fixed values (4.3, D-0159), while H*'s formulas read them (4.10). For the
    trained policies, those three variants therefore measure how robust a frozen policy that cannot
    see the cost is, not whether it adapts. The ranking they show is read that way, and the paper
    says so where S9 is reported. 8.6's sentence for held inputs goes beside PPO's S9 results.
  - The case-pack variant moves `case_pack`, which the shared per-SKU layout sees vary across SKUs,
    so PPO does see it (4.3). Its untrained-input share is reported with it.
- **Count.** The paper states the number of secondary intervals it reports, `N`. `N` counts every
  printed interval outside the confirmatory list whose null value is zero, by 7.2 or by the bootstrap,
  the points of the curves included. Intervals that describe one arm are not in it, and their number is
  given beside it. A test is one p-value set against an `α` for a printed classification: opposite
  directions, equivalence, second scales, 8.5's tests and the further tests of 7.1's condition for an
  arm's own errors are in the count, the second seed, S5's reruns and S15's are not (S15's are, if
  4.7 makes a result depend on them). The paper gives the comparisons on the list and how many of
  them had a test.

### 7.6 Wording rules for the paper

- **Confirmatory.** "`a` is ahead of `b`" only if the one-sided test rejects at the family's `α`.
  "No difference was established" if neither direction rejects; never "no difference". If a block
  has more than one closing note, 10.3 holds too, here and for the rules below.
- **Practically equivalent** only if both equivalence tests reject at the family's `α`: the test that
  the difference is below `δ` (on `d_p - δ`) and the test that it is above `-δ` (on `d_p + δ`). This is
  TOST at one-sided `α`. With `α` = 0.025 it equals a 95% interval inside `(-δ, δ)`, which is more
  conservative than the usual 90%.
- **Ahead and practically equivalent.** Both can hold. Whenever both equivalence tests reject, the
  abstract says so directly after the sentence on that arm or model, whichever side is ahead, in H1 as
  in H2: "The difference from `<arm>` was established to be smaller than `<δ>`, the smallest difference
  of interest, in either direction." For an arm that is not distinguished, this takes the place of the
  sentence on what the design could detect.
- **Secondary results** never say "ahead", except as 7.5 says for 8.5's tests. They say "the 95%
  interval excludes zero (secondary, unadjusted, one of `N` secondary intervals)", with `N` from 7.5.
- **A result that depends on a choice of ours.** A classification is every yes or no that a printed
  sentence rests on, worked out as a whole: ahead, behind or not distinguished; practically equivalent;
  H4a's result on two scales; H4b; 8.5's tests at the outermost level.
  - If the second seed or a rerun of S5 changes it, one sentence follows the sentence concerned, in the
    abstract too, where the sentence concerned stands there: "This depends on `<the normaliser | the
    summary statistic | how the anchors are averaged | how missing episodes are scored | the pairs with
    all ten seeds>`: with `<rerun>`, the result is `<other classification>`." Several reruns are named
    in the one sentence. For the second seed: "This result is Monte Carlo-unstable: a second set of
    sign vectors gives `<other classification>`." S15 counts as a rerun of S5 in every point of this
    section, with its own sentence and its own score for a lost episode (7.5). The rule is the same
    whichever side the change favours. After the sentence on an arm or model come, in this order and
    each only if it applies: 7.6's or 7.1's sentence on practical equivalence, or what the design
    could detect; 7.1's sentence for an arm's own errors; the sentence on a rerun.
  - The profit scales are compared on ahead, behind or not distinguished, and for H4 on the slope,
    only, since `δ` has no meaning there.
  - Every rerun is compared with the classification as it stands after 7.1's condition for an arm's own
    errors, and it is flagged if it differs, the rerun that uses the lowest NS included. A rerun's own
    classification is worked out after the same condition, with the rerun's statistic and on its scale.
    There a lost episode has the profit that the lowest NS stands for on its pair, `J_naive + NS · D`.
    A yes in this bullet is always one that meets the condition. The second seed counts as a rerun in
    this point. A rerun that fills in the lost episodes of both arms does not give back a slope (H4a,
    or H4's condition 2) that the main analysis lost by this condition: the same slope test, on that
    scale and in that direction, counts as not rejected in that rerun too.
  - A rerun that fills in missing episodes may give a yes that the main analysis does not. The sentence
    on it stands in the abstract only if the same yes is also reached when that rerun fills in nothing
    but the episodes that the arm it speaks against lost to its own errors (the cause in 10.3's closing
    note). For a decline, a rise or H4b this is tried for each of the two arms in turn, and one of them
    is enough. It stands there only if the abstract has the sentence concerned, for instance "not
    distinguished" for that comparison. Otherwise it stands in the results only, with the number of
    episodes filled in and their causes. A rerun never brings into the abstract a comparison that is
    not there. A yes of practical equivalence reached by filling in stands in the results only. A yes
    from such a rerun is never support.
    - If such a rerun takes away a yes of the main analysis, the paper says so whatever the cause: in
      the results always, directly after the sentence concerned, and in the abstract too, where the
      sentence concerned stands there. A sentence of the abstract is concerned if it states the yes or
      counts it. If the rerun gives in its place a yes that this rule keeps in the results, the
      abstract's sentence is: "This depends on how missing episodes are scored: with `<rerun>`, which
      fills in `<n>` episodes, `<the yes>` is no longer established. The results say what that rerun
      gives instead." `<the yes>` is "the lead of `<arm>` over `<arm>`", "practical equivalence", "the
      decline", "the rise" or "H4b". The full sentence, with the other classification, the number of
      episodes filled in and their causes, stands in the results. If several reruns take the same yes
      away and only some of them fall under this rule, each is named with its own words. In every other
      case the abstract, where the sentence concerned stands there, has the sentence "This depends on
      ..." in full.
  - A rerun whose test could not have rejected is no evidence of dependence. A test of a rerun is of
    this kind if the smallest p-value it can give with the pairs it has (7.2) is above its `α`. If the
    main analysis gives a yes that the rerun does not give, and the only reason is one or more tests of
    this kind, the sentence "This depends on ..." is not printed for that yes. In its place stands, in
    the abstract too, where the sentence concerned stands there: "This could not be checked with
    `<rerun>`: with `<n>` pairs, that test could not have rejected, whatever the differences were. Its
    estimate was `<x>`." If the estimate lies on the other side of the value tested, the sentence ends:
    "Its estimate was `<x>`, on the other side of `<zero | δ | -δ>`." `<x>` is the rerun's own
    statistic for the test that could not have rejected; if there are several, each is given with its
    scale. If a test of the rerun that could have rejected did not, or if another condition of the yes
    fails in the rerun, the sentence "This depends on ..." is printed as usual. Where several models or
    reruns have the same number of pairs, one sentence names them all, with each estimate. The results
    table marks every such rerun "could not have rejected", also where the main analysis gives no yes.
    No sentence of the paper calls a result robust to such a rerun, or counts it among those that
    agree.
  - If the main analysis gives a yes and a rerun has no pair left, the sentence in the same place
    is: "This could not be checked with `<rerun>`: no pair was left for it." The results table marks
    every rerun without a pair left "no pair left", also where the main analysis gives no yes.
- **Scope.** Confirmatory sentences carry the scope of section 1: "these trained policies, on the
  held-out test store-windows of the same assortment, in the simulator they were trained in". No
  sentence generalises from these policies to the training procedure (7.2; D-0062, as carried by D-0077).
- Every number appears with its interval, the number of pairs and, for PPO, the 10 seed values,
  except the crossings of categories R and M (8.5), which are printed as point estimates and named
  as such. There is a second exception (D-0379). The ten values by training seed of a result by
  source (S10) are printed for every source or for none: for none as soon as a source that has items
  has fewer than ten. Those of S14 are printed only if the items that S14 leaves out are none or at
  least ten, each counted once over all test worlds. A row without them says: "the ten values by
  training seed are held back, because the group has fewer than ten items", or, for a larger group,
  "the ten values by training seed are held back, because those of a group with fewer than ten items
  would follow from them". Beside it stands on how many of the ten training seeds the difference has
  the sign of its mean. The count is taken from the unrounded values. A seed at exactly zero is on
  neither side; if fewer than ten seeds have a value, their number is given. The row adds: "This
  count shows the direction and not the size: one seed can make most of the mean."
- **No "long-horizon" claim** (prof-advisor G1 M2). The SKUs are independent (env_spec D-0035), list
  prices are statically optimal by construction, and the horizon that matters may be about a lead time
  plus a shelf life rather than 180 days. So the paper does not call the problem long-horizon. It
  describes the store as "50 independent single-item pricing-and-ordering problems over 180-day
  episodes". If Hari wants the term in the title (Q-021), evidence must be registered before the
  freeze. That would be a reference planner with its lookahead cut to lead time plus shelf life,
  compared with the full-horizon planner on dev worlds.

**Why `δ` = 0.05.** It is 5% of the profit improvement that the reference planner, which knows the true
parameters but is not shown to be optimal (4.5), gets over the naive rule.
That is a judgement, made before any data, of the smallest gain for which a retailer would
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
  - 7.8's sensitivity records;
  - 7.5's S15, and 8.6's check that no arm's play changed along the unit-cost directions, each with
    a test on constructed inputs.

  The tests include the test of 7.2 on constructed inputs whose answer is known:
  - symmetric null data, where the rejection rate must not exceed `α` beyond Monte Carlo error;
  - all-positive differences, which must give `p = 1/2^n` exactly, including a case in which every
    difference is equal;
  - a monotonicity check that the interval of 7.2 is an interval;
  - 8.4's two scales, on constructed curves with symmetric noise added to every difference, so that
    no slope is a rounding residue. Each must print its sentence of 8.6:
    - a mean difference constant in currency while `D` doubles: "declined" on the level's own scale
      only, with the one-scale sentence;
    - a mean difference that halves together with `D`: "declined" on the nominal scale only, with the
      same sentence;
    - a mean difference that falls while `D` falls faster: "rose" on the level's own scale and
      "declined" on the nominal one, with the sentence for opposite changes;
    - a mean difference that falls on both scales: "declined";
  - 8.4's pair rule, on a curve with one pair undefined at one middle level, and on one with a missing
    training seed at one level.

  These tests are code tests on constructed inputs. They are not runs of the study, and no number
  from them is a result.
- The lead freezes it (`./h freeze add analysis --paths analysis/...`) before T3.7 starts.
- The confirmatory numbers come from that frozen code. A later change to it is an amendment (section
  12). Where this protocol leaves a detail of the analysis open, the code's reading of it is on a
  list, `docs/review_responses/T3.7b-expected.md`, with its place in the code. prof-stats confirms
  the list before the freeze, and the decision that records the freeze gives the file's sha256. A
  reading only fills a gap: where the code and this text differ, the text holds and the code is
  repaired. A reading that settles how a confirmatory statistic, its pairs or its test is worked out
  does not go on the list but into this text, by an amendment before the freeze. A reading that is
  found after the freeze is a deviation (section 12).
- The final analysis run (T7.2) recomputes every confirmatory number from all official inputs. An
  earlier analysis run (T3.8, T4.8, T6.3) must give identical numbers for identical inputs.
- **Task text** (prof-stats G1 B1). Under D-0081 the protocol governs where a task's text differs.
  Until Q-024, these tasks' texts should become:
  - **T3.7a:** "The analysis code implements 7.2's test, 7.5's families and alphas, 8.4's slope and
    outermost-level tests on both scales with its pair rule, 7.6's equivalence
    tests and wording classes, 7.1's uniqueness key and world-family check, and 7.8's records. It
    passes 7.7's tests on constructed inputs, and is frozen as `analysis` before T3.7."
  - **T3.8:** "One registered analysis run, using the frozen analysis code, produces the confirmatory
    tests of 7.2 for every family of 7.5 whose blocks are closed (10.3) and, from closed blocks only,
    the descriptive summaries of 7.3 and the secondary analyses of 7.5, and registers each headline
    number as a claim." The interquartile means and bootstrap
    intervals it names are descriptive (7.3) and decide nothing.

### 7.8 What H2 and H1 can detect (prof-stats M7; G1 M1)

For H2, the figures come from S7's dev runs of the frozen arms, made as official runs (7.1); for H1,
they rest on prompt tuning, which is not repeated, so they are not claims (13.2).

**H2, recorded before T3.7** (prof-stats G1 M1), for C2.1 and C2.2:

- **The dev pairs.** S7's dev runs give the 30 evaluator pairs (6 dev worlds, seeds 1000 to 1004)
  with PPO's 10 final seeds and both frozen classical arms. These runs exist before any test run.
- Let `σ̂_d` be the standard deviation of the 30 paired differences `NS̄(ppo,p) - NS(heuristic,p)`, or
  `- NS(pto,p)`. Every standard deviation divides by `n - 1`.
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
  reached (9.6), and 2.80 is `z_0.975 + z_0.80`: one-sided 0.025, with 80% power. If 9.6's second use
  changes the number of pairs, its decision gives the figure again for the new `n`, and the paper prints
  that one. After a late raise of the cap `n` is the number of pairs on which 9.6 has the tests made.
- **It is printed as a function of `σ_d` as well**, as a short table of MDE against `σ_d`. H1's
  table of the detectable difference against `σ_d` is arithmetic on 7.8's formula and no data. The
  final analysis run writes it, and it is printed without the mark on the estimate. The estimate is
  weak: with `n_e = 2` and seed 1000, the dev pairs behind `σ̂_d` are 2 distinct pairs (1 after cut
  5), each played up to 9 times with different prompts. Its between-world part, which dominates on
  `P_LLM`, rests on 2 worlds (prof-stats n2).
- **At 6 pairs the formula does not apply.** The exact test then rejects only if all six differences
  are positive, so H1's power there is the probability of six positive differences. The paper says so
  instead of printing an MDE.
- It is recorded as a decision and printed next to H1. A "not supported" with a large MDE reads as
  uninformative, not as evidence that the arms are alike. Where no number can be printed, the
  interval beside the result carries this, and the paper claims neither that the difference is small
  nor that the design was sensitive.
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

  How the three are read. Widths are in `x`. Part 1 is `1.96 s_i` in both directions, with `s_i` the
  standard error of the log elasticity (env_spec 5.2, step 1). In parts 2 and 3 each alternative
  estimate counts `abs(ln(alternative / selected))` in the direction in which it lies. Part 3 has two
  alternatives, the own-item estimate and the department's `beta_d`. An alternative of the wrong sign
  counts as an infinite width downwards. An item whose price equals its reference price on every fitted
  day has no own-item estimate, so only `beta_d` is compared; T2.4 reports how many such items there
  are. An infinite end lies beyond every level, and the rule below then adds its maximum of three
  levels.

  The envelope's end in that direction is the **median over those SKUs** of these per-SKU widths.
- **Why the median, and why only drawn SKUs** (prof-stats N-M4).
  - A maximum over 50 SKUs would be set by the worst-identified one, for example an own-item estimate
    with almost no price variation.
  - The median describes a typical SKU's uncertainty.
  - Band-edge and wrong-sign SKUs have no draw in the simulator (`r = 1`, env_spec 5.2), so the
    data's uncertainty about them describes an estimate the simulator does not use.
  - T2.4 still reports every SKU's widths, the 80th percentile and the maximum, and whether each
    estimate rests on own-item or pooled variation and how much price variation it uses
    (lab-calibration). An estimate rests on its own item's prices if the item's own weight,
    `1 - Var(beta_i given beta_d) / omega_d^2`, is at least one half, and on the department's
    otherwise. T2.4 gives the number of `data` SKUs that rest on the department's beside the count
    of `data` SKUs. It gives the same number for the drawn SKUs, beside their count, and the number
    of drawn SKUs whose department has `omega_d` at its floor (env_spec 5.3, item 7), the last over
    departments with at least five chosen items. Where D-0329 keeps one of these numbers out,
    because it would show the number of a group of one to four SKUs, the report leaves it out and
    says only whether more than half of the drawn SKUs rest on their department, if five SKUs or
    more are drawn. These counts set nothing: no label, level or draw changes with them. If more
    than half of the drawn SKUs rest on their department, the paper says beside the envelope: "More
    than half of the SKUs behind the elasticity envelope rest on their department, and their
    standard errors are probably too small. The envelope may therefore be too narrow, and a level
    just beyond it may still lie within the data's uncertainty."
- **If no SKU is drawn,** the elasticity family has no statistical envelope. The rule below adds no
  level to it, and each of its levels is labelled "no statistical calibration envelope: no SKU's
  elasticity is drawn". In every case the number of drawn SKUs is reported beside the envelope's ends.
- **For demand level**, the same construction is applied to each item-store of the train-and-dev
  stores, for all 50 SKUs, at the middle of the dev window (env_spec 5.1). Under the zero-inflated form
  all three parts read `α_i + log(1 - π_i)`, as env_spec 5.1 says, because zeros of suspect days that
  are kept go into `π_i`. Part 3 compares the level with the one under the unpooled elasticity fit;
  levels are not pooled, so there is no department-pooled level. The end is the median over these
  item-stores.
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

The result is recorded as a decision and sealed with the shift worlds before G2.
Levels are numbered from nominal outwards, so an added level never renames another.

**Why keep the existing levels.** Replacing them with three levels spread out to a distant end would
lose the resolution near nominal, where a break-even is most likely, and could remove the old
innermost level. The spread rule of 3.5 is tied to that level.

**The label.** Each level is labelled "inside" or "beyond" its family's envelope. The one exception is
elasticity when no SKU is drawn, whose label is given above. The label names the envelope by its kind
(D-0155, which supersedes D-0120 and D-0125 in this wording only;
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
  Lead time shows at day 0 in `pipeline`. H* reads that field by formula (4.10), and so does the
  trained arm's action decoder (4.3, D-0258). The trained policies' network holds it at its fixed,
  empty value (4.3), so the network meets the lead-time shift only through its consequences: later
  arrivals and emptier shelves. The exception is if T3.6's record of the frozen configuration shows a
  feature that carries stock on order and is not held.
  - Wherever the groups are reported, lead time up is marked "visible at day 0 to the heuristic and to
    the trained arm's order formula, which both count the stock on order; to the trained policies'
    network only through its consequences" (D-0271). 8.6's sentence says the same.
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
- **One set of pairs for each family-direction** (D-0349). A base pair enters if, at every level from
  0 to `J`, `D > 0` and both arms' `NS̄` exist. The curve, the slope tests and the outermost-level
  tests all use that set, on both scales, and so do 8.5's tests at `J` and the bootstrap of `s*`. The
  pairs left out are listed and counted, with the level and the reason. The rule reads the anchors and
  which episodes exist, never the size of a difference.
  - S5's imputations for missing episodes (7.1) are applied before this rule, at the level's own scale,
    and are carried to the nominal scale by `D_{p,j} / D_{p,0}`.
  - `NS̄(ppo)` may rest on fewer than 10 training seeds at some level. Such pairs are listed, and S5's
    repeat takes only the pairs with all 10 at every level. Otherwise a change of seeds along the curve
    could look like a slope.
- **The curve.** `A_j = Δ̄(ppo, heuristic)` at level `j`, from the per-pair differences
  `d_{p,j} = NS̄(ppo,p,j) - NS(heuristic,p,j)`. Its points are descriptive; their intervals come from
  7.2 at the unadjusted 95% level.
- **The second scale** (D-0349). `d°_{p,j} = d_{p,j} · D_{p,j} / D_{p,0}`: the same difference in
  profit, divided by the base pair's `D` without shift, whatever the level. `A°_j` is its mean over
  the pairs. The two scales are the same at `j = 0`. The curve `A°_j` is printed beside `A_j`, with its
  own intervals. At every level the paper also prints the mean and the largest of `D_{p,j} / D_{p,0}`
  and the ratio of the summed gaps, `Σ D_{p,j} / Σ D_{p,0}`. One pair with a small `D_{p,0}` can dominate
  a mean on this scale, so 5.4's small-gap pairs at level 0 are listed beside this curve.
- **The nominal comparison is C2.1, and only C2.1** (prof-stats B2).
  - H4's condition 1 is H2's classification of C2.1, on all of `P_test` (seeds 0 to 9), at H2's `α`
    of 0.0125. It is computed once.
  - The curve's `A_0` serves the slope, the locations and 8.5's categories only, never condition 1.
    When 8.7 uses seeds 0 to 4, `A_0` uses those seeds; when it uses 0 to 9, `A_0` is C2.1's own
    statistic, unless the pair rule above leaves a pair out.
  - So H2 and H4 cannot classify the nominal comparison differently.
- **The slope.** For each base pair `p`, `γ_p` is the least-squares slope, with intercept, of
  `d_{p,j}` on `x_j` over `j = 0..J`. Because least squares is linear, the mean of the `γ_p` is the
  slope of the curve `A_j`. `γ°_p` is the same slope of `d°_{p,j}`, on the same `x_j`. Condition 2 is
  the one-sided test of 7.2 on the values `γ_p`, that their mean is below zero, and the same test on
  the values `γ°_p`, each at `α = 0.025/9`; it holds only if both reject. H4a (section 1) is this pair
  of tests together with its upper side, that the means are above zero, at the same `α`.
- **The outermost level.** Condition 3 is the one-sided test of 7.2 on the values `d_{p,J} - δ`,
  that `A_J` is below `δ`, and the same test on `d°_{p,J} - δ`, each at `α = 0.025/9`; it holds only
  if both reject. One level is pre-named, the outermost, so no test looks across levels (prof-stats
  M3).
- **What asking for both does** (D-0349).
  - *To the error rate:* each claim needs two level-`α` tests to reject together. If the claim is
    false, at least one of the two nulls is true, so the claim is made with probability at most `α`
    (an intersection-union test). `k` and `α` do not change. A result on one scale only is never
    counted as a decline or a rise; if it were, the rate could reach `2α`.
  - *To power:* it can only fall. With powers `π1` and `π2`, both reject with probability between
    `max(0, π1 + π2 - 1)` and `min(π1, π2)`.
  - *To the reading:* not rejecting on both scales is not evidence that the advantage is stable.
- **`δ` on the two scales.** On the level's own scale, NS at level `j` is normalised by that level's
  own oracle gap, so `δ` corresponds to a different amount of profit at each level. On the nominal
  scale it is the same amount at every level: 0.05 of the pair's gap without shift. The paper prints
  the mean oracle gap in currency at every level, so a reader can translate `δ` into profit
  (prof-stats N-M3).

- **Printed for every level of every family-direction** (D-0350). These are descriptive and decide
  nothing:
  - the means of `D`, of `D_{p,j} / D_{p,0}` and of `D_h / D`;
  - how loose the hindsight bound can be: `(hindsight_bound - profit) / D_h`, with `profit` that of
    hindsight's own episode, a feasible plan, and the number of SKUs by bound method: `dp` (exact),
    `mip`, `lp` and `trivial`. A trivial bound is investigated before the figure is read;
  - a ceiling, in expectation, on what a better reference planner could add: `Σ (bound - J_oracle)` over
    the SKUs the oracle did not plan exactly, divided by `Σ D`, both over the pairs. On one realised pair
    the oracle can fall short by chance. The ceiling includes the value of perfect information, so it is
    never an estimate of a shortfall. It is printed on two sets, with the number of SKUs in each: the
    SKUs not planned exactly at that level, and the fixed set of those not planned exactly at one or
    more levels of the family-direction. Only the second is compared across levels;
  - 5.4's figures on what `D` is made of. Where the shares by kind of plan change along the levels, part of
    a change in `D` can be the planner's and not the shift's. The paper says so beside the curve on the
    level's own scale (D-0355).

### 8.5 Outcome categories

Each family-direction that ran and has at least one pair left falls into exactly one category. One that
ran with no pair left falls into none, and the summary counts it apart. Locations use point estimates
and are descriptive. Every "established" uses a test at `α = 0.025/9` at the outermost level `J`, and
only there. The categories and their tests read the level's own scale, the primary metric. The
category that the curve `A°_j` would give, with the same tests, is printed beside each in the table
of curves. If it is another one, the results say after the sentence on the category: "Measured
against the same pairs' gap without shift, this curve would be in the category
`<the other category's name in the table below>`." It decides nothing. A pair's difference has the
same sign on both scales, so the two can differ only through how the pairs are weighted. The sign of
a point is above zero, or at or below zero.

| Category | Condition | What is reported |
|---|---|---|
| **B** break-even within range | C2.1 supports `ppo`, `A_0` is above zero, and some `A_j` with `j >= 1` is at or below zero | `s`: the zero of the straight line between the last positive level and the first level at or below zero, on the `x` scale, reported in the family's factor of 8.1. "Reversal established" is added if the test that `A_J` is below zero rejects |
| **N** no break-even within the range | C2.1 supports `ppo`, `A_0` is above zero, and every `A_j` is above zero | the curve. "Advantage established at the outermost level" is added if the test that `A_J` is above zero rejects |
| **R** established ahead at the outermost level but not without shift | C2.1 does not support `ppo`, and the test that `A_J` is above zero rejects | `s`: the first point-estimate crossing from at or below zero to above zero, interpolated in the same way, or that there is none. The trained policy was not established ahead without shift, and was established ahead at the outermost level |
| **U** no advantage established at zero shift; break-even undefined | C2.1 does not support `ppo`, and that test does not reject | the curve. Any point-estimate crossing is noted as "not established" |
| **Z** no advantage at zero shift on the curve's own pairs | C2.1 supports `ppo`, and `A_0` is at or below zero | the curve; no break-even is defined |
| **M** non-monotone | the point-estimate curve over `j = 0..J` changes sign more than once (overrides the categories above) | every crossing, and no single break-even |

- **Of C2.1 the categories read the classification alone; H4's support also needs `Δ̄(C2.1) >= δ`
  (section 1, condition 1).**
  The two answer different questions, and the paper reports both:
  - a family-direction can fall in B without H4 being supported, when the point-estimate curve crosses
    but condition 2 or 3 is not established;
  - it can be supported while in N, when the advantage declined and fell below `δ` but stayed
    positive;
  - 8.6 fixes the sentence for each combination.
- **Uncertainty in `s`** (descriptive, for category B only). In each resample of the bootstrap of 7.3,
  `s*` is computed by the same rule:
  - 0 if the advantage is already at or below zero at nominal in that resample;
  - "beyond the range" if the curve does not cross within it.

  The 95% interval of `s*` treats "beyond the range" as larger than any level. The share of resamples
  that are beyond the range is reported. In a resample the first crossing is used. A quantile that
  falls on "beyond the range", or between a level and it, is printed as beyond the range.

### 8.6 The sentences the paper uses

The angle-bracketed fields are filled from claims.

- **B:** "Under `<family>` moved `<direction>`, the trained policy's advantage over the tuned heuristic
  reached zero at an estimated `<s>` (95% interval `<lo>` to `<hi>`; in `<q>` of bootstrap resamples it
  did not reach zero within the range)." If H4 is supported for it, the paper adds: "The decline, and
  the advantage at the outermost level falling below `<δ>`, were both established, against each
  level's own reference gap and against the gap without shift."
- **N, H4 not supported:** "Within the pre-registered range of `<family>` (`<nominal>` to `<extreme>`),
  the trained policy's advantage over the tuned heuristic did not disappear. This bounds the simulator
  error the finding tolerates only within that range. It says nothing about larger errors or about
  real stores."
- **N, H4 supported:** "Under `<family>` moved `<direction>`, the trained policy's advantage over the
  tuned heuristic declined and fell below `<δ>` by the outermost level (`<extreme>`), against each
  level's own reference gap and against the gap without shift, but stayed positive throughout the
  pre-registered range. We do not claim that it reached zero."
- **Whenever C2.1 is supported but `Δ̄(C2.1) < δ`,** the sentence of every family-direction that has
  a pair left is preceded by: "The nominal advantage was itself below `<δ>`, the smallest difference
  of interest, so H4's question of when it disappears does not arise. The curves below are
  descriptive."
  - If only the second estimate of condition 1 is below `δ`, the sentence is instead: "On the episodes
    it completed, the trained policy's nominal advantage was `<estimate>`, at least `<δ>`. With the
    `<n>` episodes that it lost to its own errors scored at its lowest result, it was
    `<second estimate>`, below `<δ>`. We therefore do not count the advantage as one of practical size,
    and H4's question of when it disappears does not arise. The curves below are descriptive."
  - The same holds in S4 for `ppo` against `pto`, with its own scores. In S5's rerun of H4b with
    `NS_h`, condition 1 reads that rerun's own estimate, or its own two if `ppo` lost an episode to
    its own errors. This sentence is not printed for the rerun. If the rerun changes H4b, the
    sentence on it names the condition that changed (7.5).
- **R:** "Without shift, the trained policy was not established ahead of the tuned heuristic
  (`<C2.1>`). Under `<family>` moved `<direction>` it moved ahead from an estimated `<s>` (a point
  estimate, given without an interval), and was established ahead at the outermost level." If the curve
  is above zero at every level, the sentence is instead: "Without shift, the trained policy was not
  established ahead of the tuned heuristic (`<C2.1>`). Under `<family>` moved `<direction>` its
  estimated advantage was above zero at every level, so there is no crossing, and it was established
  ahead at the outermost level."
- **U:** "Without shift, the trained policy was not established ahead of the tuned heuristic, and it
  was not established ahead at the outermost level of `<family>` moved `<direction>`. No break-even is
  defined."
- **M:** "The advantage changed sign more than once across `<family>` moved `<direction>` (at `<s_1>`,
  `<s_2>`, ...; point estimates, given without intervals). We report the curve and give no single
  break-even."
- **Z:** "On all test pairs the trained policy was established ahead of the tuned heuristic without
  shift (`<C2.1>`), but on the pairs of this curve its advantage without shift was not above zero
  (`<A_0>`). No break-even is defined for `<family>` moved `<direction>`."
- **H4b supported, in M or Z:** the sentence is followed by: "On this curve's pairs the decline, and an
  advantage below `<δ>` at the outermost level, were both established, against each level's own
  reference gap and against the gap without shift."
- **The outermost level** (8.5). If the test that `A_J` is below zero rejects, B's sentence is followed
  by: "At the outermost level the tuned heuristic was established ahead." If the test that it is above
  zero rejects, N's is followed by: "At the outermost level the trained policy was established ahead."
  If it does not reject, N's is followed by: "At the outermost level the trained policy was not
  established ahead, so that its advantage remained there is an estimate and not an established
  result." If the test for the heuristic does not reject, B's is followed by: "At the outermost level
  the tuned heuristic was not established ahead." In Z, M and U, too, the sentence for whichever of
  8.5's two tests rejects is added.
- **No pair left:** "No pair of `<family>` moved `<direction>` was left, so there is no result and no
  category." These family-directions stay in `<n_run>`, and `α` stays at 0.025/9.
- **H4a, for each family-direction** (D-0084, D-0349). Both slopes and both intervals are always
  printed:
  - both lower tests reject: "As `<family>` moved `<direction>`, the trained policies' advantage over
    the tuned heuristic declined (slope `<γ>` per unit of shift size against each level's own
    reference gap, 99.4% interval `<lo>` to `<hi>`; `<γ°>` against the same pairs' gap without shift,
    99.4% interval `<lo°>` to `<hi°>`)";
  - both upper tests reject: "...rose (...)";
  - no test rejects on either scale: "...did not change by an amount the design could establish
    (...)";
  - **in every other case,** where one scale alone established a change or the two established opposite
    changes: "Measured against each level's own reference gap, the
    trained policies' advantage over the tuned heuristic `<declined | rose | did not change by an
    amount the design could establish>` as `<family>` moved `<direction>` (...). Measured against the
    same pairs' gap without shift, it `<declined | rose | did not change by an amount the design could
    establish>` (...). `<verdict>` At the outermost level the reference gap was `<mean D_J/D_0>` times
    its size without shift." The verdict is one of two:
    - one scale only: "A change was established on one scale only. That does not show that the two
      scales differ, and we do not say that the advantage declined or rose."
    - opposite: "The two scales established opposite changes, so we do not say that the advantage
      declined or rose."
  - Where condition 3 holds on one scale only, the paper adds: "At the outermost level the advantage
    was established below `<δ>` on `<that scale>` only, so H4b is not supported here."

  These sentences stand whatever H2 shows. When a classical arm is ahead at nominal, "advantage"
  means the signed difference, and a rise means the trained policies close on the heuristic or pass
  it.
- **Summary:** "Of the `<n_run>` family-directions that ran, of nine planned, the advantage was
  established to decline in `<n_down>` and to rise in `<n_up>` (H4a). In `<n_one>` one scale alone
  established a change, and in `<n_opp>` the two established opposite changes. H4b was supported for
  `<n_H4>`. By category, `<n_B>` showed a break-even within the range, `<n_N>` none within the range,
  `<n_R>` an advantage established at the outermost level but not without shift, `<n_U>` no advantage
  established without shift or at the outermost level and `<n_M>` a non-monotone curve."
  - **Added to both summaries and to the counts by group:** "`<n_Z>` an estimated advantage at or below
    zero without shift on the curve's own pairs" to the categories, when it is above 0; and after them,
    when it is above 0, "and `<n_0>` had no pair left and so no result".
  - **Every count is given twice** (D-0161; prof-advisor G1 r6 M-A, prof-stats G1 r6 M1, prof-rl G1
    r6 minor). The summary gives each count over those that ran and over the ones among them whose levels
    move no input in the frozen held set `C` (4.3), and names the ones left out: "Leaving out
    `<excluded>`, whose change may partly be built into the design (section 4.3), the advantage was
    established to decline in `<n_down'>` and to rise in `<n_up'>` of `<n'>`, in `<n_one'>` one scale
    alone established a change, in `<n_opp'>` the two established opposite changes, and H4b was supported
    for `<n_H4'>`. By category, `<n_B'>` showed a break-even within the range, `<n_N'>` none within
    the range, `<n_R'>` an advantage established at the outermost level but not without shift, `<n_U'>`
    no advantage established without shift or at the outermost level and `<n_M'>` a non-monotone
    curve." At the G1 values, under the registered layout, the one left out is lead time up.
    Family-directions that did not run are named beside the summary, with the decision that cut them
    (10.9).
  - The counts are then given for each of the three groups of 8.3, with lead time up marked as 8.3
    says. Each group's count is given with the number of its family-directions that ran:
    - the three family-directions visible at day 0;
    - the two visible during the episode;
    - the four visible only through price moves, or never.
- **The untrained-input share beside each curve** (D-0159). Beside each family-direction's curve, the
  paper prints PPO's untrained-input share at each level (4.3, 5.1). It shows how often, at that level,
  an input was outside what that policy's own training had covered, for example stock left to age longer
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
  - **For lead time only,** two of its sentences are replaced, and the clause in square brackets is left
    out (D-0258, D-0353).
    - "The trained policies hold those inputs ... they read" becomes: "The trained policies hold those
      inputs at their fixed values (section 4.3), so their network meets the shift only through its
      effect on the inputs it reads; their action decoder counts the stock on order by formula, as the
      tuned heuristic does (D-0258)."
    - "Part of any decline here is therefore built into the design" becomes: "Part of any change here, in
      either direction, may be built into the design: both arms set their order targets for a lead time
      of one day, and how much each loses by it was not measured."
  - If T3.6's record of the frozen configuration shows that a feature not held carries stock on
    order, the lead-time sentence also names it: "The policies also read stock on order through `<feature>`, which varied in
    training."
  - The clause in square brackets is used only where H*'s formulas read the inputs (4.10). They read
    `pipeline`, `holding_rate`, `order_fee`, `disposal_rate` and every `on_hand` age bin, but not
    `pricing_regime`.
  - **For lead time,** `<inputs>` is "the stock on order (`pipeline`)". `<reason>` is "every lead time
    in training is one day, so no order is ever outstanding when the policy observes the store". The
    paper prints `ppo-ref`'s transfer gap at +6 (8.8) beside it.
- **Beside both elasticity directions, whatever the outcome** (prof-or T3.1 r2 M1): "The tuned heuristic
  corrects its sales and sets its prices with the elasticity in its books, which this shift makes wrong
  and which it does not relearn. Part of the change in the advantage may come from that assumption, and
  not from how the trained policy adapts." After it: "The mean price relative to list was `<x0>`
  without the shift and `<xJ>` at the outermost level for the trained policies, and `<y0>` and
  `<yJ>` for the heuristic. An arm whose price did not move may score well here only because it
  already priced high or low." The share of SKU-days priced above list is printed at each elasticity
  level too.
- **Beside both elasticity directions, if 13.5's rule on assumed elasticities applies** (D-0479): "For
  the `<n_edge>` SKUs set at a band edge, the level without shift is our assumption and not the
  estimate. So a break-even here, or the lack of one, is a distance from what we assumed and not from
  what the sales suggest."
- **Beside H2's result, in the body, if the same rule applies** (D-0479), the paper prints a second
  time, on the level's own scale:
  - `A_0` to `A_J` of elasticity down, against the tuned heuristic (8.4) and against `pto` (S4), each
    with its 95% interval. `A_0` is the same comparison as C2.1 or C2.2 on this curve's pairs; H2 is
    decided by C2.1 and C2.2 alone, with their 97.5% intervals;
  - S10's split by source of C2.1 and C2.2, and of both curves at the outermost level;
  - `ppo-ref`'s transfer gap at the outermost level (8.8).

  They are the same figures, so they need no run and no test, count once in `N` (7.5), and decide
  nothing about H2. A figure that is missing, because its runs were cut (10.9) or no pair is left, is
  named there as missing, with the reason.
  - **Beside them stands:** "These levels put the policies trained on the assumed price response into a
    store with a weaker one. They weaken the response of all 50 SKUs by the same factor, down to
    `<s_b at J>` times it, and do not put each SKU at its own estimate. With the suspected stockout days
    kept, the fitted response of the two larger departments is weaker still. So these levels do not
    cover all that the sales may say. `ppo-ref` shows, at the outermost level only, with three training seeds
    and as a secondary result, what a policy trained at the weaker response does. No run trains a
    policy at the estimates themselves."
  - **Then, for each arm of H2 that the policies are ahead of** (7.6), the first of these that applies,
    by the point estimates on the level's own scale (D-0510):
    1. `A_0` is at or below zero: "On the pairs of this curve the estimated difference from the `<arm>`
       was not above zero even without the shift (`<A_0>`), so the curve cannot say whether the lead
       rests on the price response that we assumed."
    2. From the first level at or below zero on, every level is at or below zero: "The estimated lead
       over the `<arm>` was gone at `<s_b>` times the price response that we assumed (`<A_j>`, 95%
       interval `<lo>` to `<hi>`). By this estimate the lead rests on that assumption." It names that
       first level. If its interval includes zero: "The interval includes zero, so this is an estimate
       and not an established loss of the lead."
    3. Some level is at or below zero and a later one is above it: "The estimated difference from the
       `<arm>` changed sign more than once as the price response weakened (`<A_1>`, `<A_2>`, ...). The
       lead was not found at every weaker response, and we give no single point at which it ends."
    4. Every level is above zero: "The estimated lead over the `<arm>` stayed above zero at all `<J>`
       levels. At `<k>` of them the 95% interval includes zero. That does not show that the lead would
       hold at the price responses that the sales suggest." If `<k>` is 0, its sentence reads "At none of
       them does the 95% interval include zero."

    A level without a result is named, and the sentence then speaks of the levels that have one. If the
    whole curve has none, the sentence is: "The levels with a weaker price response have no result
    (`<reason>`), so we cannot say whether the lead over the `<arm>` rests on the price response that we
    assumed." If the nominal scale (8.4) leads to another of the four, or in the second to another first
    level, that one's sentence follows with its own figures, after "Measured against the same pairs' gap
    without shift:".
  - These words were written for the fit named in D-0469. If another takes its place, they are held
    against the new record by a decision, before any arm plays its worlds.
- **Labels.** Every location `s` carries its two labels (D-0155):
  - inside or beyond its family's envelope, worded by its kind (8.2): "the statistical calibration
    envelope" or "the assumed range", naming the classes beyond, if any (D-0120), or 8.2's label for
    the case that no SKU is drawn;
  - its train-world spread label (3.5), with the count at zero shift.
- **The cost family** is always called "books that misstate the unit cost" (8.1).
- **Beside both unit-cost directions, whatever the outcome** (D-0309): "No arm can see this shift,
  so on each pair every arm prices and orders exactly as it did without it, and only the costs are
  counted again. The reference planner alone knows the true cost. An arm's profit is its profit
  without the shift, less `<s_c>` times the cost of goods, spoilage, disposal and holding it had
  there. An arm for which these costs are lower, because it sells fewer units at higher prices or
  throws less stock away, does relatively better where the books understate the cost, and relatively
  worse where they overstate it. Measured against the gap without shift, a change in the advantage
  here comes only from the arms' habits. Measured against each level's own gap, it also comes from
  the change in that gap, which at the outermost level was `<mean D_J/D_0>` times its size without
  shift. Neither shows that an arm adapted. Without the shift these costs were `<x>` per episode for
  the trained policies and `<y>` for the tuned heuristic, of which `<x_w>` and `<y_w>` were spoilage
  and disposal. The trained policies charged on average `<p>` of list price and the heuristic `<q>`,
  and `<a>` and `<b>` of their SKU-days were priced above list." At `s_c` = 3/7 it adds: "At this
  level the true cost lies above the list price of every SKU with a book margin below 30%, so every
  unit of those SKUs sold at or below list price loses money, and selling fewer of them is itself a
  gain."
  - It is not used for `ppo-ref`, which was trained inside the shift.
  - The figures come from `episodes.jsonl` at zero shift, and the mean price from the official
    trajectories. Each is a mean over the pairs of the curve (8.4), `ppo`'s over its training seeds
    first. The costs are the sum of `cogs`, `spoilage_cost`, `disposal_cost` and `holding_cost`. The
    mean price is the grid multiplier charged, averaged over SKU-days; beside it stands the share of
    SKU-days that open with nothing on hand, on which a price has no effect (in the trajectory,
    `sales`, `spoiled` and `on_hand_end` are all 0). The share above list is `above_list_sku_days`
    divided by `sku_days` (5.1). The mean prices and shares that the elasticity text gives at a
    level are worked out in the same way from that level's episodes, on the same pairs.
    `<mean D_J/D_0>` is each pair's `D` at the outermost level divided by its `D` without shift,
    averaged over the pairs of the curve. Beside the curve of another pair of arms (S2, S4) this
    text, and the one on mean prices above, name those two arms.
  - The analysis checks the identity, to within 0.01 USD, on every pair of every arm that plays both
    the level and the same pair without the shift. The reference planners and the arms that call a
    model are left out. A pair on which a policy-as-code arm met its time limit in either of the two
    episodes is listed and left out. If the check fails on any other pair, the analysis stops: an
    arm saw the shift, or a run is wrong. It then prints the arm and the pair and no profit, and the
    stop is resolved as 7.1 says.
- **The two unit-cost directions are not two separate pieces of evidence.** On the scale of the gap
  without shift, both slopes come from the same difference in costs between the two arms, with
  opposite signs, on every pair that both directions keep. The paper counts them as two of the nine
  tests and says this wherever it counts how many directions declined or rose.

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
- **Who may use shifted train or dev worlds** (env_spec response P4). Only three kinds of run:
  - `ppo-ref`'s training;
  - the bite check of 8.9, in the pilot;
  - T2.6b's count of what `Q_max` bounds (env_spec P07, D-0361). It draws prehistories, plays no arm and
    writes no episode record.

  No tuning loop, development run, other pilot run or other arm may. The integrity-auditor lists every run whose
  episode records carry a shift factor on a train or dev base, at each arm freeze and before T6.1.
  Any run outside these three kinds is a deviation (section 12).

  The task that needs such a world makes it with `storegym.world.moved`, the function that also makes
  the sealed shift, variant and constrained-regime worlds, from the base world as T2.6 wrote it and at
  a level that T2.6's extension-rule decision records (8.2). The run records the base world's hash,
  the factor and the level.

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
  "Mean order quantity" is two figures, side by side, here, in the next point and in the report on test
  worlds below: units a SKU-day, with the days without an order, which moves with the volume, and units
  an order, which moves with the batch. A family "changes neither" if the mean price and both of these
  are the same as at nominal (D-0495).
- **What may come from the planner and not from the shift** (D-0355). A shift can change which kind of
  plan the oracle plays on a SKU (4.5), as when a longer lead time makes the exact plan too large to
  compute. Its mean price can move for that reason alone. So the same two figures are also printed over
  the SKU-pairs planned exactly at both levels, with their number, and beside them the number of SKU-pairs
  whose kind of plan changed. The report on test worlds below does the same.
- **What it may change: nothing.** A family that changes neither is reported as "did not change the
  oracle's behaviour on dev worlds". It still runs, the grid is not changed, and H4's `α` stays at
  0.025/9.
- **Why it may not drop a family.** It shows whether the reference planner's actions move, not whether
  the arms are disturbed.
  A shift that leaves the oracle's actions unchanged still changes what the trained and
  tuned arms observe, so it can still move the advantage curve, which is RQ3's question. Six dev
  worlds at one seed are also too thin to remove a pre-registered test.
- **It creates no forking path.** No compared arm runs in it.
- **The reference arms' own check comes before it.** T3.3a starts with `naive`, `oracle` and
  `hindsight` at nominal (10.1, D-0356). `naive` and `hindsight` do not run on shifted dev worlds:
  `shift-v1` gives the same figures on the shifted test worlds (8.4).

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
- **Which model answers, and from where** (D-0504). T4.3's decision names four things for each model: its
  exact ID, the one serving provider, and the names of model and provider under which the pilot's
  replies came back. `configs/llm/<arm>.json`, the configuration of every arm for which a model is
  called, at test or before it, carries the four from attempt 0 on: for the prompts, for practice with
  its reflections and for the loop of 9.8. The arm's freeze takes them over. No attempt changes them,
  and any later change is a deviation (12). A reply under another name counts as served by another
  model or provider (9.4, 10.4), until a decision shows from the provider's own documents that it is
  the same model. Such a decision holds for calls made after it. A reply logged before it stays unused
  (D-0513). Only T4.3's pilot, which finds the names, calls a model without them.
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
    The notes start empty in every episode. A reply that parses always replaces them, with empty notes
    if it gives none. On a whole-day fallback (9.4) the notes last written stand (D-0244).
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
| transport error: an HTTP error status, a refused or dropped connection, or a rate-limit response | one retry after 30 s. If the retry brings no reply, by a second transport error or by a timeout, whole-day fallback. If it brings a reply, that reply is handled like any other, a refusal or an unreadable reply included (D-0209) | `fallback_days_transport`, only when the retry brings no reply |
| timeout: the request was accepted, but no complete reply came within 600 s | whole-day fallback, no retry. This is the model's behaviour (long reasoning), not an outage, and never counts towards an infrastructure failure (10.4). The one exception is a timeout of the retry after a transport error, which is counted in the row above (D-0209) | `fallback_days_timeout` |
| the reply as a whole cannot be parsed | whole-day fallback; no repair turn and no retry | `fallback_days_parse` |
| refusal (provider refusal flag or finish reason) | whole-day fallback, even if the text that came with it would parse (D-0244) | `fallback_days_refusal` |
| some SKU fields unusable, or some values clipped | as env_spec section 14.2 says | `fallback_sku_fields`, `price_clips`, `order_clips`, from env_spec's counts. `fallback_sku_fields` counts unusable or missing fields, not SKUs, on days whose reply parsed: a SKU with neither a usable price nor a usable order adds 2. A whole-day fallback adds nothing to it and is counted under its own name only (D-0244). The two clip counts are the SKU-days that env_spec 6 clips, as the view's flags show them: the allowed price range, the constrained regime's rule and the capacity headroom. They mean the same for every arm (D-0178) |
| an order above Q_max | set to Q_max by the wrapper, then clipped like any order (env_spec 14.2). The set-down is not a clip | `order_qmax_setdowns` (5.1), not one of the end-of-episode summary's eight counts (D-0178) |
| notes over the cap (9.3) | cut to the longest start that is within the cap, by the wrapper's count (env_spec 14.2) | `notes_truncations` |
| a call served by a model or provider other than the frozen one | the episode is an infrastructure failure (10.4) | `served_model_mismatches` |

**Other arms.**

- **Policy-as-code** output is model-written. If its policy raises an exception, returns an action
  outside the action space, or takes more than 5 seconds on a day, that day gets a whole-day fallback,
  counted as `fallback_days_exception`. The runner also writes `fallbacks.jsonl` in the run folder: one
  line for each such day, with `world_id`, `eval_seed`, `day` and `cause`, which is `time`, `exception` or
  `action`. The file is written even when it is empty (10.8).
  - **The policy's process** (env_spec 14.5). The runner keeps the clock, from sending the morning
    to receiving the answer. An answer that comes after the 5 seconds is thrown away, and the next
    morning is sent once it has come. If none has come after 60 seconds, the runner ends the
    process. Loading the file belongs to no day and has the same 60 seconds.
    - The first time in an episode that the process ends, by the runner or by its own doing, or
      sends back what is no JSON, that day and the next get a whole-day fallback, and on the morning
      after them a new process plays on, with an empty state and the same seed. The second time,
      that day and every later day get one, and no new process is started. A file that cannot be
      loaded is tried once more, at once and in a new process. If that fails too, every day left
      gets a whole-day fallback, and in the loop of 9.8 the attempt is a crashed one. A load that
      failed is none of the two ends, whether it was the first of the episode or that of the new
      process after an end (D-0467).
    - `SystemExit`, and every other exception that is no subclass of Python's `Exception`, is an end
      of the process by its own doing if the policy raises it on a day (D-0467). Every other exception
      costs that day alone. While the file is loaded, either is a load that failed.
    - The cause is `time` on a day whose 5 seconds ran out and on every fallback day that follows
      because the runner ended the process after the 60 seconds. Where the process ended by its own
      doing or sent what is no JSON, the cause of that day, however long it took, and of the
      fallback days that follow from it is `exception`.
    - JSON of a wrong shape or type is an action outside the action space, on that day only. After
      an answer that is no JSON the runner ends the process.
    - If the system ends the process, for want of memory for instance, 10.4 holds in the first
      attempt. If the system ends it in a retry, whatever ended the first attempt, that counts as
      the policy's own doing: the retry goes on under the rule above and its episode is scored. What
      a retry plays on the days before the first attempt ended is 10.4's. The
      runner learns from the ledger that it plays a retry: a RETRY 10.4 note (7.1), filed before the
      run began, names this arm and this episode. It writes the note's sequence number into
      `result.json`, or null. In the loop of 9.8 the rule above applies at once. "The system ends
      it" means: by a signal that the runner did not send.
- **Arms without model-written code** (`naive`, `heuristic`, `pto`, `ppo`, the bounds). An
  exception, an action outside the action space, an answer that is no JSON or has the
  wrong shape or type, or the end of the arm's process by its own doing, is the
  programming error env_spec section 6 says it is: the run fails. It is not an
  infrastructure failure, and the episode in which it happened is not retried (10.4). That
  episode is reported as not completed, and no fix brings it back: a changed arm
  is a deviation (12). The run's other episodes, finished or not started, are played in a new run, as
  10.4 says (D-0260, D-0358).
  The runner sets these arms no time limit. If the system ends the process, 10.4 holds. The code of
  a language-model arm, as distinct from the model's reply, falls under this bullet too.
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
  - **A dev world without a gap, or with a small one** (D-0426, D-0507, D-0513). A dev world on whose pair
    `D` is 0 or less or small by 5.4 (below 0.1 times the median of `D` over that world's seeds 1000 to
    1004), or on which that median is 0 or less, is passed over in this order, for the evaluator and
    for the guard below, before attempt 0 is played. So
    `naive` and `oracle` play the guard's pairs before attempt 0 too. The evaluator's places are filled
    first, and a world that was passed over does not come back. If the order ends before the guard has
    its two worlds, it has those that are left. If none is left, no prompt is played before this text has
    been changed (12). A repair that changes a `D` later moves no world (4.5). The paper names the worlds
    that were passed over.
- **The keep rule** (4.2) uses `c` = 0: an attempt is kept if its mean paired improvement over the
  kept prompt, on the evaluator's pairs, is positive and the second condition of 4.2 holds.
  - **Why `c` = 0.** With 2 episodes no threshold could tell a real prompt improvement from noise, and
    one large enough to guard against noise would keep nothing. That would leave H1's
    comparison facing an untuned prompt.
  - **What it costs, stated plainly** (prof-stats N-M2). A zero threshold keeps a truly worse attempt
    whenever its noise exceeds its deficit, close to half the time for small deficits. After 8 steps
    the kept prompt can sit below attempt 0. That error lowers the prompted arm's score, which
    **favours H1**. v1.1 said `c` = 0 could not sandbag the prompted arm. That was wrong. The second
    condition of 4.2 refuses some further attempts, better and worse ones alike. Refusing a better
    one favours H1, and C3.2 too. The number it refused is printed here, with `m_i` and the mean of
    the `e_e` of each. They show what was refused, not how the later attempts would have gone.
- **The guard against a degraded prompt.** Before the prompt is frozen, the kept prompt and attempt 0
  are compared on fresh dev pairs that tuning never used:
  - the next 2 dev worlds in `h(llm-dev, world_id)` order after the evaluator's, with seed 1030;
  - the kept prompt is frozen only if its mean paired difference over attempt 0 on these pairs is
    positive. Otherwise attempt 0 is frozen;
  - if no attempt was kept, there is nothing to compare, and attempt 0 is frozen.

  The guard is itself noisy: 2 pairs. But it is symmetric between the two prompts, and it reduces the
  systematic drift that 8 noisy keeps can produce. It does not remove the bias toward H1. The
  paper prints both prompts' guard scores, the evaluator scores (every figure from tuning in this
  section stands in the form of 13.2, with the runs' IDs), and this paragraph's statement of the
  bias, next to H1. The paper also prints the kept prompt's mean gain over attempt 0 before the tail
  (4.7) on the guard's pairs. It decides nothing.
- **What is broken off here,** an attempt or an episode of the guard, waits and is played on (4.2, 10.4;
  D-0427). Only the test of 10.4 can make such an attempt a crash, or leave a pair of the guard out, and
  then for both prompts.
- **Cost.** The guard adds 4 episodes per model: 2 prompts on 2 pairs. They are in the projection of
  9.6.

### 9.6 The cost rule (applied at T4.3, and once more before `llm-v1`)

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

**The rule is applied a second time** (D-0487), because an attempt of 9.5 may change what a day costs.

- **When.** After every arm of `llm-v1` is frozen or is reported as not run (10.4), and before the first
  official run of `tier1-v1`, since 10.1 has these arms frozen by then. Only if Hari has released
  `tier1-v1` early (10.1) may it come later. In both orders it comes before the brief lists `llm-v1`
  (7.1), the transfer set or `sft-v1`.
- **What it adds up.** The cost of all language-model work still to do is worked out again, with each
  arm at the mean booked cost per day of its frozen version: from the episodes of its guard, or of its
  evaluator if no guard was played, and for `llm-A-practice` from its practice episodes. An iteration
  of `pac` still to come stands at T4.3's cost.
- **What it cuts.** If that exceeds 90% of the cap still unspent, cuts 1, 3, 6 and 7 are applied one at
  a time, in this order, from the step reached at T4.3 on, until it fits. Cut 5 would save nothing by
  then, and cuts 2 and 4 are not open, since T4.3's decision closed the list (7.5, 10.9). No earlier cut
  is taken back.
- **What it decides.** The step is recorded as a decision, and the pairs of `P_LLM` are those that it
  gives. The calculation reads no score. Hari may raise the cap in place of a cut. His decision comes
  before the first official run of `llm-v1` and says which test scores had been read.
- **A raise that comes after a test score** (D-0511, D-0517). If any score or profit of an official test
  run had been computed when Hari raises the cap, whatever he raises it for and whenever (at T4.3's
  decision, while prompts are tuned, at this decision or after it), H1, H3 and H5 are tested on the
  pairs of the step that the calculation of this decision gives with the cap as it stood before the
  first such raise, and that step decides which of them are confirmatory. The further pairs are played,
  and the results on all pairs are printed beside it as secondary. An episode's record holds its
  profit, so all this holds from the first official test episode on that has ended.
  - **What that calculation holds.** Everything booked by then counts against that cap, and of the work
    still to do only that for the arms that T4.3's decision keeps. If the raise came with T4.3's
    decision or before it, the calculation goes on from the step that T4.3's calculation gives with that
    cap. It then leaves out, for the arms that this step drops, what was spent after that decision and
    what is still to do.
  - **The list, if the raise came with T4.3's decision or before it.** 7.5's list for H3 has only the
    comparisons that T4.3's calculation gives with that cap; the others are played and are secondary. A
    prompted model that the raise kept stays on the list of H1 and of C5.2, because one model more can
    only make these harder to support. It is tested on the same pairs as the other models. For each such
    model the results print beside H1: "`<model>` stayed in this comparison only because the budget was
    raised with test results known (`<decision ID>`). That can only make H1 harder to support. A finding
    that `<model>` is ahead of these policies was made possible by that decision, and should be read with
    that in mind."
  - **If that step is cut 7,** cut 6 has been applied before it, so H3 and H5 are descriptive. H1 is not
    tested: its comparisons stay on 7.5's list as not supported, and the results of what is played are
    secondary (13.2).

**While prompts are tuned,** the same calculation is made before each round of attempts from round 1 on,
before the guards and before the first practice episode, with the cost per day of the version kept so
far. An arm that has played nothing yet stands at the cost of its model's version kept so far, or else
at that of T4.3. The calculation cuts nothing. If it changes the step that would be reached, Hari is
told before that work starts. If not even cut 6 would fit, nothing more is spent until he has decided
(cut 7).

- **The loops go in rounds** (D-0511). Round `i` is attempt `i` of every prompted model, in sorted order
  of name, and it ends before round `i + 1` starts. An attempt that waits (10.4) holds up the others
  too, and a loop that has ended is passed over. The guards of all the models are one round, in the
  same order, after the last round of attempts.
- **A round that has begun is played to its end** by every model, whatever its attempts turn out to
  cost. No calculation is made inside it; what it cost counts in the next one. Money stops it only at
  the API cap itself (10.5). If Hari does not raise the cap then, the loop of every prompted model ends
  there, no guard counts, and attempt 0 is frozen for each of them (9.5).
- **Who makes the calculation.** run-operator makes it, and its result goes to the lead and to Hari and
  not to the author of the prompts. It is no reason to leave out, change, delay or refuse an attempt;
  only cut 7 stops work.

**At cut 7 only the cap is left to decide** in these two uses, since the models are fixed (7.5). If Hari
does not raise it while prompts are tuned:

- **Before a round of attempts,** the largest number of attempts that fits, the same for every prompted
  model, takes the place of 8 (D-0511). It is worked out from the same costs, with the pairs of cut 6,
  every guard, the practice episodes and the iterations of `pac` kept in the sum, and anew before each
  later round. It may rise again, to 8 at most, and if it falls he is asked again. If no further round
  fits, the loop of every prompted model ends with the version kept so far.
- **Before the guards or before practice,** that work is left out as 10.4 says under "Tuning and
  practice", the guards for all models alike, and the calculation is made again for what is left.

The paper names every attempt, guard and practice run that was left out for this, and says which way it
leans: a prompt that lost attempts or its guard favours `ppo` in H1, `pac-A` or `pac-B` in H3 and
`sft-small` in C5.2; a practice arm that is not run counts against C3.1, and a loop of `pac` that ended
at the cap against C3.2 or C3.3. If he does not raise it after the last freeze, `llm-v1` is not started
and is reported as not run (10.5); `P_LLM` is then cut 6's for `sft-v1`, and H5 is descriptive.

The paper gives these steps (4.8), and says that fewer pairs make it harder to show that `ppo` is ahead of a
model and also that a model is ahead of `ppo`.

**The cap is not lowered with a test score known** (D-0517). Once any score or profit of an official
test run has been computed, the API cap is not lowered before `llm-v1` and `sft-v1` have ended or are
reported as not run. Otherwise a lower cap could take pairs from H1, H3 and H5 after a look at results.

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
  episode and is not tuned. Its time limit, its limit on output and its reasoning setting are fixed
  with the prompt, before the first practice episode, and take the place of 9.4's 600 seconds here
  (D-0513). Its input is the wrapper's end-of-episode summary of that episode
  (env_spec 14.2, D-0149) and the current playbook, and nothing else. Its output is the new
  playbook, at most 2,000 tokens. If the call ends in a timeout or a refusal (9.4), or brings no text,
  the playbook stays as it was.
- A practice episode that was broken off, and a reflection call that transport errors left without a
  reply or that another model or provider than 9.1's served, wait and go on as 10.4 says under "Tuning
  and practice". The next episode starts only after them.
- The sixth playbook is frozen with `arm:llm-A-practice`.
- **What the summary shows** (D-0149). The episode's accounting at book values, as means per day,
  for the store and for each SKU, with the counts of 9.4. The counts of 9.4 are given in
  the bands of 9.8. env_spec 14.2 lists the fields.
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
  reports beside C3.1 (10.10, T6.0). It also reads the five playbooks before the frozen one, and in
  all six it looks for a rule that changes a price or an order on a numbered day of the episode, on a
  date or after some number of days, since the mean multiplier of a SKU can then give the length away.
  What it finds is reported beside C3.1 and has no other consequence, unless it is a hit on the list
  above (D-0483, D-0508).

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
  - the last attempt's diff and its results: whether it was kept, and if not, which condition of 4.2
    it failed, and, if it was scored, its mean NS and NS per world;
    if it crashed, the clause it broke or the type and message of the error, without
    paths; if the reply was no complete file, which of these it was (no complete file, cut off at the
    limit on output, no reply within the time limit, a refusal), and the form asked for, in words fixed
    before iteration 0; and for each episode its fallback days by cause.

  Nothing that the loop tells the model about an episode is a count or a sum over its days (D-0465).
  Money and units are means per day; `peak_stock_value` (5.5) stays a peak, and store-days are not told.
  Fallback days, by cause, clips, and the SKU-days on which a price differs from the day before are
  given as a band of the episode days or SKU-days: none, up to a tenth, up to a half, more than a half,
  all. The bands of clips and price changes are over all episodes together, and the band of price
  changes takes the place of 5.5's rate. Every other figure is given to two decimals. This does not keep
  a file from probing for the length, by changing what it does after some number of days, or by raising
  its stock step by step so that the peak grows with them. So at the freeze the kept file and the diffs
  of all attempts are read for anything by which a file does something else from some morning on, or lets
  a quantity grow with the days played (D-0508; 10.10, T6.0), and T4.8 reports what is found. If the kept
  file does what 4.7 forbids, that is a deviation (12), as a hit in a playbook is (9.7): the file is
  frozen and played as it is, and the paper names it beside C3.2.
  The score of a refused attempt makes this quicker: a file that plays the kept one and changes what it
  does from some morning on scores the same as the kept one if the episode ends before that morning,
  and we accept this because a loop that is told only that an attempt was refused would hold this arm
  back (D-0468).

  Its output is one complete new `policy.py`. The file is scored by the tier-1 evaluator, and the keep
  rule of 4.2 applies, with `pac`'s threshold from the table there.
- The instruction may state the demand model's form, without coefficients (4.8, 9.2).
- **What a complete file is** (D-0466). A fence is a line that begins with three backquotes, spaces and
  tabs before them aside. A reply with exactly two fences has one closed block, and what stands between
  them is the file. The words around it are ignored, logged, and never shown to the model in a later
  call. A reply without a fence is itself the file if Python can parse it and it defines at its top
  level `make`, the function that the runner asks of every arm's file. Any other reply, and any that
  was cut off at the token limit, is no complete file. The instruction says so, and that no line of the
  file may begin with three backquotes. The rule is the same for `pac-A` and `pac-B`.
- One call per iteration, plus one retry for a transport error. A reply that is not a complete file is
  a crashed attempt, and a call that ends in a timeout or a refusal (9.4) counts as such a reply. If
  transport errors leave the call without a reply, or if another model or provider than 9.1's served it,
  the iteration waits and the call is made again, as 10.4 says under "Tuning and practice".
- **The settings of the call** (D-0508). Its time limit, its limit on output and its reasoning setting are
  fixed with the instruction, before iteration 0, by one rule for `pac-A` and `pac-B`. They take the
  place of 9.4's 600 seconds here.

**What the file may do.**

- It is Python using only numpy and the modules named below.
- It has no file, network or simulator access, and it reads only the observation passed to it.
- Before it is scored, each file is checked on its syntax tree against an allow-list: imports only
  of numpy, math, statistics, itertools, functools, collections, dataclasses, typing, bisect and
  heapq; no name or attribute that begins with two underscores, except `__init__`; no open, exec,
  eval, compile, input, globals, locals, vars, getattr, setattr or delattr; no numpy function that
  reads or writes files, no numpy.ctypeslib, and no assignment to an attribute of an imported
  module; of `numpy.random` only `default_rng`, and never without an argument or with `None`. A file
  draws random numbers only from a generator made with the arm's seed, alone or together with
  constants or the number of days it has played. The names that env_spec 14.5's static check refuses
  belong to this list. A file that fails is a crashed attempt, and the model is told which rule it
  broke. The run folder keeps every file the model wrote, and the run's record lists for each its
  sha256, the check's verdict and, if it failed, the rule it broke. The instruction prompt gives the
  model this list in full before iteration 0, together with 9.4's rules for its file (the 5 and the
  60 seconds, the one new start, and what is played on a fallback day), the keep rule of 4.2 with
  both its conditions, and 4.7's rule against end-games. Neither the instruction nor what the loop
  says of an attempt tells how long 4.7's tail is, or on which days it lies.
- The file then plays in a process of its own (env_spec 14.5), and the runner keeps the 5 seconds a
  day. While it is loaded and while it plays, that process is refused every import beyond the
  standard library and numpy, and every attempt to open a file other than the policy file itself and
  those of the Python installation, a network connection or another process. A refusal is a crash in
  the policy's own code (9.4). Tests show it with files that try each of these. If the file cannot
  be loaded, for a refusal or any other reason, that is a crashed attempt too (4.2).
- Two crashed attempts have the same reason (4.2) only if the check refused both files under the
  same clause of the list above, or both could not be loaded and raised the same type of error, or
  both passed the 60 seconds while loading, or neither reply was a complete file, or the request was
  itself the cause both times (10.4). A file refused
  under several clauses has the first of them, in the order of the list, as its reason.
- Until a file has been scored, no version is kept, and the model is given its last file. The first
  one that is scored becomes the kept version, whatever its score, and takes attempt 0's place in
  4.7's comparison. 4.2's rule on attempt 0's hash holds for the file of iteration 0, whether it can
  be scored or not, and the sha256 of the file that takes its place is recorded in that iteration's
  run. If no file has been scored when the loop ends, the arm is reported as not run, with the
  reasons.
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
  - the secret part of the world key is drawn, and its hash recorded and pushed, after Hari has
    approved env_spec 13's rule and before T2.4's first run that reads M5 sales or prices (D-0309);
  - env_spec 5.2's check before G2 (T2.4) after T2.6 has written the train and dev worlds (D-0304);
  - T2.5a's share check, and any decision it leads to, before T2.6 writes the first world, since the
    perishable case (env_spec P42) stands in every world file and the check reads none;
  - the gate of the T2.9 end-game probe (4.7) is open before any tuning loop or the pilot: the probe
    passed, or the reviewed decision of 4.7 is recorded;
  - T3.3a, the pilot, after T2.12 and before T3.5 and T3.6 (below);
  - T3.6 after T3.3, since the tuning metric needs the oracle;
  - T3.7 after T3.7a, the frozen analysis code (7.7);
  - T3.7 after T4.3's decision (9.6), since the brief's lists of `tier1-v1` name the arms that it keeps
    (7.1), or after Hari's release;
  - T3.7 after 9.6's second decision too, or after Hari's release; the brief lists `llm-v1`, the
    transfer set and `sft-v1` only after that decision, in either order;
  - T3.7a's H2 sensitivity record (7.8) after T3.6, since it reads S7's dev runs of the frozen arms;
  - every arm frozen before any official run on test or shift worlds (below).
- **Before T2.4 reads any M5 sales:** the margin band P30 is recorded, as env_spec 5.2 step 0 says
  (3.5). The integrity-auditor checks this order at G2.
- **The Phase 2 pilot, before any tuning** (D-0073). It is the cheapest experiment that could show
  the study has little to find.
  - **When** (D-0081; prof-or G1 M2, prof-rl G1 M2, integrity-auditor G1 M1). Only after all of
    these:
    - the simulator freeze (T2.12, `sim-v1`);
    - the gate of the T2.9 end-game probe (4.7) is open: the probe passed, or the reviewed decision
      of 4.7 is recorded;
    - T3.1 (the heuristic) and T3.3 (the oracle and `oracle-list`) have delivered code that passed
      review.

    And before T3.5 and any T3.6 tuning loop. Running on the frozen simulator means the heuristic's
    attempts 1 to 5 are made on the same simulator as its attempts 6 to 30, PPO's 30 and the test
    worlds. Any later simulator change is a bug under 10.6, which stales them.
  - **What.** Registered dev runs on the dev evaluator's 30 pairs (6 dev worlds, seeds 1000 to 1004):
    - **first, in registered runs of their own, one or more for each arm: `naive`, `oracle` and
      `hindsight`,** at nominal. No compared arm plays a dev world before these runs are on file, their
      report below is written and the question of time in 4.5 is settled by a recorded decision that
      names the projection (D-0356);
    - then `oracle-list`;
    - `heuristic` at attempt 0, then attempts 1 to 5 under 4.2's rules, each of them a `tune` run.
      These are the first five of its 30 attempts, not extra ones. Its loop continues from attempt 6
      in T3.6, so the budgets stay matched;
    - the bite check of 8.9: `oracle` alone on shifted dev worlds, reported and never acted on.
  - **What these first runs report, always** (D-0356):
    - `D` and `D_h / D` by pair, with `D_h = J_hindsight - J_naive`;
    - a ceiling, in expectation, on what a better reference planner could add: `Σ (bound - J_oracle)`
      over all SKUs the oracle did not plan exactly, divided by `Σ D`, with the number of those SKUs and
      the split by kind of plan (4.5) beside it. It includes the value of perfect information, so it is
      never called an estimate of a shortfall;
    - every SKU on which `naive` earned more than the oracle, with the amount;
    - `D` by SKU, and 5.4's figures on what `D` is made of, the count of plans with a markdown step of
      zero only as the next point allows.

    The report has no threshold. It changes what the paper says about the reference planner, and
    nothing else: not the planner, the normaliser, an arm or a budget. The planner is reopened only by
    a validity failure (D-0288).
  - **Who may see the figures by SKU** (D-0289, D-0356). They use true parameters, so run-operator or
    calibration-analyst makes the tables from `by_sku.jsonl` (5.1), in a file of their own.
    - From the first dev world until every arm that an author tunes is frozen, that author opens neither
      those tables, nor `by_sku.jsonl` of any dev run, nor any other file in the run folder of a dev run
      of `oracle`, `oracle-list` or `hindsight`. The evaluator's code reads what it needs.
    - T3.3a's owner is such an author. So run-operator or calibration-analyst also starts the dev runs of
      those three arms, and makes every other figure of this section, 8.9 and 13.5 that reads their run
      folders.
    - The authors get `D` and `D_h / D` by pair, 5.4's pooled shares, without its count of plans with a
      markdown step of zero, and those other figures, which are pooled over SKUs. No brief, report, decision
      or note that reaches an author gives a figure by SKU, or says which safety factor, markdown step, cap
      or number of days the reference planner chose on a dev world. The pilot's report says that this count
      is held back.
      Run-operator or calibration-analyst keeps the dev pairs' count in the file of the tables by SKU, and
      it is printed only when every arm that any of these authors tunes is frozen.
    - If a validity failure has to be traced, run-operator or calibration-analyst traces it, and gives
      the planner's author a case that shows it on a constructed world.
    - Nothing blocks a breach. At each arm's freeze the integrity-auditor searches the logs of every
      session of that author's agent, commands and output both, for `by_sku`, for the name of the tables'
      file, for the run IDs of those three arms' dev runs, and for commands that read a whole run folder
      or several at once. The auditor files what it finds, and from what date the logs reach back. An
      opening is a deviation (12), and the paper calls
      this a rule of conduct.
  - **What it gives,** recorded with run IDs:
    - the pricing share on dev, `PS_dev` (5.6), beside the oracle's own `NS_h`;
    - the heuristic's dev score after attempt 5, `NS_dev(heuristic)`: the mean NS of its kept version
      on the evaluator, with its within-world bootstrap interval (7.3). It carries the winner's-curse
      label of S7, since it is the best of up to six versions on the same pairs it was chosen on
      (prof-stats G1 m1);
    - the heuristic's `NS_h` on the same pairs;
    - `D / J_oracle` by pair (5.6);
    - H*'s capacity-clip rate for each version run, by shelf-life class (4.10);
    - H*'s unstocked share by class (`U_c`, 13.5), and for perishables whose mean daily sales over the
      prehistory are under 1 its estimate by 30-day block, as a ratio to the first block, which needs no true parameter (4.10);
    - the number of unstocked SKU-days on which a case was expected to pay (`e_c`, 13.5), for short and
      medium life: always, whatever the size of the departments, and before 13.5's spoilage sentences are
      printed (prof-or, ledger event 2769). Run-operator counts it in a registered run on attempt 0's 30
      dev episodes, the ones `WR_c` reads. The unstocked SKU-days are those that
      `unstocked_sku_days_by_class` counts (5.1). Whether a case was expected to pay is read from the
      plain second version of the class (`experiments/tests/plain_hstar.py`), with attempt 0's `θ`,
      started afresh in each episode and played beside the arm, which needs observations only: the second
      value that its method `case` returns at that morning's estimate, what one case earns, is more
      than 0. A day on which no case pays but a second look is due is not in `e_c`. On every SKU-day the
      two must ask for the same price and, after the cap `Q_max`, the same order. If finished episodes
      are replayed for this, which 10.4 otherwise forbids, the run is of kind `dev` and is no tuning
      attempt (4.2), its episodes and store-days are listed apart in the budgets table (13.1), every row
      of `episodes.jsonl` must equal attempt 0's, `run_id` apart, and no new score is read. If a row
      differs, or the two versions differ on any SKU-day, no `e_c` is reported and the difference is. The
      count is made again only after a decision names the cause. Without an `e_c`, 13.5 gives no reason,
      and the paper says so;
    - the store realism quantities of 13.5, `RGM` and `WR_c`, for `heuristic` at attempt 0, each with
      its descriptive bootstrap interval (7.3), with `naive`'s and `oracle`'s beside them (D-0117,
      D-0118; prof-stats G1 r5 M3).
  - **What each result triggers**, fixed now:
    - **always:** every number above is reported in the paper as a dev-world pilot;
    - **always:** 13.5's margin and spoilage sentences, each chosen by its fixed bounds;
    - **if `NS_dev(heuristic) >= 0.9`:** the paper says that a lightly tuned heuristic closed most of
      the gap to the reference planner on dev worlds, so H2 had little headroom relative to it, and
      the abstract says so (13.5). The trigger reads the point estimate, and 13.5's sentence says so;
    - **if `PS_dev <= 0.1`:** the paper calls itself an ordering study with markdowns, or what 13.5
      puts in its place, and the abstract says so (13.5, D-0074).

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

- Official episodes form six blocks: (1) `tier1-v1` without `pac-A` and `pac-B`; (2) `pac-A` and
  `pac-B` in `tier1-v1`; (3) `llm-v1`; (4) `shift-v1` without the arms that call a model; (5) the
  language-model transfer set (8.10); and (6) `sft-v1`. A block is finished when every episode on its
  brief's list has a completed record that counts or is excused by 7.1's stop 4. After a budget
  stop, or where the guard refused a start (10.5), as the runner's record of the refusal shows, an
  episode is excused only once Hari has declined, in a signed note that names the block, to raise
  the cap.
- The integrity-auditor closes a finished block by a note in this ledger; where 10.8 has a closing note
  for the block, it is that one. After that none of the block's episodes is played, except under
  10.6, or to replace a finished record that was removed or changed (10.4) or whose run is set aside
  there; a replaced record needs no new closing note, since none of the note's entries changes.
- **The closing note.** Its first line reads:
  `CLOSED <block> | list=<sha256 of the brief's list> | excused=<none, or <episode>:<cause>,...>`, with
  the causes of 7.1's notes, `not-run` for an episode that 10.5 leaves unplayed, and `file-removed`,
  in place of the last attempt's cause, for one whose file somebody removed or changed (10.4). There
  an episode is
  written `<arm>/<world ID>/<evaluation seed>/<training seed, or ->`. In a note of 7.1 the arm stands
  in `arm=` and is left out. The world ID alone tells the pricing regime, the variant and the shift
  level. The cause is `programming-error` if any attempt at the episode ended by one (9.4), whatever
  came after it, and otherwise that of the episode's last attempt. Attempts in runs that 10.6 made
  stale do not count for this. If a decision made the episode missing, or else if one gave the cause
  of its last failure (10.4), that decision's ID follows the cause: `<cause>+D-<number>`. Where none
  of the causes fits, the word is
  `other`, and it needs a decision's ID. 7.1's conditions for an arm's own errors and for a removed
  file read the cause and
  not the decision. If a block has more than one closing note, the last one counts only if each
  after the first ends in `| after=D-<number>`, naming a decision filed before that note which says
  what it corrects and whether any score or profit of the block had been read. Without it the
  analysis stops. If any had been read, that decision needs Hari's approval (12), and the outcomes
  under every closing note are printed beside each other. That one had been read is shown by the
  decision, or by the ledger if an analysis run that gives scores or profits of the block had begun
  before the later note and did not refuse; either is enough. 7.1's checks give none, so a run of
  them does not show it. A test of 7.5, 7.6 or 8.5 then counts as rejecting only if it rejects under
  each of them. Where they differ the paper says beside the result, in the abstract too where the
  comparison is there: "The record of missing episodes was corrected after a score or a profit had
  been read (`<decision>`). Under the closing note of `<date>` the result is `<classification>`, and
  under that of `<date>` it is `<other classification>`. We claim only what holds under every note."
  The same holds for every yes that is read from an estimate, an interval or a rerun: H4's condition
  1 (section 1) needs its estimates to be at least `δ` under each of them; a rerun of S5 or S15, or
  the second seed, gives a yes only if it gives it under each; a pricing claim holds for a source
  (S10) only if it does under each; and a secondary interval is said to exclude zero (7.6) only if
  it does under each, on the same side. For 13.4 no model may be established ahead under any of
  them. A sentence on a rerun (7.6) that the abstract has under one of them stays there, with one
  exception: if it gives a lead or a rise to the arm that 7.5 names first, which the main analysis
  does not give, it stands in the abstract only if it would under each. The category of 8.5 is that
  of the last note, and any other is named beside it.

  A closing note that was corrected before any score or profit of its block had been read binds
  nothing, here or below, and is not one of "each of them". If a comparison reads several blocks
  that have more than one closing note, "each of them" means every combination of one note from each
  block. A closing note under which the analysis stops has no outcome. It is named with the reason.
  What it says of an episode's cause still binds: the outcome with all of its entries that differ
  from those of the last note, taken together, is one more of those above. An entry is left out of
  this where the records of the episode's runs show another cause or a completed episode that
  counts, by the exit code, the `infrastructure_failure` flag or the status that the harness
  recorded, as the integrity-auditor's check of the notes found. Such records cannot contradict
  `file-removed`; only the search of 10.4 can.

  If 10.6 reopened the block, this holds for the closing notes after the last reopening; earlier
  outcomes, if any were computed, are printed as those before the repair. For an episode of a run
  that stayed (4.5), what an earlier note said still binds: if a later note says otherwise, the
  outcome with all entries of that earlier note that still bind, taken together and on the repaired
  scores, is one more of those above. For such an outcome, here or in the paragraph above, the
  paper's sentence says "with the entries of the closing note of `<date>`" in place of "under" it.
- No score, no comparison and no summary of profits on test or shift worlds is computed before every
  block that it reads is closed. 7.1's checks print no score and are not held back, since a block
  cannot be closed without them. H2 reads block 1; H1 blocks 1 and 3; H3 blocks 1, 2 and 3; H4 blocks 1
  and 4; H5 blocks 1, 3 and 6. Every other result waits for the blocks it reads.
- The analysis code refuses an official record unless the run is of kind `analysis`, and computes no
  statistic of a family before every block that it reads is closed. The paper gives the number of
  analysis runs that read official records.
- No campaign's design depends on another campaign's test results.

### 10.4 Infrastructure failures

- **What counts:**
  - loss of the machine or process;
  - out-of-memory or disk failure;
  - a provider outage, meaning transport fallbacks (9.4) on more than a tenth of the episode's days, at
    any length: more than 18 of 180. The days need not be consecutive. The runner stops the episode on
    the first day past that limit and writes no record of it, so no profit is on file when the retry
    is decided. It does the same at a served-model mismatch. Both rules read the call's event and the
    served names, never the profit (D-0248, D-0264);
  - a served-model mismatch.
- **What does not count:** timeouts, parse failures and refusals are the model's behaviour (9.4).
  They never make an episode an infrastructure failure, however many there are (prof-stats M5). The
  one exception is a timeout of the retry after a transport error, which counts as transport (9.4,
  D-0209).
- **What happens:**
  - the episode that was being played is retried, with the same seed, inside the same campaign
    (4.1). How often, and what happens to the run's other episodes, is said below. Leaving a retry
    out needs a decision that gives the reason and what was on file, reviewed by prof-stats and the
    integrity-auditor and approved by Hari, as 7.1 has it for a stop, and it is reported. A model
    that its provider no longer serves is the ordinary case;
  - **The days that were played stand.** In an official run the runner keeps, on disk and day by
    day, every answer it has received in the episode that is being played, and for policy-as-code
    every fallback day with its cause and every end of the process (9.4), and no profit. There is
    one file for each episode, and it stays with the run. A retry of such an episode gives the arm
    the same mornings from day 0, so that its state is rebuilt, but up to the last day with an
    answer or a fallback on file it plays what is on file, whatever the arm answers now. From the
    next day on it plays the arm's answers. For an arm that calls a model, the next point says from
    which day on its calls are new. Before its first day it copies what it will play from file into
    its own file, so that a further run finds all of it, however early this one ends. The same holds
    for an episode that a budget stop broke off, when it is played again (10.5). The first attempt
    means here the run that the note cites (7.1). If that run's files show that it ended before it
    had such a file for the episode, the latest run before it, not stale, that has one takes its
    place; if none has, the episode is played from day 0, and no file counts as lost. Finished
    episodes of an arm that plays several in a run are not played from file when the run is played
    again after a failure; they are played anew and must come back identical, as below.
    - For an arm that calls a model, what is on file is its call log. A day is on file once its call
      has ended as 9.4 counts it: with a reply, or as a timeout or a transport error for which no
      reply came. The runner hands that outcome to the arm's code without a call, checks that the
      prompt has the logged hash, and stops if it has not. A day whose call had not ended is asked
      anew. After a served-model mismatch the calls are new from the day of the mismatch on. After
      any other end of a run, a provider outage and a budget stop included, they are new from the
      first of the last transport fallbacks, those that no reply and no timeout (as 9.4 counts it)
      followed, and if there are none, from the first day that is not on file. The fallbacks before
      them stand, and no day with a reply is asked again. Transport fallbacks from file go on
      counting towards the outage limit above, so that no scored episode has more than a tenth of
      its days lost in this way. The retry's own call log carries the lines from file too, each with
      a charge of 0 and the ID of the run that made the call. `api_calls` and the tokens count them,
      `calls_from_file` in `result.json` says how many they are, and `cost_usd` is what the retry
      itself booked.
    - For policy-as-code, the 5 seconds of 9.4 are not measured on the days played from file. A
      process that ended on one of them in the first attempt is ended there again and started again
      as 9.4 says. If it ends on such a day only now, or gives no answer within 60 seconds, a new
      one is started on the next morning. That adds no fallback day and is not one of 9.4's two
      ends, and the result gives the number of such days.
    - The result gives the ID of the first attempt, the number of days played from its file and the
      number of those on which the arm now answered otherwise. For an arm without model-written code
      any such day stops the campaign until its cause is found. If the cause is the machine or a
      library, the retry's record counts and the number is reported; a bug in frozen code falls
      under 10.6. For policy-as-code the number is reported and nothing follows from it.
    - If the file is lost, the latest run before it, not stale, that still has one takes its place,
      and the days after the last one on that file are played anew; if none has, the retry is played
      from day 0. The note says `files=lost`, the integrity-auditor checks that they are, and the
      paper gives the number of such retries for each arm.
    - `oracle`, `oracle-list` and `hindsight` are retried from day 0: their planners know the
      parameters, and 10.8 checks that they repeat.
  - **Which failures count towards the one retry.** A failure counts only if days that somebody may
    have seen are then drawn anew. Two kinds do: a served-model mismatch, and any failure or budget
    stop after which an arm that calls a model, or policy-as-code, plays days anew because its file
    is lost. After any other failure the episode goes on in further runs, each with its own RETRY
    10.4 note first, until it ends: from its file, or from day 0 for an arm whose answers repeat.
  - **From the second failure of an episode on,** whatever its cause, a decision gives the cause,
    and the next note names it (7.1). If the episode is then missing, the closing note names it
    (10.3). A decision that leaves the episode missing is reviewed and approved like one on leaving
    a retry out. Before any such decision the integrity-auditor searches the session logs for a
    signal sent to the run's processes and for anything that cut its connection or removed or
    changed its files. The same search is made, before the retry starts, for every note that says
    `files=lost`.
  - **A file that somebody removed or changed.** If played days or the record of an episode are lost
    because a person or an agent removed or changed a file, and the arm calls a model or is
    policy-as-code, that is a deviation (12). The episode is not played again, and a retry that was
    played before this came to light is not used. The decision that leaves it missing says so, and
    the closing note gives the cause `file-removed` (10.3). What a claim then needs is said in 7.1.
    An arm whose answers repeat plays the same days again, so a removed file changes nothing in its
    retry; T3.6 tests this for `ppo`, which is not frozen before it does (below). If it shows after the
    freeze that `ppo` does not repeat its actions, it is treated in this section like policy-as-code.
    H4's condition 1 (section 1) then also needs
    its estimate to be at least `δ` with every episode that `ppo` lost to a removed or changed file
    scored at the lowest NS that 7.1 takes for such a file, together with those that it lost to its
    own errors. The same holds with the latter left out, and in S5's rerun of H4b (8.6). For the
    title (13.4), an episode that `ppo` then loses to a removed or changed file is scored like one
    that it lost to its own errors (7.1), but at the lowest NS that 7.1 takes for a removed file. It
    is tried together with the episodes that `ppo` lost to its own errors and also without them, and
    one way is enough. The results then say "of `ppo` whose files had been removed or changed
    (`<decision>`)" for these episodes in place of "that `ppo` lost to its own errors", and name
    both groups if there are both. 8.6's sentence on the second estimate of condition 1 does the
    same, in place of "that it lost to its own errors". If the record of a finished episode of an
    arm whose answers repeat was removed or changed and no copy with its hash is left, the episode
    is not called missing. It is played again after a decision that prof-stats and the
    integrity-auditor review and Hari approves, and the result must agree with every figure of the
    episode that is still on file. That is no second look, and the decision resolves the stops of
    7.1 that name it. A difference stops the campaign until its cause is found, as below. If the
    cause is that the arm's answers do not repeat after all, the new record is not used. The episode
    is then missing with the cause `file-removed`, and what this section says of policy-as-code
    holds for the arm. For `ppo` that includes what is said above of H4's condition 1 and the title.
  - **A run that is set aside.** If a file of an official run that ended ok and holds an episode of
    a block (10.3) is gone or changed and no copy with its hash is left, no claim reads any record
    of that run. After a decision that is reviewed and approved as above, its episodes are played
    again in a new run, which takes its place. An episode whose record and answers lie in files that
    still have their hash is played from file, as in a retry but to its last day, so that no call is
    new. A further run of such an episode does the same, however the one before it ended. Any other
    episode is played anew if the arm's answers repeat. Otherwise it is missing with the cause
    `file-removed`, unless the search above shows another cause. If it does, and a result of the
    episode is still in a file that has its hash, the decision quotes that result in the way that
    7.1 says for a removed file. Every yes that involves the arm then also has to hold with the pair
    back in the set and the episode at that result, beside whatever 7.1 asks for other episodes. For
    the title (13.4) a model also counts as ahead if the test that favours it rejects in this way.
    What is said above of agreement (`cost_usd` and the entries on days and calls from file apart),
    of a difference and of 7.1's stops holds for each of them.
  - **before the retry starts,** the run-operator records a ledger note (`./h note --task <task>`)
    citing the failed run ID and its cause under this section. The analysis's uniqueness key (7.1)
    reads it. A retry without a prior note is a second look, and is never used (prof-rl G1 M3);
  - every attempt stays in the ledger, and the result of the run that ended ok is used;
  - an earlier attempt's score, where it has one, is reported next to it (7.1);
  - after a second failure that counts, the episode is reported as not completed and is missing from
    the analysis, listed under 7.1, with the sensitivity analysis of S5.
- **A finished episode counts only from a run that the harness records as ok** (D-0260, D-0264, D-0289,
  D-0358).
  - **`llm-A`, `llm-B`, `llm-C`, `llm-A-practice`, `sft-small`, `sft-base`, `pac-A` and `pac-B`** play one
    episode in each official run. The brief fixes the order of the arms that call a model before the
    first run, as an order of starts. Seed 0 is played on every world of `P_LLM`, then seed 1. Within a
    seed the six selected worlds of section 6 come first, then the other six where they are played,
    each group in ascending order of `h(llm-subset, world_id)`. On each pair, all arms of the campaign
    that call a model start, in sorted order of name, before the next pair. In the transfer set the
    worlds come in the same order, by their base worlds, and the four levels of a world follow each
    other in the order in which 8.10 names them, each as a pair of its own. A retry or a replay starts
    once its note is on file and its provider answers, and holds up no other episode. 7.1's checks list
    every first attempt that started while an episode earlier in this order had not been started; the
    paper reports them, and they stop nothing. For an imported run the start is the time in its run ID,
    as in 7.1, and the list marks it as such. The policy-as-code arms call no model at test, but 9.4's 5-second
    limit reads the clock, so a replay of theirs need not come back the same. If the process is lost
    after the record is written and before the run ends, the run is not ok. The episode falls under this
    section, the retry's result is used and the first score is listed beside it (7.1).
  - **`naive`, `heuristic`, `pto`, `ppo`, `ppo-ref`, `oracle`, `oracle-list` and `hindsight`** may play
    several. The brief of the campaign fixes, before its first run, which episodes go in which run and in
    what order, with the same grouping for each of these arms on the same pairs.
    - *After an infrastructure failure* the whole run is played again, with its ledger note first. The
      failure is one of the episode that was being played, and of no other, unless the files that
      would show which one are lost: then it is one of every episode of the run (7.1).
    - *After a programming error* (9.4) a new run plays all its episodes but the one that failed,
      with its ledger note first. This is not a retry of the failed episode.
    - *If the new run fails too,* the episode it was playing falls under the same two rules, and the
      other episodes go into a further run, with its note first. An episode that has once failed by
      a programming error is reported as not completed. A finished episode may be replayed as
      often as this needs, because each replay must come back identical.
    - *Identical* means, within 10.8's tolerance, every field except `run_id` of the episode record and,
      where the arm writes one, of its line in `by_sku.jsonl` (5.1), and every array of the trajectory
      file. The analysis code makes the comparison (7.1). A difference
      stops the campaign until its cause is found, and it is reported.
    - *The one exception is a SKU of `hindsight` whose solver stopped at its time limit* in either record,
      which `by_sku.jsonl` shows as solver status 1 (D-0289). Every other SKU must still come back
      identical. A difference in that SKU, and in the totals it enters, is listed and does not stop the
      campaign. The record of the run that ended ok is used, since both bounds are proven.
    - *If the harness recorded no end for the failed run,* whichever arm it played, the ledger holds
      no hash of its files. The note then gives the sha256 of its `episodes.jsonl`, `by_sku.jsonl`,
      `result.json` and, where it has them, its call log and the file of the days played in the
      episode that was broken off, or says that they are lost, and the folder is committed before
      the new run starts, apart from the files that D-0307 keeps out of git, whose sha256 the note
      gives. The runner plays from a file only if its sha256 is the one in the ledger or in the note
      that cites the file's run, and stops if it is not. For an arm that calls a model, the
      integrity-auditor's check of the note also holds each reply on file against the provider's
      record of that call (its ID, model and token counts), where the provider keeps one, before the
      retry starts; a reply that does not match stops the retry, and so does a call in that record
      that is not on file, the one under way when the run ended apart. The file then counts as lost
      from the first such day on, and a new note, filed before the retry starts, says so (7.1). But
      a reply that does not match, or a day that is missing before one that is on file, is not what
      a failure of the machine leaves behind. The file then counts as changed by somebody (above),
      and not as lost, unless the auditor's note shows another cause. Where the provider shows only
      totals for a key and no single calls, the totals of calls and tokens for the run's hours are
      compared with the sums of the logs on file for that key, in which a call that ended in a
      transport error is left out unless the provider counts it, and a line from file always. If
      they show more calls, the one under way apart, the file counts as lost from the day after its
      last one on, and the auditor's note names the difference. If the calls agree and the tokens do
      not, by more than timeouts and the call under way can explain, that counts as a reply that
      does not match. In every case the number of calls in the call log, each second try counted and
      a call that the budget refused left out, the one under way apart, is held against `api_calls`
      in the run's `result.json`; if `api_calls` is higher, the file counts as lost from the day
      after its last one on here too. The auditor's note says which of the two was done, or that the
      provider shows neither.
  - No finished score is a reason to play, delay or leave out another episode. One that is never played
    is reported as not run.
- A run that finished is never rerun, except under 10.6, in 10.8's sample and in the replays above
  (D-0290), and where 4.7, 7.1 and 10.1 say so. A poor score is never a reason to rerun, there or anywhere.
- **`ppo` is frozen only once it repeats its actions** (D-0428). If one of the ten checkpoints does not
  play the same actions twice at T3.6, the cause is looked for in how the policy is run: its threads,
  its library's settings, its number format. A decision that prof-rl reviews lists the changes to be
  tried, in their order, before the first one is tried. None of them touches a weight, an input, a
  tuned setting or a seed. After a failure the test is larger (D-0512): each of the ten plays all 30 pairs
  of the evaluator twice, once with the machine loaded, and only actions are compared and shown. The
  first change with which all ten repeat in this test is taken for all ten, whatever they earn, and
  `ppo-ref` is run in the same way. No score of a policy that is run in the new way is read before the
  freeze. If the fault lies in code that the training uses too, 7.1's rule on a fault that the check at
  the freeze finds holds. If nothing on the list helps, `ppo` is not frozen, and only a change of this
  text that Hari approves (12) can say what follows. Stop 8 of 7.1 and 10.8 make no exception for `ppo`.
  - **`ppo-ref` is tested too.** Before its first episode in `shift-v1` each of its checkpoints plays one
    180-day episode of an unshifted dev world twice, once with the machine loaded, and only actions are
    compared. If one differs, a list and the larger test follow as above, for `ppo-ref` alone, and the
    paper says how it is then run differently from `ppo`. If nothing on the list helps, `ppo-ref` is not
    played, and the paper says so.
- A crash in a policy's own code is not an infrastructure failure (9.4).
- **Tuning and practice** (4.2, 9.5, 9.7, 9.8; D-0427). In an attempt at a prompt, an episode of 9.5's
  guard and a practice episode, the days that were played stand as in an official run, and a further
  run plays them from file in the same way. Its note comes first, in 7.1's form, and from the second
  failure on a decision on the cause too. A further run without them is a second look and is never
  used. What differs from an official run:
  - No failure uses anything up. What was broken off waits until it can go on, however often it fails.
  - The further run holds every episode of the run that it goes on from. Finished ones are played from
    file to their last day, so that no call is new, and those not started are first played there. So
    an attempt stays one run (4.2).
  - If a file is lost or was changed, the days from there on are played anew, after the
    integrity-auditor's search (above) and a decision on the cause. No other failure needs the search.
  - A call of 9.7 or 9.8 that transport errors left without a reply, its retry included, is made
    again, and the reflection or the iteration waits for it. A reply that a call log holds stands,
    whatever ended the run, and its call is not made again. The one exception is a reply served by
    another model or provider than 9.1's (D-0504): it is logged, never used and never shown to a model. The
    run stops there, as on a day, and a further run makes the call again.
  - If the model is no longer served, or if Hari does not raise the cap (10.5; for the prompts, 9.6 says
    what then holds for all of them), the wait ends without a result. That is a deviation (12). The loop
    then ends with the version kept so far, a guard that is not finished freezes attempt 0 (9.5), and
    without a sixth playbook the practice arm is reported as not run, with C3.1 still on the list (7.5).
- **Whether a request is itself the cause** (4.2, 9.5, 9.7, 9.8). This is tested after each provider
  outage in tuning or practice, and after each call of 9.7 or 9.8 that transport errors left without a
  reply, before anything is played on. A registered `dev` run that plays no day sends two requests in
  turn, three times each, as the call logs have them: the one that comes next, and the last one of the
  same model before it that brought a reply.
  - If every call with the first ends in a transport error (9.4) and every call with the second brings
    a reply, and if a second such run at least 24 hours later shows the same, the request is itself the
    cause, and a decision that names both runs, and that prof-rl reviews, says so. An attempt is then a
    crash for that reason. A pair of 9.5's guard is left out for both prompts, and with none left
    attempt 0 is frozen. In 9.7 the episode or the reflection is left out, and the playbook stays as it
    was. The paper names each such case.
  - Nothing of this follows if the lab's code built the request wrongly: that is a fault of the lab's
    own (4.2). So is an error that speaks of the lab's account and not of the request (no credit, a limit
    of the key or of the account, a rejected key), whatever the test shows (D-0504). A rate limit that
    passes by itself is an outage.
  - In every other case it waits, and goes on once the provider answers. The replies are used for
    nothing else.

### 10.5 The budget stop

- If the API guard or a cap stops a campaign, the completed episodes stand.
- Hari decides whether to raise the cap. If he does, the same pre-registered episodes are completed;
  one that was broken off keeps the days that were played (10.4). If he does not, the missing ones
  are reported as not run. An episode that had already failed (10.4) also needs that section's
  decision on leaving out its retry. Hari's decision is made before any comparison
  that reads the block is computed, and says whether any score or profit in it had been read.

### 10.6 A simulator bug found after G2

- The bug gets a decision record, a board review, a fix and a new freeze, and every official run is
  redone. The old runs stay in the ledger, marked stale.
- Tuning attempts made under the faulty version are stale. Every affected arm's loop restarts with its
  full budget under the fixed version, unless a decision reviewed by prof-rl says otherwise. That
  decision is a deviation.
- Where the fault lies in the code of a reference arm and not in the simulator, 4.5 says how this section
  is applied (D-0355).

### 10.7 Stopping rules

| What | Stops when |
|---|---|
| Phase 2 pilot | the reference arms' runs (`naive`, `oracle` and `hindsight` first, then `oracle-list`), and the heuristic's attempts 0 to 5, on the dev pairs (10.1) |
| tuning loop | `N` attempts (4.2), or an early-stop condition, recorded |
| PPO training run | `E` store-days. No early stopping |
| episode | 180 days; truncated, never terminated (5.3) |
| practice | 6 episodes |
| policy-as-code | 30 iterations |
| campaign | every pre-registered run is done, or 10.5 applies |
| stretch tier | T5.3's go or no-go from dev results only; the GPU cap |
| language-model spend | the cost rule (9.6) and the budget guard |

### 10.8 Reproduction

- **Sets.** Each of three sets of official runs is closed, drawn from and reported by itself:
  (1) `tier1-v1` without `pac-A` and `pac-B`, due at G3; (2) `pac-A` and `pac-B` in `tier1-v1`, due at
  G4; (3) `shift-v1` without the arms that call a model, due at G6.
- **Closing a set.** Once every episode on the brief's list for the set has a completed record that counts or is
  excused by 7.1's stop 4, the integrity-auditor closes the set by a note in this ledger. A set is closed
  once, and none of its episodes is played in this ledger afterwards, except to replace a finished
  record (10.3, 10.4). A rerun of a run with a replaced record is compared, for that episode, with
  the new record. Only 10.6 undoes this: the set,
  without its stale runs, is then closed and drawn from afresh. The report on the earlier draw stays, and
  the paper gives it beside the new one.
- **Sample:** for each arm, `ceil(n_a/10)` of its `n_a` runs in the set that ended ok, hold a record
  that counts and are not stale (10.6), as the ledger stands at the closing note.
- **Sampling seed:** the integer value of the first 16 hexadecimal digits of the hash of the first ledger
  event after the closing note that records the end of a run. The run may be of any kind, but not an
  imported one. So the runs that can be drawn are fixed before anyone knows the seed, and anyone can check
  it after.
- **Selection:** one generator, `rng = numpy.random.default_rng(seed)`. For the arms in sorted order of
  name, `rng.choice(sorted run IDs of the arm, size, replace=False)`.
- **Where it is recorded** (D-0290, D-0359): the reruns are made in a clean clone and are in the clone's
  ledger, not in this one, so 7.1 does not count them and no result comes from them. A note by the
  integrity-auditor in this ledger, made when they end, gives the clone's commit and place; for every
  official run made in the clone, failed ones included, its run ID, its status and the ID of the run it
  repeats; and the head hash of the clone's ledger after the last rerun, which covers the sha256 of
  every file. The clone is kept until release. A rerun plays every day anew, from day 0, and nothing
  from file (10.4), also where the run that it repeats was a retry or a replay.
- **Files that git does not hold** come from the lab's store. Frozen files, such as checkpoints, are copied
  into the clone before the first rerun, and the harness's freeze check compares them with the frozen hash.
  A filed trajectory is checked against the sha256 in its run's ledger entry before a rerun is compared
  with it.
- **Tolerance:**
  - every field except `run_id` of every episode record, and of every line of `by_sku.jsonl`, and every
    array of the trajectory file, must match exactly;
  - if every differing value is within a relative 1e-9, and the auditor traces the difference to
    floating-point ordering (thread count, BLAS), it is reported as numerical, not as a failure;
  - a SKU of `hindsight` whose solver stopped at its time limit in either run is listed, as 10.4 says
    (D-0289);
  - for `pac-A` and `pac-B`, the auditor finds the first day on which the two runs' trajectories or
    `fallbacks.jsonl` (9.4) differ. If exactly one of the runs records the cause `time` on that day, the
    episode is listed as cut by the clock, with the day and both profits. Its differences do not fail
    reproduction, and it is not counted as reproduced;
  - any other difference fails reproduction.
- **What is reported,** in the report on each set and in the paper, for each arm: `n_a`, the runs drawn,
  and how many of those drawn were reproduced exactly, were reproduced within the relative 1e-9, were
  listed for the time limit of `hindsight`, were cut by the clock, failed, or could not be rerun.
  - A run takes the worst class among its episodes, in this order: failed; cut by the clock, or listed for
    the time limit; within the relative 1e-9; exact. It is listed for the time limit only if a figure of
    such a SKU, or a total it enters, differs. A run could not be rerun if no rerun of it ended ok,
    or if its own record was lost after the draw and not replaced (10.4). The
    first rerun that ends ok counts, and a later one never replaces it.
  - Every share is of the runs drawn, and no run is drawn in place of another. For `pac-A` and `pac-B` the
    number of days with the cause `time` in the arm's `n_a` runs is given beside it.
  - An arm none of whose drawn runs was reproduced is named as not reproduced, with the reason.
  - The reproduction of a set is complete when every drawn run has a rerun that ended ok and none failed.
- **What this leaves out,** and the paper says so: every arm that calls a model (`llm-v1`, `sft-v1` and the
  LLM transfer set of 8.10), because its replies cannot be counted on to repeat; and every training run.
  That a frozen checkpoint of `ppo` or `ppo-ref` comes from the recorded code, seed and budget rests on its
  training run's ledger entry: at the freeze, the integrity-auditor checks that the checkpoint's sha256 is
  that of a file which that run recorded. T7.7 rebuilds the tables and figures from the filed records and
  replays no episode.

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
| the transfer set | `shift-v1` | 9.6's second decision, before any language-model test run |
| `pac-B`, `llm-C` | `tier1-v1`, `llm-v1` | T4.3's decision (9.6), before any language-model test run |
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
| T2.4 (calibration-analyst) | reads M5 sales only after the P30 record, and M5 sales or prices only after the hash of the world key's secret part is recorded and pushed (env_spec 13; D-0309), and applies env_spec 5.3 (3.5, 10.1); reports the envelope widths, their median, 80th percentile and maximum, and price variation per SKU, with the counts 8.2 asks for (8.2); the allowed price levels by department, and a question for Hari before G2 if more than half of the perishable SKUs have no level below list (env_spec 6; D-0304); source counts (13.1); env_spec 5.2's check before G2, a registered analysis run on train and dev nominal worlds with the reports it lists, made once T2.6 has written them, so T2.4 can close before it and G2 cannot pass before it (D-0304); and env_spec 5.3 item 6's records, the decision naming the selected specification and the run's scores, fits, suspect-day share and source counts; in the run that fits P17, the number of item-stores whose fitted dispersion `k_i` is below env_spec 5.1's floor `k_min`, counted under the selected specification, which the parameter file then carries, with their holdout score under `k_min` beside it, and a question for Hari before G2 if, among the train-and-dev item-stores, that is more than 5% of those fitted; the test stores' number is kept apart, stays closed until 3.5 (L3) opens it, and triggers nothing (D-0157, D-0163); and the number of item-stores that env_spec 5.1's ceiling `k_max` sets, train-and-dev and test stores apart, which triggers nothing; the test stores' number stays closed until 3.5 (L3) opens it (D-0309) | prof-stats |
| T2.5 (calibration-analyst) | the P30 band decision, or the "G1 default" record, before T2.4's first run that reads M5 sales (env_spec 5.2 step 0); in the parameter file, each operating parameter's `transfer_study` field quotes 13.1's range table; the search for the M5 retailer's own reported gross profit rate for fiscal years in 2011 to 2016, closed by a decision that records what was found and whether it joins 13.5's margin set, before T2.4's first run that reads M5 sales (10.1; D-0122) | prof-or |
| T2.5a (calibration-analyst) | the P42 share check (env_spec 7.1), as a registered analysis run: the share of perishable SKUs that cannot be stocked at a profit at list, in four cells, shelf life assigned by sales rate (env_spec P37, nominal) or by the same formula with `k_i` taken in SKU position order, which is independent of sales rate as env_spec 1.0's hash rule was, times perishable pack_min 4 (nominal) or 1. The 20% rule reads the nominal cell only, and the P42 value it revisits is the perishable one; the other three cells are reported (D-0115). Beside it, by shelf-life class, the median and quartiles of `case_pack` and of `case_pack / μ̄` (days of cover), and among perishables the top-half to bottom-half ratios of case pack and of shelf life, next to vandonselaar2007ordering Table 3 and broekmeulen2019quantifying Tables 1 and 2. These are reports: none changes a value (D-0114); and the number of SKUs in each shelf-life class by volume group of 3.4 item 4 | prof-or |
| T2.6 (sim-engineer) | the six-point split test (3.5); the check that the keys of all worlds whose `base_world_id` is null differ (env_spec 13; D-0304, D-0308); the spread labels, which stay closed until L3 opens them (3.5); the extension-rule decision (8.2), whose level count 7.1's row-count check reads; effective shelf lives per level (8.1); beside the worlds, an open record, a sealed record for every number about the test stores and their worlds, and an index of all worlds that holds no fitted value (ID, family, store, first day, draw, level and hashes), which git holds in place of the worlds and the records (D-0307); `check_world` run on every world, read back from the file just written (env_spec 14.7; D-0308); the lead freezes the worlds as soon as they are written: the open worlds, the open record and the file for the arms' authors (4.8) as `open-worlds`, the sealed folder and the test stores' parameter file as `test-worlds`. A new writing (3.5) lifts both by its decision, `test-worlds` only after Hari's approval where 3.5 asks for it; a second agent, who tunes no arm, runs the same command on the same inputs, the file with the secret part included, which the agent does not open. This is a registered run. It writes into a new folder in that agent's own temporary directory and compares the hashes without opening a sealed file, and the same command deletes the folder, whatever the result. The run's `result.json` holds only the two lists of sha256 values and whether they match. This is done once when the worlds have been written, and once more before G2 is requested, with the code of `storegym` and of the generator that G2 is asked to freeze. If either changes after that, it is done again. While the hashes differ or a world is refused, G2 is not requested; before G2, the list of observation inputs (env_spec 10, by field, SKU position and bin) that env_spec's rules fix at one value on every observation of every unshifted, unvaried world (as 4.3 defines it: no shift, no variant, free regime; D-0167) for every action sequence. Each entry says whether it is fixed at the same value at every SKU position, or only within a position. For each family-direction's levels, S8 and each S9 variant, the list names which entries can take another value there. It is derived from env_spec 3, 6 (the pricing regime, P47), 10, 12 and 12.1 and confirmed against the world configurations, with no run of any arm. A fixed input that the configurations show moving on an unshifted, unvaried world is a generator bug, fixed before G2 (4.3, 8.6, 11.2; D-0159); this list, the event names and the shift levels also in a file of their own, without a draw or any fitted value, for the arms' authors (4.8; D-0308) | prof-stats; prof-rl for the list |
| T2.8 (baseline-engineer), the language-model arms' runner (T4.x, llm-engineer), T3.7 and T6.0 (integrity-auditor) | D-0103: the runners write `static_profit` in `by_sku.jsonl`, only in `naive`'s official episodes and null in every other line (5.1); T2.2's test, written first, gates T2.8 and T4.x; before T3.7, before G3 and at each T6.0 audit, the integrity-auditor's scan of every `by_sku.jsonl` and every `episodes.jsonl`, made where the files lie, each compared first with its sha256 in the ledger. It counts non-null `static_profit` outside `naive`'s official episodes, and any at all in `episodes.jsonl`. A file that is missing or differs is listed as not scanned, and the scan is then not complete. A non-zero count is a deviation that blocks the campaign (integrity-auditor G1 r4 M4, r5) | test-engineer; integrity-auditor |
| T2.7 (sim-engineer) | the end-of-episode summary exactly as env_spec 14.2 lists it, with the five tests listed there written first by test-engineer (9.7, D-0149); the summary's five counts in the bands of 9.8, by T2.7c before the first practice episode, its tests first (D-0465) | test-engineer |
| T2.8 (baseline-engineer) | the sanity ladder on train worlds, not dev (4.2); builds `experiments/evaluate.py`, the episode runner of 4.7, which writes 5.1's `held_input_days`, `untrained_input_days`, `clip_input_days` and `clip_input_days_by_field` for `ppo` and `ppo-ref` from the evaluated checkpoint's `C`, `C_run` and normaliser (4.3, D-0159, D-0170, D-0172); the capacity check on train worlds, with D_cap (P39) revisited by decision before G2 if capacity binds on more than 5% of SKU-days (env_spec 7.1) | test-engineer |
| T2.9 (red-team) | the dev-window end-game probe with its control in mid-episode, which gates every tuning loop and the pilot; its brief names the probe policies and the end-games before a dev world is played, and its script the 30 train pairs for `heuristic` before it runs; run-operator plays `naive` and `oracle` for `D`; the report prints gains, and no profit, no `D` and no level of a score (4.7; D-0310); the Q_max check, that no order allowed by capacity exceeds Q_max on train or dev worlds, which env_spec 8, step 6 now ensures (P07, D-0361) | prof-or; prof-rl; prof-stats for the probe |
| T2.12 (lead) | the freezes of the simulator's code, which is the code of the second agent's last run (T2.6), and of the parameters; the check that each world's file name, the ID inside and the hash in the index agree (env_spec 13); the six `P_LLM` worlds recorded (6) | none |
| T3.1 (baseline-engineer) | class H* of 4.10, its formulas, attempt 0's `θ` and its hash (4.2), and the no-peek test; H*'s capacity-clip rate and unstocked share, reported in the pilot (4.10, 5.1, 10.1); the check of the Poisson count on T2.6's train and dev nominal worlds, before attempt 0 plays a dev world (4.10, D-0273). calibration-analyst or run-operator runs the check, because it reads true parameters, and the author receives only its figures. If it fires, attempt 0 waits for a decision that prof-or reviews | prof-or |
| T3.2 (baseline-engineer) | `pto` as 4.9 defines it | prof-or |
| T3.3 (baseline-engineer) | `oracle`, `oracle-list` and `hindsight` with their arguments and brute-force checks; the exact-DP quality report (4.5); the normaliser decision (5.4) | prof-or; prof-rl |
| T3.3b (baseline-engineer) | the runner writes `by_sku.jsonl` as 5.1 says, `static_profit` included, and no longer writes that field in `episodes.jsonl` (D-0308), before T3.3a's first run and before T4.4 freezes `evaluate.py` (D-0289) | test-engineer; integrity-auditor |
| T3.3a (baseline-engineer) | the Phase 2 pilot, after T2.12 and T2.9, before T3.5 and T3.6, with its fixed triggers (10.1); its first runs, of `naive`, `oracle` and `hindsight` only, reported before any compared arm plays a dev world, with the dev runs of the reference planners, and every figure that reads their folders, made by run-operator or calibration-analyst (10.1, D-0356); the bite check (8.9); the store realism checks of 13.5, from the pilot's own episodes; always, and before 13.5's spoilage sentences are printed, the count of `e_c` on attempt 0's 30 dev episodes, in a registered run by run-operator (10.1, 13.5) | prof-or; integrity-auditor; prof-stats |
| T3.4 (rl-engineer) | the library cross-check and its agreement rule (4.3); the held-inputs rule of 4.3 in the single-file PPO and around the library PPO, applied to the feature map's un-normalised outputs before any normaliser, with `C` computed from T2.6's list for the network's layout and feature map; the trainer's record of `C_run`, and of `C_run` up to each dev checkpoint; the structural scales of 4.3's list for inputs in `C_run` (D-0168, D-0170); one evaluator, the same at every checkpoint and wrapping both the single-file and the library PPO in the cross-check (4.3, D-0170); the runner's `held_input_days`, `untrained_input_days`, `clip_input_days` and `clip_input_days_by_field` (5.1); unit tests that a held input is held at evaluation, that a normaliser never sees it move, that a feature built from `pipeline` and an unheld field sees the unheld value while a passed-through `pipeline` is held, that a moving input in `C_run` enters at its structural scale and never counts in a clip field, that a checkpoint uses `C_run` up to that checkpoint, that no evaluation updates the normaliser's statistics in either implementation, and that the four counts are right on a constructed episode; a record of attempt 0's layout, feature map, structural scales and normaliser constants (its epsilon and clip; every attempt's normaliser that divides by an estimated spread must clip, at no more than 10 normalised units, with a test of the bound), and of whether any input that is not held carries stock on order (D-0159, D-0168, D-0170, D-0172, D-0175) | test-engineer; prof-rl |
| T3.5 (rl-engineer) | the attempt-0 hash recorded before the first run; the pilot run once, a training of it rerun only under 10.4 or after a fault of the lab's own, the whole pilot made once more only if attempt 0 is a crash, its official repeat apart (4.2, 4.3, 7.1); no attempt of `pto`, and none of `heuristic` from 6 on, before attempt 0 has its score or that second pilot is read (4.3); `E` from measured throughput, `σ̂²_train`, the flatness doubling (4.3). There is no seed rule: `K` = 10 is fixed | prof-stats; prof-rl |
| T3.5b (llm-engineer) | in the runner, after T3.5a, before the first official run that plays an episode and before T4.4 freezes `evaluate.py`: the days that were played stand, however many further runs an episode needs (10.4, 10.5), and for 10.8's reruns an argument under which nothing comes from file. Tests from test-engineer come first, among them a timeout and a transport fallback on file, an outage after an earlier fallback, a run ended by a signal during a run of transport fallbacks, a further run that ends before and after it has copied the file, a further run whose folder is gone while the run before it still has its file, a file that counts as lost from some day on, a third run after two failures, and a finished episode of a run that is set aside, played from file to its last day with transport fallbacks at its end | prof-rl; integrity-auditor |
| T3.6 (lead) | the 30-attempt loops with the keep rules of 4.2; heuristic attempts from 6; every arm's attempt 0 at its recorded hash, PPO's being T3.5's file (4.2, 4.3); arm freezes; for `pto`, a record of whether the kept version still starts every episode with an estimate of zero for each event and SNAP effect, as 4.10 says of attempt 0 (D-0304); the audits at each freeze, including the hash check (4.1, 4.2, 8.8); the integrity-auditor reads each arm's source for files it opens and processes it starts; at PPO's freeze, a two-sided check: each frozen checkpoint's held set equals the rule's `C` for the frozen layout and feature map, and its `C_run` is recorded. It also records the frozen configuration's layout, its feature map, whether any input that is not held carries stock on order (the record 8.3, 8.6 and H4 read), its structural scales and its normaliser constants, and confirms that the frozen normaliser clips, at no more than 10 normalised units, if it divides by an estimated spread, and is not updated by any evaluation (D-0172, D-0175). A mismatch is a recorded bug fix, with the final seeds retrained before any test run and the count reported; `held_input_days` is 0 on every dev evaluation, and a non-zero day before any test run is handled the same way (4.3, D-0159); each of the ten checkpoints plays one 180-day episode twice through the runner, once with the machine loaded, and all actions are equal, or `ppo` is not frozen before 10.4's list of changes and its larger test have settled it (10.4) | prof-rl |
| T3.6 (lead), T3.6a (stats-analyst) | for each attempt of a classical arm, the record says whether its fit draws at random, with the fitting seed and the hash of the fitted numbers. A constant seed that is written into the file is a fitting seed too, and has to be 0 (4.2). The freeze covers the fitted numbers that were scored, also those that lie outside the arm's one file. If the frozen version has a random fit, it is fitted twice more, each time with at most `E` store-days (4.3), and scored in registered `dev` runs that are no tuning attempts (4.2). The three scores, and the episodes and store-days of the two fits, are listed apart in the budgets table (13.1; D-0484) | prof-rl |
| T3.7a (stats-analyst) | the analysis code and its tests (7.7); H2's sensitivity record before T3.7 (7.8) | prof-stats |
| T2.4 (calibration-analyst), T3.7f (stats-analyst), T7.2 (stats-analyst) | what the rule on assumed elasticities asks for (13.5; D-0479). T2.4's report: the texts and the table of env_spec 5.2, with the two counts that need the closed files (D-0480). T3.7f, before T3.7a freezes the analysis code: the sentence in the abstract, and 8.6's two texts for this rule with their figures. T7.2: these figures beside H2's result | prof-stats |
| T3.7f (stats-analyst) | before T3.7a freezes the analysis code: a programming error that stays the cause of an episode; what counts under more than one closing note, H4's condition 1 and 13.4's title included, with every combination of notes from several blocks, the entries of earlier notes that still bind, and a score or profit that the decision or the ledger shows to have been read (10.3); a model that 4.5 counts as ahead on its earlier episodes, for 13.4's title; one that is ahead on the episodes completed but not with its own errors scored, for the same title (7.1); one that is ahead only with the episodes that `ppo` lost to its own errors scored, without and with a removed file, and the sentence on it (7.1); the same where `ppo` lost them to a removed file, and H4's estimate with such episodes (10.4); an episode whose file somebody removed or changed: its cause, the lowest and the highest NS, a result of its own that only the decision quotes, own errors with it and left out, every combination of scores for a slope, 13.4's title, the sentences and 13.2's reason (7.1, 10.3); a run that is set aside: none of its records counts, those of the new run do if they agree with it, and a new record that is not used (7.1, 10.3, 10.4); a new run that started before the decision and its review, and the second outcome if its score had been seen (7.1); which failures stops 3 and 4 count, a file that counts as lost from some day on, the later of two notes for one run, and a note's `decision` (7.1, 10.4); the numbers of pairs beside `T_k` (7.2) and beside the two p-values (7.1). Each has a test on constructed inputs, written first; condition 1 and the title have one each, and so have a correction with only 7.1's checks before it, which binds nothing, and an earlier note with two entries that take a yes away only together, and so have a pair on which one arm failed by its own error and the other's file was removed, and a retry that is not used; the table in `docs/review_responses/T2.9b-supplement-round4.md` gives the result that each case of a lost episode must have | prof-stats; test-engineer |
| T3.7 (run-operator) | `tier1-v1` with S8; the uniqueness key and retry notes (7.1, 10.4); the check that the ledger shows the `analysis` freeze and every `arm:*` freeze before the first `tier1-v1` official run (7.7, 10.1) | integrity-auditor |
| T3.7 (blocks 1 and 2), T4.7 (block 3), T6.1 (blocks 4 and 5), T5.5 (block 6) (lead) | the brief's list of each block: one committed file, made by a committed script of T3.7a from the index of the worlds and the arms and seeds of 4.1, 6, 7.5 and 8, in the order of play of 10.4; before its sha256 enters a decision, the integrity-auditor checks that it holds every episode this protocol asks for, once, and no other, and it checks a later change in the same way; the decision comes before the first official run that 7.1 names (7.1, 10.4) | integrity-auditor |
| the four campaigns of official runs outside the test and shift worlds (lead; run-operator makes the runs) | the decision that lists each campaign, reviewed before its first run, the four together complete (7.1); `train-v1`'s runs for the final policy after T3.6's loop for `ppo` and before its freeze; `train-v1`'s decision also lists the runs of `ppo-ref`, which are made in T6.2 after `arm:ppo` is frozen (7.1, 8.8); `dev-v1` after the arms' freezes and before H2's sensitivity record (7.1, 7.8; D-0366) | prof-stats; integrity-auditor |
| T3.8 (stats-analyst) | the confirmatory analysis of 7.2 and 7.5, from the frozen code | prof-stats |
| T3.9 (red-team) | the end-game and date checks for every arm, with the comparison of the kept version and attempt 0 for `heuristic`, `pto` and `ppo` (4.7, 11.2) | prof-rl |
| T3.10, T4.7a, T6.1a (integrity-auditor) | reproduction of sets 1, 2 and 3: the sets, seeds, tolerance and report of 10.8 | prof-stats |
| T3.10, T4.7a, T6.1a, and before T4.8 and any result of `sft-v1` or the transfer set (integrity-auditor) | the closing note of each of 10.3's six blocks; the cause of every retry and replay note checked against the cited run's files (7.1); the search of the session logs before a decision on an episode's second or a later failure or on leaving one missing, and before every retry whose note says `files=lost`, its result on file before that retry starts; where the harness recorded no end, the check of a model's call log against `api_calls` and the provider's record or its totals before the retry, for replies that do not match and for calls that are missing, with a note of which was done (10.4); how the loader let a mismatch through (7.1) | prof-stats |
| T4.2d (llm-engineer) | the arm's own process in every scored episode, with its files, its seed and the runner's record of it, the replay of the three reference arms' actions, and the static check's names for other processes (env_spec 14.5); what 9.4 calls a programming error in an arm without model-written code. The tests of env_spec 16, item 14, and those of the static check in item 24, come first, from test-engineer, with the red team's arm files among them (ledger event 2922). Records are compared in two steps: first both runners give the arm the same seed, and every record must be equal; then the new seed is switched on, and the owner of each registered check that played `pto` or `random` says in writing whether it rests on the exact draws. `profit_before_tail` in the episode record (5.1). Before T3.3a's first run and before T4.4 freezes `evaluate.py` (D-0309) | prof-rl; integrity-auditor |
| T4.3 (llm-engineer) | the cost pilot on a train world; its decision names for each model the ID, the provider and the two names of their replies (9.1); one iteration of `pac` with the settings of 9.8's call; the cut step (9.6), the first of two | integrity-auditor |
| T4.4a (llm-engineer builds the program, run-operator runs it), T4.4, T4.5 | the cost rule's second use (9.6; D-0487, D-0511), a mode of `experiments/llm_cost_rule.py` with its tests first, before attempt 1 of any prompt; the calculation on file before each round of attempts from round 1 on, before the guards and before the first practice episode, with the loops in rounds and one number of attempts for every prompted model, and its result kept from the author of the prompts; and the second decision, once every arm of `llm-v1` is frozen or reported as not run, and before T3.7 unless Hari has released `tier1-v1` | integrity-auditor; prof-rl |
| T4.4 (llm-engineer) | before attempt 0, the runs of `naive` and `oracle` on the guard's pairs, made by run-operator, and the worlds without a gap or with a small one passed over (9.5); prompt tuning with `c` = 0 and the fresh-dev guard (9.5); H1's sensitivity record (7.8); in the runner and the client, before this task freezes `evaluate.py`, and with tests from test-engineer first: a further run of a tuning attempt, of the guard or of practice goes on from file, holds every episode of the run before it and plays the finished ones from file to their last day; the test of whether a request is itself the cause (10.4); and no call to a model without 9.1's four names in the configuration | prof-rl |
| T4.5 (llm-engineer) | the reflection prompt's hash recorded before the first practice episode; an episode that was broken off, or a reflection without a reply or with one that another model served, waits, and so does the next episode (9.7, 10.4), with a test that such a reply reaches no playbook; episode e played with playbook e - 1; practice views built with `train=False`; each reflection call's input is the summary of the episode just played and the current playbook, nothing else; the time limit, the limit on output and the reasoning setting of that call recorded beside the prompt's hash before the first practice episode (9.7); no summary in any other logged call, checked in the API logs (9.7, D-0149); the frozen playbook goes to T6.0's read at its freeze (9.7, D-0156); the runner produces 9.4's eight summary counts and, before the reflection call reads the summary, tests each against its own per-day log. `price_clips` and `order_clips` are also tested to equal exactly the episode's env_spec 6 clip flags in `info`, since under D-0178 the set-down to Q_max is not a clip. `order_qmax_setdowns` is tested against the parser's per-day log of replies above Q_max (D-0177, D-0178; prof-or T2.3b r4) | prof-rl |
| T4.6 (llm-engineer) | the check of each file on its syntax tree, and what its process is refused, each with a test that tries it; all that 9.8 asks the instruction prompt to give, in `prompts/pac.md` before iteration 0; the no-peek test (9.8); in the runner, before T4.4 freezes `evaluate.py`, 9.4's rules on the policy's process, with `fallbacks.jsonl`; there too, the fallback days and the ends of the process on file, played by a retry (10.4), with a test, and no official run of `pac-A` or `pac-B` before that; in the loop, an iteration whose call transport errors left without a reply waits, and a timeout or a refusal counts as a reply that is not a complete file (9.8, 10.4); a reply that another model or provider than 9.1's served is logged, never used and never shown to a model, and the call is made again, with a test | prof-rl |
| T4.8 (stats-analyst) | the end-game checks on language-model episodes, including the prompt loop's kept prompts, and on `pac-A` and `pac-B`, with the comparison of the kept version and attempt 0 (4.7); what the integrity-auditor's read of their files at the freeze found (9.8) | prof-stats |
| T6.0 (lead; the integrity-auditor files the audits) | the seal audits at each arm freeze, before T3.7, before T6.1, before each block's closing note and before G6 (4.1, 8.8), including the `train=True` small-configuration item (4.1); at the freeze of `arm:pac-A` and of `arm:pac-B`, the kept policy file and the diffs of all attempts read for anything by which the file does something else from some morning on, or lets a quantity grow with the days played: a count of days, a date, the size or sum of a history, a stock raised step by step, an error raised on purpose (9.8, D-0508); at `arm:llm-A-practice`'s freeze, the frozen playbook read against 9.2's list and 4.7's window end dates, all six playbooks read for a rule that changes a price or an order on a numbered day, on a date or after some number of days (9.7, D-0483, D-0508), and its count of distinct SKU labels (9.7, D-0156); when an arm's loop has ended, the cause of every crash in it, before 9.5's guard, `ppo`'s final seeds or the freeze (4.2) | integrity-auditor |
| T6.2 (rl-engineer) | before the first episode of `ppo-ref` in `shift-v1` and before `arm:ppo-ref` is frozen, each of its checkpoints plays one 180-day episode of an unshifted dev world twice through the runner, once with the machine loaded, and all actions are equal, or 10.4's list and larger test have settled it (10.4) | prof-rl |
| T6.1 (run-operator) | the shift seed decision (8.7); the timing rule for cuts (10.9) | integrity-auditor |
| T6.2 (rl-engineer) | `arm:ppo-ref` is frozen before its first episode in `shift-v1` (10.8) | prof-rl; integrity-auditor |
| T6.3, T7.2 (stats-analyst) | the analysis runs that 7.7 names, from the frozen code and no other, with identical numbers for identical inputs (7.7); T7.2 recomputes every confirmatory number from all official inputs | prof-stats; integrity-auditor |

## 11. Forking paths

### 11.1 Closed in advance

| Where we could choose after seeing results | Closed by |
|---|---|
| which worlds | all test worlds; `P_LLM` by a hash rule (6); stores and SKUs by hash rules (3.2, 3.4) |
| whether the worlds are written again | only by a decision made before the run, which Hari approves if a test, shift, variant or constrained-regime world can change; the keys stay, and every writing is counted (3.5; env_spec 13) |
| what an arm's author knows of the worlds while tuning | no world's true parameter values (4.8), and of the test stores nothing beyond their IDs, windows and files' hashes: a rule of conduct (3.5, L3), with a search of the session logs at each arm's freeze (4.1) |
| which seeds | fixed seed lists (6); every seed reported |
| which random draw the worlds get | one secret part of the world key, drawn once and its hash pushed before any demand parameter is fitted; a new one only by Hari's decision, before the first complete set of worlds exists; every run of the script is counted (env_spec 13; 13.1) |
| which PPO checkpoint, which training seeds | final checkpoint of seeds 100 to 109, never the tuning seed; `K` fixed at 10 (4.3) |
| how `ppo` is run, if a checkpoint does not play the same actions twice | the first change on a list made beforehand with which all ten do, on all 30 pairs of the evaluator; no score of the new way is read before the freeze (10.4) |
| which language model is "best" | intersection-union over all of them (H1) |
| which normaliser | model-oracle, with a fallback that reads only validity checks; never changed afterwards, except by 4.5 (5.4) |
| whether the reference planner is improved once its gap or an arm's score is seen | never: it is final, and only a validity failure reopens it, from a fixed list (4.5; D-0288, D-0295) |
| which statistic, which test | the mean paired difference and the sign-flip test on it, with fixed Monte Carlo seeds and the sharp null stated (7.2) |
| how many comparisons, which adjustment | listed in 7.5; Bonferroni within families; the secondary count stated |
| which nominal comparison H4 uses | C2.1 only (8.4) |
| which shift level makes a result "established" | the outermost only (8.4, 8.5) |
| which scale a decline or a rise is read on, since a shift moves `D` too | both must reject; fixed sentences where one scale alone established a change, or the two established opposite changes (8.4, 8.6; D-0349) |
| which pairs enter a shift curve when `D` or an episode is missing at one level | one set for each family-direction, by a rule that reads no difference (8.4; D-0349) |
| invalid actions, refusals, timeouts | 9.4; timeouts are never infrastructure (10.4) |
| which part of a model's reply is its policy file | the text of its one closed block, or the whole reply if it has no fence and is Python that defines `make`; any other reply is no complete file (9.8) |
| state carried between episodes | none: a fresh arm per episode, with an order-invariance test (4.7) |
| bankrupt or early-ending episodes | none can occur: no cash floor (5.3) |
| zero or negative normalising gap | 5.4; while an arm is tuned 4.2, and for the prompts' few pairs 9.5 |
| missing episodes, retries | 7.1, 10.4 |
| whether an attempt or a practice episode that the provider, the machine or the budget broke off is lost, drawn anew or played on | it waits and is played on, however often it is broken off; it is lost only if a fixed test shows that it is itself the cause (4.2, 10.4) |
| what stands for attempt 0 if it is a crash | the first attempt that is scored, whatever its score, for every arm (4.2, 9.8); for `ppo` with three training seeds, as in its pilot (4.3) |
| which model or provider writes for a prompted arm while it is tuned or practises | the four names of T4.3's decision, in the arm's configuration from attempt 0 on; a reply under any other name is never used (9.1, 10.4) |
| which language models and which comparisons count | those that T4.3's decision keeps, and for H3 after a late raise of the cap only those that the cap before it gives; nothing later shortens the list (7.5) |
| how high the cap of a model's run is | one rule for every arm that calls a model, stated with the brief's list (7.1) |
| when a result on official runs may be computed | once the integrity-auditor has closed every block that it reads (10.3) |
| which closing note decides, if one is corrected after a score or a profit was read | none alone: a yes needs every one of them, and a model ahead under any bars a directional title (10.3) |
| whether an arm gains from the episodes that its own errors cost it | its claim has to hold with them scored at its lowest NS too, on the comparison's planned pairs (7.1) |
| whether the paper says that a rerun changes a result, or could not check it | always, by one rule, whichever side it favours (7.6) |
| whether a result reached only by filling in missing episodes stands in the abstract | only if the episodes that the arm it speaks against lost to its own errors are enough for it; for a slope or H4b, those of either arm (7.6) |
| which language model a budget stop hits, and which worlds it loses | they start pair by pair in the order of 10.4, every world once before any world twice |
| which shift levels, how wide | the grid and the extension rule (8.1, 8.2), sealed before G2 |
| what counts as a break-even, or as none | 8.5, and the sentences in 8.6 |
| how much budget the language models get | 9.6 |
| how many pairs the language models get if tuning makes a day dearer | the cost rule is applied once more when their arms are frozen and before the first official test run, only further down its list, and by cost alone; before each round of attempts the same sum is a warning (9.6) |
| whether a raise of the cap can choose the pairs of H1, H3 or H5, or the comparisons of H3, with test scores known | no, whatever it is raised for and whenever: they are tested on the pairs that the cap before it pays for, and H3 with the comparisons that this cap pays for, with all the rest beside it as secondary; if that cap does not pay for six pairs, H1 is not tested and not supported (9.6) |
| what holds for a prompted model that only such a raise kept | it counts in H1 and C5.2, which it can only make harder to support, and the results say beside H1 how it came to be there (9.6) |
| which model loses attempts when money is short | none before another: the attempts go in rounds, a round that has begun is played to its end, and one number of attempts holds for every prompted model (9.6) |
| when tuning stops | 4.2, 10.7 |
| whether an attempt counts that a fault of the lab's own ended | no, for any arm: it is run again with the same file before its loop goes on, once prof-rl has reviewed the decision that shows the fault; a crash that comes from an error in what an attempt may change always counts (4.2) |
| what sets `ppo`'s threshold, `E` and its doubling if a training of the pilot breaks | that training is run again if the machine or a fault of the lab's own broke it; if the file broke it for any of the three seeds, attempt 0 is a crash, and the pilot is made once more with the first version that all three seeds can train (4.3) |
| the title | 13.4, which follows H2 and, if the title names prompting, H1 |
| whether an end-game is large enough to change the store | two sizes, never raised; the end-games and the probe policies named before a dev world is played, each end-game with its control in mid-episode; one change of the end value, fixed beforehand, after which Hari decides. The sizes were fixed after gains in profit on made-up stores were known, the control after gains in NS (4.7; D-0309, D-0310) |
| reshaping the store after the pilot shows how much room a learner has | never: no pilot result may change the simulator, the band or the shift grid (10.1) |
| how the paper is framed if headroom, pricing value or calibrated elasticities are small | fixed rules that read only the dev pilot and the G2 counts (13.5) |
| what the paper says where price responses are assumed, and beside H2 on whether a lead holds when they are weaker | words fixed before any arm had a score, but after the source counts were known, for every pattern of signs that the curve can show (13.5, 8.6, env_spec 5.2; D-0479, D-0510). One of them replaces a sentence that was fixed before the sales were read, because its reason did not hold for most of these SKUs (D-0492) |
| what is cut if time runs short | the fixed order of 10.9 |
| when a cut is decided | only before the first official run of its campaign (10.9) |
| tuning outside the budget, before attempt 0 | no dev-world scoring before attempt 0, audited at each freeze (4.2) |
| what the practice reflection learns from | env_spec 14.2's end-of-episode summary, fixed before T2.7, with its five counts in bands since D-0465: book-value accounting of the arm's own episode, profit included; no reward, record, true value, demand, score or day count; only after each practice episode, never at evaluation (9.7, D-0149) |
| a retry used as a second look | the uniqueness key and the prior retry note (7.1, 10.4) |
| how a trained policy treats an input that never varied in its training, when a shift moves it | a structural held set `C`, fixed by env_spec's rules and the frozen layout, the same for every seed, held before any normaliser, by a rule in attempt 0's hashed file that no tuning attempt may change; inputs that only one run's training left constant are counted, not held; a held-input day at nominal is a bug with a fixed remedy (4.3, D-0159) |
| a weak comparator for the primary hypothesis | `pto` defined as a stochastic planner (4.9); class H* from the OR literature, its per-SKU values set by formula (4.10) |
| which assumption ranges count as tested | 13.1's table; a range no registered run varies is reported as not run (D-0113) |
| how simulated margins and spoilage are judged against US data, and what follows | 13.5's quantities, comparison sets, bounds and sentences, fixed before T2.4 reads any M5 sales; they change no value (D-0117, D-0118) |

### 11.2 Rival explanations of a headline result

| A result could come from | The check |
|---|---|
| a simulator exploit | T2.9 and T3.9 red-team audits; in every scored episode the arm plays in a process of its own, which is told nothing that names the world (env_spec 14.5); the implausible-score stop (4.2); `NS_h` above 1 is a bug |
| baselines tuned less than the learner | equal attempts and equal store-day budgets (4.2, 4.3); every tuning trace reported; prof-or reviews the heuristics |
| test information leaking | L1 to L4 and the split test (3.5); the seals; no-peek tests; 10.1 and 10.2 |
| learning a test world across its own test episodes | a fresh arm per episode, and the order-invariance test (4.7) |
| home advantage from training in this simulator | stated, not answered (see below); the transfer study |
| a loose or unsuitable normaliser | `NS_h`, per-world normalisation and raw profit (S5) |
| a reference planner that plays the heuristic's kind of rule on some items | `D` is common to every arm on a pair, so no paired difference changes its sign; the share of SKUs and of `D` where it does so (5.4); `NS_h` and raw profit, which do not use the planner (S5) |
| a decline or a rise made by the normaliser, because the shift moves `naive` or the size of the store | "declines" and "rises" need the slope test to reject on the level's own `D` and on the pair's `D` without shift (8.4, D-0349); `D_j / D_0` printed at every level; both repeated with `NS_h` (S5) |
| lucky training seeds | the per-seed values `T_k` and the training-procedure rule (7.2); a learning curve per seed |
| handicaps on the language models | the parity rules (9.2 to 9.4); designer knowledge (4.8); fallback counts; the practice and policy-as-code arms; the budget table (4.8) |
| an undertrained PPO, if PPO loses | the flatness rule and the doubling of `E` (4.3); curves for every seed |
| a price path no store would run | the price-plausibility label (5.5); the constrained-regime rerun (S8) |
| elasticity exaggerated beyond the data, for SKUs clipped at the band's inelastic edge (env_spec 5.2), which favours arms that price most actively | the elasticity-down levels of the transfer study; every confirmatory comparison split three ways by elasticity source, `data`, `weak` and edge (S10) |
| an end-game keyed to dates | the main comparisons without the last four weeks (S15); the end-game rule and both T3.9 date checks (4.7); the T2.9 probe on dev windows (4.7); the keep rule's second condition (4.2) |
| a tuning or development run touching shift worlds | the loader refusal, the freeze, and the ledger audit (4.1) |
| an elasticity curve shaped by H*'s fixed book elasticity (prof-or T3.1 r2 M1) | stated before data, in 4.10, H4 and 8.6 (D-0268) |
| a change along the unit-cost directions that comes from how the two arms already price and order, since no arm can see the true cost (T2.9a) | said beside both directions, whatever the outcome, with each arm's costs and mean price; the analysis checks that no arm's play changed; the two directions are one difference in costs seen from two sides (8.6; D-0309) |
| a trained policy meeting inputs that the design fixes in training: the lead-time levels (`pipeline`), S8 (`pricing_regime`), S9's store terms (prof-rl G1 r5, r6) | the policies hold such inputs at their fixed values (4.3), so their response is what training taught them about the inputs they read, not an artefact of initialisation or normalisation; "unshifted, unvaried" excludes S8's constrained regime, whose held-input days are reported with S8 and never beside C2.1 (4.3, D-0167); the two-sided freeze check against T2.6's list (10.10); 8.6's fixed sentence beside each affected result; `ppo-ref`'s transfer gap at the outermost level (8.8) |
| a trained policy meeting an input that its own training happened never to move, or moved only rarely, such as stock aged longer than its policy ever kept, at nominal or at a shift level (prof-stats, prof-or G1 r6, r7; prof-rl G1 r8) | an input that never moved is not held: it enters at a structural scale, never through epsilon or the clip (D-0168), and is counted as `untrained_input_days`; a rarely-moved input is neither rescaled nor counted as untrained, and clipping, under a clip of at most 10, is counted as `clip_input_days` and per field as input-days: an upper bound on how often such an input was clipped, silent on moves inside the clip (D-0170, D-0172, D-0175); both are reported pooled and for training seeds 100 to 109, for S7's dev runs, `tier1-v1` (C2.1's episodes, evaluation seeds 0 to 9), each shift level, S8 and S9, read descriptively against the frozen arm's share on S7's dev pairs (D-0174) and with fixed sentences beside C2.1 when non-zero; the untrained share is stated to bound frequency, not effect, and single inputs, not combinations (5.1, 4.3, D-0159) |
| a lead-time change that the training design may build in, since both arms' order targets are for a lead time of one day, and the trained policies' network never saw stock on order (prof-rl G1 r5, T1.11 r1) | stated before data, in H4 and 8.6, with no sign claimed, and kept confirmatory (D-0153, D-0258); for `pto`, whose plan follows the observed lead time, a possible lean towards a decline is stated in S4; `ppo-ref` at +6 (8.8) |

**What "held out" means.** The test worlds differ from the train worlds in three things only:

- the store (its own list prices, demand level, trend, calendar effects, dispersion and, under the
  zero-inflated form, zero shares);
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
  `σ̂²_train`, the normaliser, the cost step, H1's minimum detectable difference,
  H2's minimum detectable difference and equivalence power (7.8), any widening of the shift grid, the
  shift seed count, `P_LLM`, and the stretch tier's memo values.
  The paper still lists each of them in its design table.
- **The margin band P30 is not on that list.** Once it is recorded before T2.4's first run that reads
  M5 sales (env_spec 5.2 step 0), any change to it is a deviation. The source counts and the 50%
  result at the pre-registered band are then reported next to the new ones (3.5).

## 13. What is reported regardless of outcome

### 13.1 Always reported

A figure of this list that rests on a run that is not official stands in the form of 13.2. 7.1 says
which counts come from the ledger instead (D-0366).

- all arms, all seeds and all worlds;
- the tuning budgets table: attempts, and how many of them only the second condition of the keep
  rule refused (with `m_i` and the mean of the `e_e` of each), store-days, tokens and cost, with
  pre-attempt development runs by kind (4.2);
- the matched-and-unmatched table of 4.8;
- the elasticity sources (env_spec 5.2, D-0093):
  - the count of SKUs from each source (`data`, `weak`, `edge_inelastic`, `edge_elastic`,
    `wrong_sign`) by shelf-life class, at the margin band recorded before T2.4's first run that reads
    M5 sales (env_spec 5.2 step 0; 3.5), and under every specification T2.4 fitted; and, for the
    selected specification, the counts that the clustered standard error would have led to (env_spec
    5.3, item 7);
  - the precision limit `s_max` that separates `data` from `weak`, as the parameter file records it;
  - env_spec 5.2's four fixed sentences: the first or the second, as the 50% threshold decides, the
    second with the two texts and the table under it (D-0479), and
    the third, with its sentence on demand levels, which goes beside the truncated-mass figure
    (3.5); and the fourth, if there are one to four `data` SKUs or any `data` SKU rests on its
    department; with 8.2's count for the drawn SKUs, and its sentence if more than half of them do;
  - the S10 three-way split, beside every claim about pricing (7.5);
  - S13's static-price gain that class H* forgoes, beside C2.1, with its fixed sentence, or with the
    sentence in its place where one to nine SKUs have a drawn elasticity (7.5; D-0372);
  - the number of item-stores whose fitted dispersion was below env_spec 5.1's floor and was set to
    it, counted apart for the train-and-dev and the test stores, with the direction of that bias: less
    dispersed demand, so a slightly easier store for every arm (D-0157); and the number set to the
    ceiling `k_max`, with no direction claimed (D-0309);
- the counts of the seal audits (4.1, 8.8) and of the pre-attempt-0 audit (4.2), each expected to be
  zero;
- the number of writings of the worlds, those that ended in a refusal included, and the reason for each
  (3.5);
- the number of runs of the script that drew the secret part of the world key, failed ones included
  (env_spec 13);
- the end-game probe of T2.9: its largest `u`, the numbers of end-games and probe policies tried,
  what followed (4.7), and, for each end-game, the verdict of the gate as signed at G1 on the same
  runs (12);
- the Phase 2 pilot's two numbers, `PS_dev` and `NS_dev(heuristic)`, with their run IDs (10.1), and
  the pricing share on `P_test` (5.6, S11);
- the kinds of plan the reference planner played, by share of SKUs and of `D`, and 5.4's sentence on
  what a score of 1 means (D-0355);
- the store realism checks of 13.5: `RGM` and each `WR_c`, each with its descriptive bootstrap
  interval (7.3), their run IDs and the sentence each selected by its point estimate;
- which framing rules of 13.5 applied, and why;
- dev and test scores side by side;
- failed and retried runs, the scores of earlier attempts, and fallback counts;
- the deviations table;
- cost and compute;
- the limitations:
  - every result is in simulation;
  - price sensitivity is weakly identified in the calibration data: prices were observed and not set by
    an experiment, and the estimates depend on how suspected stockout days are treated. For the SKUs
    that are not `data` an assumption sets it, even where the estimate is precise (env_spec 5.2;
    D-0492);
  - all stores come from one retailer, and only three are in the test set, so nothing is claimed
    about other stores (7.2);
  - "held out" means held-out stores and windows of the same assortment (11.2);
  - every book lead time is one day, and no world has books that show a longer one, so nothing is
    claimed about stores whose books show multi-day lead times (section 1; env_spec L20; D-0154);
  - the trained policies hold the inputs that the design fixes at their fixed values (4.3), so in
    the lead-time family, S8 and S9 their network meets the shift only through its consequences (8.6);
    at longer lead times their action decoder does count the stock on order (D-0258). Their
    untrained-input share is reported at nominal and at every shift level (4.3, D-0159). It counts
    how often an untrained input moved, not how much the action changed, and new values of single
    inputs, not new combinations of inputs that each varied (D-0168). Inputs that varied only
    rarely in training are neither rescaled nor counted as untrained. The clip-input share is
    reported beside it per field, with the frozen arm's dev share as a descriptive reference and the
    clip (at most 10) printed. It counts clipping, so it gives an upper bound on how often such an
    input was clipped. A move that stays inside the clip is not counted, and the share does not
    measure the artefact (D-0170, D-0172, D-0174, D-0175);
  - the language-model arms have few episodes, and a smaller tuning budget than PPO (4.8);
  - the prompts leave out things that other arms' designers used, above all how far an item's true
    price sensitivity can lie from the chain's estimate. That leans towards H1 (4.8);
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
| P01 to P08, P21, P25 (design values, 15.2) | not run: they shape the problem rather than describe the store. P07 also sets the capacity of items that sell more than about `Q_max / D_cap` cases a day (env_spec 8, step 6) |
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

- The angle-bracketed fields are filled from claims. A figure that rests on any run that is not
  official is no claim: in its place the paper names the decision or report that records it, with
  its ID, and prints no number of it, until Hari decides how a design figure may be printed
  (`docs/INTEGRITY.md`, the claims ledger). A figure from official runs on dev or train worlds, or
  from the calibration, is a claim, and is printed with those words beside it (7.1).
- Each arm's outcome is the classification of 7.6: ahead, behind, or not distinguished. Where both
  equivalence tests reject, 7.6's sentence on the size of the difference follows directly.
- **The intervals in the sentences on H2 are 7.2's at H2's `α`** of 0.0125 per side: two-sided 97.5%
  intervals, and the sentences say "97.5% interval" (prof-stats G1 m4).
- "A tuned base-stock heuristic with expiry-triggered markdowns" is class H* (4.10), and
  "planner" for 4.9's stochastic predict-then-optimise planner.
- Every difference in this section is the arm named first minus the arm named second, so a positive
  number favours the arm named first. Where that turns the difference round, the ends of its interval
  change sign and place.

The outcomes:

- **H2 holds** (ahead of both classical arms): "Under equal, logged tuning budgets, these trained
  policies closed more of the gap between a naive rule and a reference planner that knows the true
  demand and cost parameters than both a tuned base-stock heuristic with
  expiry-triggered markdowns and a stochastic predict-then-optimise planner, on held-out
  store-windows of a simulated grocery store (`<Δ̄_heur>`, 97.5% interval `<lo>` to `<hi>`;
  `<Δ̄_pto>`, 97.5% interval `<lo>` to `<hi>`)."
- **H2 fails: a classical arm is ahead** (either "classical arm ahead" test rejects at 0.0125). The
  abstract leads with it: "Under equal, logged tuning budgets, the tuned `<arm>` closed more of the
  gap between a naive rule and a reference planner that knows the true demand and cost parameters than
  these trained policies, on held-out store-windows of a simulated grocery
  store (`<Δ̄>`, 97.5% interval `<lo>` to `<hi>`)."
  - If both classical arms are ahead, both are named, the larger difference first.
  - If the other arm is not distinguished, the same sentence adds: "and these policies were not
    distinguished from the `<other arm>` (`<Δ̄>`, 97.5% interval `<lo>` to `<hi>`)". Its sensitivity
    (7.8) is printed in the results.
  - **The split outcome:** one classical arm is ahead of the policies, while the policies are ahead
    of the other. The same sentence then adds "while these policies closed more of the gap than the
    `<other arm>` (`<Δ̄>`, 97.5% interval)". A split result is reported as split, never as a win or a
    loss alone.
  - **RQ3 is then reported through H4a's confirmatory slope sentences** (8.6), which do not need a
    nominal advantage. In the results, and not in the abstract, the categories R and U describe the
    curves. The transfer study is described as a robustness comparison of the arms.
- **H2 is not distinguished** (no classical arm ahead, and these policies not ahead of both): "Under
  equal, logged tuning budgets, these trained policies were not distinguished from `<the tuned
  heuristic | the planner | either tuned classical arm>`, on held-out store-windows of a simulated
  grocery store (`<Δ̄>`, 97.5% interval `<lo>` to `<hi>`)."
  - Where the policies are ahead of one classical arm, the sentence adds "and were ahead of `<arm>`
    (`<Δ̄>`, 97.5% interval)".
  - **The second sentence gives the equivalence result and the design's sensitivity** (7.8): either
    7.6's sentence "The difference from `<arm>` was established to be smaller than `<δ>`, the smallest
    difference of interest, in either direction.", or "the design could not establish whether
    the difference lies within `<δ>`; it could detect differences of about `<MDE_H2>`, and its
    equivalence test at `<δ>` had power of about `<power>`, both worked out on development worlds".
    The paper says plainly what was not shown.
  - If neither arm is distinguished, both differences and intervals are printed, the heuristic first.
    The second sentence is printed for each arm that is not distinguished, and names it.
- **The second sentence, for H1**, follows whichever of these applies:
  - H1 supported: "These policies also closed more of the gap than each prompted language model
    tested (`<models and dates>`)."
  - a model ahead: "`<model>` (`<date>`) closed more of the gap than these policies (`<Δ̄>`,
    95% interval `<lo>` to `<hi>`)."
  - otherwise: "Against `<model>`, the difference was not distinguished; the design could detect
    differences of about `<MDE>` (7.8)."

  If H1 is not supported, one sentence is printed for each model that is ahead, the larger difference
  first, then one for each that is not distinguished, then one for each without a result. A model that
  the policies lead is left to the results table, because the test controls the error of a lead over
  every model and not of a lead over some of them. The intervals are 95% intervals, and the sentence
  says so.

  The sentence for a model that is not distinguished ends in one way, the first of these that applies:
  - (a) both equivalence tests reject: 7.6's sentence, or 7.1's sentence in its place if practical
    equivalence fails only by the condition for an arm's own errors;
  - (b) fewer than six pairs are left: "with `<n>` pairs left, this test could not have rejected,
    whatever the differences were" (7.2);
  - (c) six pairs are left: "with six pairs, the test could establish a lead only if all six
    differences went the same way (7.8)";
  - (d) otherwise the detectable difference of 7.8, with the number of pairs it was worked out for
    and, if fewer are left, the number left. Where 7.8's figure is not a claim, the sentence reads:
    "Against `<model>`, the difference was not distinguished (these policies minus the model
    `<difference>`, 95% interval `<lo>` to `<hi>`); the detectable difference worked out before the
    test is on record in `<decision ID>` (7.8)."

  Where the sentence before it does not name the gap, "the gap" reads "the gap between a naive rule and a
  reference planner that knows the true demand and cost parameters".

  If H1 is not tested after a late raise of the cap (9.6), the sentence for each model that has a pair
  left is, in place of those above: "There is no confirmatory result against `<model>`: by the plan's
  cost rule, six pairs no longer fitted into the budget as it stood before it was raised with test
  results known, after what had been spent by then on the arms that this budget had kept
  (`<decision ID>`)." If 7.2's 95% interval of the secondary comparison on all pairs played lies wholly
  on the model's side, the abstract adds: "In a secondary comparison on the pairs that were played,
  `<model>` closed more of the gap than these policies (`<difference>`, 95% interval `<lo>` to `<hi>`;
  secondary, unadjusted, one of `<N>` secondary intervals)." After a late raise of the cap that brought
  further pairs, the same sentence is added for every other model too, whatever its test gave and also if
  none of its tested pairs is left, unless the abstract already names it as ahead, if 7.2's 95% interval
  of the secondary comparison on all pairs played lies wholly on the model's side. Where only untested
  pairs are left, the sentence before it reads "There is no confirmatory result against `<model>`,
  because `<reasons>`." The results give that comparison for every model, whatever its sign.

  If no pair of a model is left, the sentence reads: "There is no result against `<model>`, because
  `<reasons>`." The reasons are:
  - "its episodes could not be made again";
  - "it was no longer served";
  - "the budget ran out";
  - "its episodes twice lost days to technical failures";
  - "its episodes were lost to a programming error";
  - "files of its episodes had been removed or changed (`<decision ID>`)", for such episodes in
    place of the next reason;
  - "a decision left its episodes out (`<decision ID>`)";
  - "episodes of the trained policies or of the reference arms were missing on its pairs";
  - "the reference gap was not above zero on its pairs".

  Every reason that holds for at least one of its pairs is given, in this order, joined with "and".
  Where 4.5 counts a model as ahead for 13.4 on its earlier
  episodes, the abstract adds: "In earlier episodes, which could not all be made again, `<model>`
  (`<date>`) was ahead of these policies."
- **If a framing rule of 13.5 applies,** its sentence comes before the outcome sentences above. If both
  the little-headroom and the little-pricing-value rule apply, both sentences are printed in full, in
  that order. The sentence of the rule on assumed elasticities comes after them, right before the
  outcome sentences (D-0479). The other rules of 13.5 put no sentence in the abstract.

### 13.3 If H1 fails against a model

The paper states it, with the model ID and the date. A "not supported" with a large minimum
detectable difference is reported as "not distinguished", never as "equal" (7.8).

### 13.4 The title rule

- **The scope the title rests on: these trained policies** (D-0062, as carried by D-0077). Every confirmatory claim is about
  the ten frozen PPO policies, so the title can rest on nothing broader.
- **The rule follows H2, the primary hypothesis** (D-0071). A directional title, one that says the
  trained policies beat tuning or prompting, is kept only if all of these hold:
  - H2 is supported: these trained policies are ahead of both tuned classical arms (C2.1 and C2.2,
    at `α` = 0.0125);
  - no prompted model is established ahead of these trained policies under H1 (4.5 for a model whose
    episodes could not all be made again; 10.3 if a block has more than one closing note; 7.1 if a
    model lost an episode to its own errors or to a removed file, or `ppo` one to its own errors;
    10.4 if `ppo` lost one to a removed file), and the test of H1 was made against every model on 7.5's
    list, with at least six pairs in that test for each (7.2), under each closing note that counts (10.3),
    whatever kept it from being made (9.6, 10.4, 10.5); with no model on the list it was not made;
  - if the title names prompting, H1 is supported.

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
  - The paper prints beside it the heuristic's and the oracle's `NS_h`, and T3.3's exact-DP gap with the
    kinds of plan it covers (4.5).
  - It also prints 5.4's shares by kind of plan on the dev pairs (D-0355). Where the reference planner
    itself plays the heuristic's kind of rule, a small gap between the two does not show that a better
    kind of policy would have little room.
  - The trigger reads a point estimate, and the paper says so.
- **Little pricing value** (D-0073, D-0074). If the pilot's `PS_dev <= 0.1`, the paper calls itself
  an ordering study with markdowns. The abstract says: "In this store, pricing accounted for
  `<PS_dev>` of the gap between the naive rule and the reference planner on development worlds,
  so the study is in effect one of ordering with markdowns." Beside it the paper prints the oracle's
  `NS_h` and T3.3's exact pricing share on solvable instances (5.6).
  - The trigger reads the point estimate of the mean, at full precision, 0.1 included, and the paper
    says so. The interval of 7.3 is printed beside `<PS_dev>`.
  - If `PS_dev` is 0 or less, the paper calls itself an ordering study, and the abstract says instead:
    "In this store, the reference planner gained nothing from setting prices, markdowns included, on
    development worlds (pricing share `<PS_dev>`), so the study is in effect one of ordering."
  - If no perishable SKU has an allowed price level below list (env_spec 6), "with markdowns" is left
    out of these sentences and of what the paper calls itself, and "with expiry-triggered markdowns" is
    left out wherever the paper names or describes H* or the reference planner's rule (4.10, 5.4, 13.2
    and the store realism sentences below).
- **Most elasticities assumed** (D-0074). If more than 50% of the SKUs, overall or within the
  perishable or the non-perishable SKUs (the two classes of the margin band, P30), are not `data` at
  the pre-registered band (env_spec 5.2):
  - the paper uses env_spec 5.2's second fixed sentence in the body, not in a footnote, with the two
    texts and the table that env_spec 5.2 puts directly under it (D-0479);
  - the abstract has a sentence on it, right before the outcome sentences of 13.2 (D-0479): "In the
    simulated store, price response is set by our assumption for `<n_rest>` of the 50 products. For
    `<n_strong>` of them it is stronger than the sales data suggest, which may favour methods that set
    prices, our trained policies included." `<n_strong>` counts the `edge_inelastic` and the
    `wrong_sign` SKUs;
  - the elasticity-down levels stand beside H2's result, with the words of 8.6 (D-0479);
  - S10's three-way split goes beside every pricing claim (7.5);
  - the paper never calls the simulator calibrated for price response, and never uses the word for
    elasticities without "`<n_data>` of the 50 SKUs" beside it (D-0479);
  - RQ3's elasticity family is presented as the measurement of what a wrong elasticity costs each
    arm, by elasticity source. Edge SKUs have `r = 1` in every world, so the trained policies never
    saw elasticity variation for them in training. The paper reports the elasticity shift for them
    separately, with 8.6's reading note;
  - the points marked D-0479, here and in 8.6, were written after the source counts were known
    (D-0469) and before any arm had a score;
  - if the little-pricing-value rule also applies, the paper says it is in effect an ordering study
    with markdowns, or what stands in its place above.

  If the rule does not apply, but more than 50% of the short or of the medium shelf-life SKUs are not
  `data`, the paper says so beside every pricing claim.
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
    - **What H* leaves out is printed beside it** (D-0268). H* declines to stock a perishable on which
      no case is expected to pay, so `WR_c` is the write-off rate of what this rule chooses to stock, not
      of the whole assortment. For each perishable class, over the same 30 episodes: `U_c`, the share of
      SKU-days that begin with nothing on hand and nothing on order and on which the arm orders nothing
      (`unstocked_sku_days_by_class`, 5.1), for `heuristic`, `naive` and `oracle`. It selects no sentence.
    - **Each of the three spoilage sentences below then continues:** "It left `<c>` items unstocked on
      `<U_c>` of SKU-days, items on which its rule expected no case to pay." The clause is about
      `heuristic` only. The case rule is the usual reason, not the only possible one. At a 3-day life and
      a margin of 0.25, or slightly less where rounding to the cent raised a cheap item's cost, attempt
      0's safety factor is below 0. If the department then sold nothing, or very little, on the weekdays
      an order must cover, nothing is ordered although a case pays (D-0300; ledger event 2792). So `e_c`,
      the number of the class's unstocked SKU-days on which a case was expected to pay, is counted on the
      same 30 episodes before printing (10.1). If `e_c` is above 0, the clause reads instead: "It left
      `<c>` items unstocked on `<U_c>` of SKU-days (`<u_c>` SKU-days). On `<e_c>` of these its rule
      expected a case to pay, and on the others it expected none to." Here `u_c` is the count behind
      `U_c`. If 10.1 reports no `e_c`, the clause reads: "It left `<c>` items unstocked on `<U_c>` of
      SKU-days", and the paper says that no reason is given because the count could not be made. For
      `naive` and `oracle` the share is printed as a number, with no reason given (prof-or T3.1 r2 m2).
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
| Heuristic class | base-stock or (s,S) plus a price rule | class H*: base-stock or (s,S) with expiry-triggered markdowns; a shelf-life-aware critical ratio with an additive safety offset on the reorder point, `S = s + q`, the reorder-gap cap on perishables only, outdating-adjusted ordering, orders capped at `Q_max`, sales corrected for the price charged, sold-out days read as lower bounds on demand, a floor on the estimate, department weekday factors, and a case rule with a second look for perishables (D-0268); formulas per SKU, at most 15 shared parameters tuned (4.10) | replaced at G1; formulas fixed at G1 r2 and r3 | prof-advisor G1 B1; prof-or G1 r2 B2, B3, M5, r3 B4 | D-0102 |
| Attempt 0 fixed by hash | not stated | every arm's attempt-0 file hashed before its first scored dev run; PPO's T3.5 pilot run once on that file (4.2, 4.3) | new at G1 r2 | prof-rl G1 r2 B3 | D-0095 |
| Static-price gain H* forgoes | not stated | S13: per test pair in NS units, from the true parameters, printed beside C2.1 with a fixed sentence (7.5) | new at G1 r3 | prof-or G1 r3 M7 | D-0098, D-0102, D-0100 |
| H*'s capacity-clip rate | not stated | share of SKU-days whose order the capacity clip reduced, by shelf-life class, reported in the pilot (4.10, 10.1) | new at G1 r3 | sim-engineer's v1.5.2 cross-check | D-0101, D-0102 |
| Pre-attempt-0 dev scoring | allowed, reported | none; audited at each freeze (4.2) | replaced at G1 | prof-rl G1 B2 | D-0095 |
| naive's replenishment | sales only | sales plus write-offs (4.5) | replaced at G1 | prof-or G1 M1 | D-0085 |
| Oracle quality | brute force on tiny instances | plus exact DP on full-length single-SKU instances in both price modes (4.5) | extended at G1 | prof-or G1 M3 | D-0085 |
| Pilot timing | before or after G2 | after T2.12 and T2.9 (10.1) | fixed at G1 | prof-or G1 M2, prof-rl G1 M2, integrity-auditor G1 M1 | D-0081, D-0095 |
| H4a | none | direction-free slope test (1, 8.6) | new at G1 | prof-advisor G1 M1 | D-0084, D-0091 |
| H4's scale | the level's own `D` | the level's own `D` and the pair's `D` without shift, and both must reject (1, 8.4, 8.6) | first amendment | prof-rl and prof-advisor, T3.3 (events 2426, 2427) | D-0349 |
| Bite check on dev | after the campaign only | also in the pilot on dev worlds, oracle only, report only (8.9) | new at G1 | prof-advisor G1 M4 | D-0091 |
| H2's sensitivity | none | minimum detectable difference and equivalence power from dev pairs (7.8) | new at G1 | prof-stats G1 M1 | D-0090 |
| Cut timing | none | only before the campaign's first official run (10.9) | new at G1 | prof-stats G1 M2 | D-0090 |
| Uniqueness key and retries | campaign count | one completed episode per key; retries noted first (7.1, 10.4) | new at G1 | prof-rl G1 M3 | D-0090, D-0306, D-0376, D-0381, D-0389 |
| T3.4 cross-check | agreement "within noise" | Welch equivalence at 0.05 against SB3 PPO (4.3) | fixed at G1 | prof-rl G1 M4 | D-0095 |
| P44 and P46 | declined | exact re-scoring (S12) | registered at G1 | prof-or G1 M4 | D-0087 |
| Seal audits | shift worlds, non-official runs | declared against loaded family for every run; shifted train and dev worlds (4.1, 8.8) | extended at G1 | prof-rl G1 B1 | D-0082, D-0089 |
| Calibration rules | by decision at T2.4 | env_spec 5.3, fixed before data (3.5, 8.2) | cited at G1 | prof-stats G1 M3 | D-0093, D-0099, D-0089, D-0304 |
| "Long-horizon" | in the working title | not claimed (7.6) | dropped at G1 | prof-advisor G1 M2 | D-0090 |
| Duty map | none | 10.10 | new at G1 | prof-rl G1 M1 | D-0095 |
| Confirmatory statistic and test | difference of IQMs, stratified bootstrap | mean paired difference over per-pair seed means; sign-flip test on the raw mean | replaced in round 1 | exact error rate at 1-2 seeds per world (prof-stats B1, M4) | D-0090 |
| Generalisation beyond the test stores | two-level bootstrap | none claimed; per-store table | replaced in round 1 | three clustered stores support no such interval (prof-stats M2) | D-0090 |
| Training-procedure wording | not stated | none: every claim is about these trained policies; seed values shown, not tested | changed in round 2 | v1.1's two-test rule had a size of about 0.055 (prof-stats N-B1) | D-0090 |
| The test's statistic and null | studentised mean, "exact" | raw mean; the sharp null stated; skew direction stated | corrected in round 2 | prof-stats N-M1 | D-0090 |
| Title rule's scope | not stated | these trained policies (13.4) | fixed in round 2 | prof-stats N-B1 | D-0090 |
| H4's practical-size condition | none | C2.1's estimate at least `δ`; support means "fell below `δ`" | new in round 2 | prof-stats N-M3 | D-0084, D-0306 |
| Envelope over SKUs; extension | maximum; replace levels | median over drawn SKUs; keep levels and add beyond | changed in round 2 | prof-stats N-M4 | D-0084 |
| Prompt guard | none | the fresh-dev guard against attempt 0; bias toward H1 stated | new in round 2 | prof-stats N-M2 | D-0064 |
| End-game across windows | train-window ends | every published window end, every arm; the T2.9 probe gates tuning, by its size and with a control in mid-episode | extended in round 2; the gate's form in the third amendment | prof-rl r2; T2.9a | D-0095, D-0309, D-0310 |
| Seal on shift and variant worlds | assumed | the harness, by the family that a run declares; loader, freeze and ledger audit beside it | new in round 2; the harness since the fifth amendment | prof-rl r2; Q-023 | D-0089, D-0308, D-0426 |
| Margin band before T2.4 reads M5 sales | not stated | P30 recorded before T2.4 reads any M5 sales; a later change is a deviation; checked at G2 | new in round 2; trigger moved at G1 | env_spec 5.2 step 0, T1.6 r3 R2 | D-0089, D-0093 |
| Elasticity source split | none | three ways (data, weak, edge), beside every pricing claim | new in round 2 | env_spec T1.6 r3 R3 | D-0089 |
| H2's falsifier | "not applicable" | defined, both directions reported | replaced | every hypothesis needs a result that counts against it | D-0090 |
| Smallest difference of interest | none | `δ` = 0.05 NS | new | equivalence wording, H4's condition 3, flatness | D-0090 |
| Multiplicity | no correction | Bonferroni within families, none across; secondary count stated, no "ahead" for secondary results | replaced | each family answers one question (prof-stats M6) | D-0090 |
| Bootstrap | 10,000 resamples | 20,000, seed 20261223, descriptive only | replaced | | D-0090 |
| Monte Carlo error | not stated | second seed 20261224; unstable results flagged | new in round 1 | prof-stats m3 | D-0090, D-0306 |
| H1's detectable difference | not stated | recorded at T4.4's end (7.8) | new in round 1 | prof-stats M7 | D-0090 |
| Missing episodes | complete-case | complete-case plus two imputations (S5) | extended in round 1 | prof-stats M5 | D-0090, D-0306 |
| Number of comparisons | "stated in the paper" | 7.5 | closed | | D-0090, D-0306 |
| Title | PLAN.md: it changes if a tuned heuristic beats every learner | 13.4 | made precise | | D-0090, D-0306 |
| Normaliser | open | model-oracle, a reference policy; hindsight if the oracle fails T3.3's checks; never changed afterwards, except by 4.5 | closed by rule | the rule reads validity checks, not scores | D-0085 |
| What the reference planner may play | not stated | the exact plan where it fits the work budget; elsewhere the best of four kinds of plan, two of them order-up-to rules of the heuristic's kind at true parameters; shares by kind always printed; final (4.5, 5.4) | first amendment | prof-or, prof-rl and prof-advisor, T3.3 (events 2425 to 2427) | D-0288, D-0295, D-0355 |
| Cash floor | open, "decided with prof-or" | none (adopts D-0033); stock value reported | closed | section 5.3 | D-0085 |
| H4's nominal comparison | not stated | C2.1 only | fixed in round 1 | prof-stats B2 | D-0084 |
| H4's conditions | point-estimate crossing | per-pair slope test; outermost level below `δ` | replaced in round 1 | prof-stats M1, M3 | D-0084 |
| Shift families and levels | five families with 2 to 5 levels, ranges from the calibration's uncertainty | 8.1 grid plus the widen-only rule of 8.2 | replaced | related_work sec. 5, item 4; prof-advisor's T1.2 r2 | D-0084 |
| Calibration envelope | "the calibration's uncertainty" | defined in 8.2 | defined in round 1 | prof-stats M10 | D-0084, D-0304 |
| "Spoilage rate" family | spoilage rate x1.5 and x2 | shelf-life divisor, both directions | renamed | spoilage is deterministic in env_spec | D-0084 |
| Cost family | "unit cost" | books that misstate the unit cost | renamed in round 1 | env_spec r1 P3 | D-0084 |
| Visibility groups | two | three | changed in round 1 | env_spec r1 P1 | D-0084 |
| RQ3 outcome categories | none | B, N, Z, R, U and M, with fixed sentences | new | the lead's brief; the reverse crossing from prof-advisor's T1.2 r2 | D-0084, D-0306 |
| Train-world spread | not stated | draws truncated inside the innermost shift level; levels labelled for spread | new | RQ3 must measure transfer, not interpolation | D-0084, D-0308 |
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
| Keep rule | a band from three evaluations | paired thresholds per arm, and a gain before the last 28 days (4.2) | replaced in round 1; the second condition in the third amendment; the stops and what is on file first in the fifth | prof-stats M8; T2.9a; T2.9c | D-0095, D-0309, D-0426 |
| PPO training seeds | 5, or 10 if the SD is above 0.05 | 10, fixed | replaced in round 1 | prof-stats m6, prof-rl major | D-0095 |
| Flatness | signed difference, between-seed band | absolute difference below `δ/2`, with a direction | replaced in round 1 | prof-rl B1 and major | D-0095 |
| State between episodes | not stated | a fresh arm per episode, order-invariance test | new in round 1 | prof-rl B2 | D-0095 |
| Evaluation seeds | 10 per world | 0 to 9 | confirmed | section 6 | D-0095 |
| Checkpoint, early stopping, evaluation action | not stated | final checkpoint; none; the mode | new | closes forking paths | D-0095 |
| Order of freezing | "before the arm's test run" | every arm frozen before any test run (10.1) | made stricter | stops one arm's test results reaching another's tuning | D-0095 |
| Reproduction tolerance | open | 10.8 | closed | | D-0095 |
| Retries | "may be retried" | 10.4; timeouts never count | closed | prof-stats M5 | D-0095, D-0064, D-0306, D-0376, D-0381, D-0389; in tuning and practice D-0427 |
| Fine-tuning budget | "set in the T5.1 memo" | the rule in 4.6 | closed by rule | the tier is decided at G4 (D-0011) | D-0095 |
| Prompt attempts | 8 per model | the baseline plus 8, kept on any paired improvement that also gains before the tail | confirmed; keep rule changed in round 1 and in the third amendment | prof-rl major; T2.9a | D-0064, D-0309 |
| Designer knowledge | not stated | every designer may know env_spec 5.1's form (4.8) | new in round 1 | prof-rl major | D-0064 |
| Practice episodes | 5 | 6 | replaced | one per dev world | D-0064 |
| Policy-as-code | 30 iterations; who edits open | 30 iterations; a scripted API loop with model A | closed | logged, reproducible, bounded cost | D-0064 |
| pac-B | "if budget allows" | the cost rule, step 2 | closed | | D-0064 |
| LLM subset | 6 worlds x 2 seeds | 24 pairs to start, cut by 9.6 | replaced | H1's precision comes first | D-0064 |
| Context policy | open | 9.3 | closed | env_spec 14.2 leaves it to the protocol | D-0064 |
| Invalid-output fallback | open | env_spec 14.2 (D-0034); call-level handling in 9.4 | closed | env_spec owns action validity (D-0043) | D-0064 |
| Price plausibility, pricing regime, cost sensitivities | not stated | S6 label, S8 and S9 registered; the rest declined (13.1) | new in round 1 | env_spec r1 P6, P7 | D-0087 |
| Heuristic's price rule | markdowns | list plus a shared static offset `b`, or the lower index at which a perishable case earns most, plus markdowns to any allowed lower level triggered by stock (4.10; D-0268) | extended in round 1; per-SKU static level replaced at G1 r2 | env_spec r1 P5; prof-or G1 r2 M6 | D-0087, D-0102 |
| Which assumption ranges are run | implied for every range ("sensitivity") | one table: each range run by S8, S9, S12, an envelope or the grid, or not run, with a reason (13.1) | new at T1.10 | prof-or T2.5 r1 B1 | D-0113 |
| Lead time's down direction | none, "the shortest default cannot be shortened" | none: every default is 1 day (env_spec P38); an envelope's end over classes is the largest distance; lead time reaches +6 (8.1, 8.2) | corrected at T1.10 | prof-or T2.5 r1 M3 | D-0116 |
| P42 share check | one share, in T2.5 | four cells by shelf-life assignment and pack_min, with a pack and cover report, in T2.5a (10.10) | extended at T1.10 | prof-or T2.5 r1 M1, M2 | D-0114, D-0115 |
| Calibration-envelope label where a range differs by class | one label, from the widest class (v1.5.5) | one label per class; "inside" only if inside for every class (8.2) | corrected at T1.10 r2 | prof-or T1.10 r1 MA | D-0120 |
| Envelope label where a class's range has separate endpoints | the widest endpoint (D-0120's arithmetic) | inside only if every endpoint stays in its own closed range; unit-cost and shelf-life labels tabled (8.2) | corrected at T1.10 r3 | prof-or T1.10 r2 MC, r3 m-h | D-0125 (superseding D-0120 in this part only), D-0129 |
| Store realism | "beside" Census and EIB-121 (D-0108) | `RGM` and `WR_c` of H* attempt 0 in the pilot, fixed comparison sets and bounds, fixed sentences, no value changed (13.5) | new at T1.10 | prof-or T2.5 r1 M4, M5 | D-0117, D-0118 |
| Store realism figures, as printed | point estimates | each with its descriptive bootstrap interval, the sentence chosen by the point estimate; the margin sentence says the assumed band largely sets `RGM`, and names the M5 retailer's consolidated rate in the set (13.5) | extended at G1 r5 | prof-stats G1 r5 M3, m4; prof-advisor G1 r5 m2 | D-0117, D-0118, D-0123 |
| Practice reflection's input | "the wrapper's end-of-episode summary", not defined | env_spec 14.2's summary: book-value accounting of the arm's own episode, means per day, profit included; episode e played with playbook e − 1; only the reflection call reads it. Its profit compares SKUs within an episode, not playbooks across stores; the frozen playbook's SKU-label count is reported beside C3.1; the playbook is read against 9.2 at its freeze (9.7, H3) | defined before G1 r5; its reason corrected at G1 r5 | lead seq 675; prof-stats G1 r5 M2, m6; prof-advisor G1 r5 m1; prof-rl G1 r5 minor | D-0149, D-0156 |
| Inputs constant in PPO's training | not stated | the inputs env_spec's rules fix in every unshifted, unvaried world (no shift, no variant, free regime), after attempt 0's fixed feature map and before any normaliser, held at their fixed value; the same for every seed; inputs that one run's training left constant counted, not held (`untrained_input_days`), and entering at a structural scale listed per field; how often a rarely-varied input was clipped bounded above by `clip_input_days` and its per-field input-days, silent on moves inside the clip, read descriptively against the frozen arm's share on S7's dev pairs; every attempt's normaliser that divides by an estimated spread clips, at no more than 10, and no evaluation updates it; one evaluator at every dev checkpoint and in both cross-check implementations; the shares stated to bound frequency, not effect; a held-input day at nominal a bug with a fixed remedy; a two-sided freeze check (4.3) | new at G1 r5 (empirical, D-0152); made structural at G1 r6; scoped and scaled at G1 r7 and r8; the clip count refined at G1 r9 and r10 | prof-rl G1 r5 blocking; prof-rl, prof-stats, prof-or G1 r6 blocking; prof-or G1 r7 B1, M1; prof-stats G1 r7 M1; prof-rl G1 r8 majors; prof-advisor G1 r9 M1, M2; prof-rl G1 r9 major; all four professors G1 r10 | D-0159 (superseding D-0152), D-0167, D-0168, D-0170, D-0172, D-0174, D-0175, D-0176 |
| H4's elasticity directions | confirmatory | confirmatory, with H*'s fixed book elasticity stated in H4 and 8.6 | first amendment | prof-or T3.1 r2 M1 | D-0268 |
| H4's summary counts | over the nine | given twice, over those that ran (naming those that did not) and over those whose levels move no held input, naming the ones left out; lead time marked in the day-0 group (8.3, 8.6) | new at G1 r6 | prof-advisor G1 r6 M-A; prof-stats G1 r6 M1 | D-0161, D-0306 |
| H3's replication | "replicates that in a different business" | Shen's question, not his conditions: a different business, a weaker practice signal and a harder transfer; three exploratory candidate reasons, practice conditions first (1, H3) | qualified at G1 r6 | prof-advisor G1 r6 M-B; literature-scout's memo | D-0162 |
| Margin sentences' direction | "worth more at higher margins, so ... may overstate" (and its mirror) | no direction: through the Lerner tie the margins set the price responses, and the net effect is not signed (13.5); P30 stays | corrected at G1 r6 | prof-advisor G1 r6 B1; prof-or G1 r6 B2 | D-0160 (superseding D-0158) |
| H4's lead-time direction | confirmatory | confirmatory; that the design may shape it, with no known sign, is stated in H4 and 8.6; the dev bite check also runs +4 (8.9) | made explicit at G1 r5; the claimed lean dropped in the first amendment | prof-rl G1 r5 major; prof-stats G1 r5 m3; prof-rl, prof-stats and prof-or T1.11 r1 | D-0153, D-0258, D-0353 |
| H2's prior; lead-time scope | open in both directions | tilted towards H* on the order side by the 1-day lead times; no world has books that show a lead time above 1 day (1, 13.1) | corrected at G1 r5 | prof-advisor G1 r5 M1 | D-0154 |
| Envelope label's wording | "beyond the statistical calibration envelope" for every family | kept for elasticity and demand level; "beyond the assumed range" for lead time, shelf life and unit cost (8.2, 8.6) | corrected at G1 r5 | prof-stats G1 r5 M1 | D-0155 (superseding D-0120 and D-0125 in this wording only) |
| What people and agents may see of the test stores | not stated | nothing, until 3.5's L3 opens it | new in the second amendment | T2.6c gap 6 | D-0308 |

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
| section 7 and L12, what the end of an episode leaves open; P36 and P38, which set the tail | 4.2, 4.7, 5.1, 7.5 (S15) |
| section 9, truncation, and D-0033, no cash floor | 5.3 |
| section 10, observation and fixed SKU positions (D-0047); section 11, what the agent cannot see and when shifts show | 3.4, 9.2, 8.3, 11.2 |
| sections 6 and 14.2, clipping, the per-SKU fallback (D-0034) and the pricing regime (P47) | 9.4, S8 |
| section 14.2, the end-of-episode summary (D-0149) | 9.7 |
| section 17, L20: every book lead time is 1 day in every world, so the pipeline is empty at every unshifted observation; which arms that favours, both sides (D-0116, D-0153, D-0154) | 1, H2, H4, 4.3, 8.6, 13.1 |
| sections 3, 6 (the pricing regime, P47), 8 (capacity), 10, 12 and 12.1: which observation inputs the rules fix in every unshifted, unvaried world, and which a shifted or variant world can move, for T2.6's list and the held set `C`; the observed fields that give the structural scales (D-0159, D-0167, D-0170) | 4.3, 10.10 (T2.6) |
| section 5.1, the dispersion floor, its ceiling and which k each report uses (D-0157, D-0163, D-0309) | 10.10 (T2.4), 13.1 |
| section 14.3, `static_profit` written only in `naive`'s official episodes (D-0103) | 5.1, 10.10 |
| section 12, how each shift factor acts (D-0032 option (c)) | 8.1, 8.3, 8.6 |
| section 13, the world key and the world ID (D-0304, D-0308) | 3.5, 6, 7.2, 8.10, 9.5, 9.7, 10.10 |
| section 13, the secret part of the world key (D-0309) | 3.5 (L3), 4.1 (control 3), 10.1, 10.10 (T2.4, T2.6), 11.1, 13.1 |
| section 14.4, the privileged channels and what each bound is | 4.5, 5.4 |
| section 14.5, the arm view, and the arm's own process in every scored episode (D-0309) | 4.1 (controls 1 and 3), 4.3, 4.7, 9.4, 9.8 |
| section 5.3, calibration rules fixed before any data are read: suspect runs, holdout, candidates and criterion, second fits (D-0093; D-0099 for the candidate set) | 3.5, 8.2, 10.1 |
| section 14.3, `static_profit`, the per-SKU static profit at each grid index (D-0100) | 5.1, 7.5 (S13) |
| section 14.7, which runs may load which worlds (D-0082), and the check of every world before the seal (D-0308) | 3.5, 4.1, 7.1, 8.8, 8.9, 10.10 (T2.6) |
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

- The harness reads which worlds a run declares, and not which files it loads (4.1). The loader, the
  freeze and the audit of 4.1 stand beside it for that reason.

### 16.5 What v1.5 needs from env_spec

- **One request from this protocol** (prof-or G1 r2 M6; D-0096, as carried by D-0102). env_spec 5.2's "Parity" bullet says
  the heuristic's price rule "can hold any allowed grid level as a static per-SKU price". Under class
  H* (4.10) it should say instead: the heuristic's price rule holds list plus a shared static offset, or,
  for a perishable whose case outlasts its demand, a lower level computed from book values (D-0268),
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
