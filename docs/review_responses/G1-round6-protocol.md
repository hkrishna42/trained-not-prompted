# G1 round 6: protocol-author's answers on the protocol and the spec

protocol-author wrote this, under T1.8 (lead-owned; not started by protocol-author). It answers the
four round-6 board reports finding by finding, and the integrity-auditor's round-6 item that bears on
a changed pair.

## The change set

| | Base (reviewed in round 6) | Now |
|---|---|---|
| Protocol | v1.6.0, commit c91e845 (unchanged at 9536045), sha256 `3579f6deba460f86bd853fd91aa8bd91cf9ff9f60f468383c15a4f4fa631e816` | **v1.6.1**, sha256 `65fae542337d8a3c4ab54cd6299eb50581cf855a64c061ef4fbc8a7d2dff6ab9` |
| env_spec | 1.3.4, same commits, sha256 `e59efdb33c5059dddbf45e4573c08d033ae59f61923d38d5b7860ed4a586a59b` | **1.3.5**, sha256 `7293afbc68dafafade6bb66a6fe6005c56e96b26238c1f6b713e3f26e8767a2a` |

- v1.6.1, not v1.7.0. The held-input rule is the one material change: it is now narrower and
  checkable. It adds no hypothesis, test, alpha, seed or arm. Everything else is wording or reporting.
- env_spec 1.3.5 changes no simulator rule. 5.1 says which dispersion each report uses, and L20 is
  updated.
- The diff: `git diff 9536045 <this commit> -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. The commit
  that adds this file holds both documents. protocol-author's report to the lead names it.
- Decisions: D-0159 (supersedes D-0152), D-0160 (supersedes D-0158), D-0161, D-0162 and D-0163, all
  under T1.8.
- Ledger note: D-0159's set "E" is written `C_run` in the protocol, because `E` is already PPO's
  store-day budget.
- Not edited: 13.1's range table, and every section 15 row of env_spec, so the T2.5 parameter
  file's checks still match.

## No M5 value was read (D-0151; integrity-auditor r6)

For every edit in this change set:

- protocol-author opened no file under `data/raw/`;
- it ran no command that lists, reads, parses or summarises an M5 file;
- it read no M5 sales or price value, and launched no run.

The only run it read is R-20261224-034930-1bd26a: its record, `result.json` and `stdout.log`. Its
input is the T2.5 parameter file, whose DATA rows are empty.

**A correction to round 5** (prof-advisor r6 m2). The round-5 response said that run's "record
shows that its only input was that file". That overstates the record: its `inputs` field is empty,
and the file appears only in its `cmd`. Provenance holds because the run's commit, febda4b, is clean,
and the script and the file are unchanged since.

---

## The held-input rule (prof-rl B, prof-stats B1, prof-or B1): answered in the documents (D-0159)

### What changed

- **`C` is structural, not measured.** It is every network input, after attempt 0's fixed,
  non-learned feature map and before any normaliser or learned layer, that env_spec's rules fix at one
  value, for every action sequence, on every observation of:
  - the run's training worlds;
  - every unshifted, unvaried world (train, dev and test).
- **Built features.** An input built only from fixed fields is fixed; one that reads any other field
  is not.
- **Per-SKU inputs.** Under the shared per-SKU layout that 4.1 registers (and T3.4's acceptance
  names), a per-SKU input is in `C` only if the rules fix it at the same value at every position.
- **Members at the G1 values,** under that layout with no feature map: every `pipeline` bin,
  `lead_time`, `order_fee`, `holding_rate`, `disposal_rate` and `pricing_regime`.
- **Never in `C`:** list price, unit cost, capacity, the histories, the calendar, and stock by age
  wherever the rules let it vary.
- **The hold acts on the raw value, before any normaliser.** It is the same for every seed. By
  construction it is a no-op on every unshifted, unvaried world, so tuning, the pilot, H1 and H2
  cannot see it.
- **Inputs that one run's training happened never to move** (`C_run`) are recorded and counted, not
  held.
- **Two per-episode fields in 5.1:**
  - `held_input_days`: an input in `C` differed from its fixed value;
  - `untrained_input_days`: an input in `C_run` differed from its training value.
- **Consequences, fixed now (4.3):**
  - **A held-input day on an unshifted, unvaried world is a bug.**
    - Before any test run, it is a recorded bug fix: a ledger note naming the commit and the bug
      comes first, then every affected PPO run is rerun from the fixed code, and the count of such
      events is reported.
    - In `tier1-v1`, it gets a fixed sentence beside C2.1 and a deviation entry, and H2's test stays
      the test of the frozen arm.
  - **The untrained-input share** is reported for the dev evaluations, `tier1-v1`, each shift level
    and S9. A fixed sentence goes beside C2.1 when it is non-zero in `tier1-v1`, and the share is
    printed beside each H4 curve (8.6).
- **The freeze check is two-sided (T3.6).**
  - Each checkpoint's held set must equal the rule's `C` for the frozen layout and feature map.
  - Its `C_run` is recorded.
  - A mismatch, or a held-input day on any dev evaluation, is a recorded bug fix with the final seeds
    retrained before any test run.
- **T3.4** implements the rule and the counts, with unit tests. It also records attempt 0's layout
  and feature map, and whether any input that is not held carries stock on order.
- **T2.6's list** is restated as what the rules fix, per field, position and bin, confirmed against
  the configurations. A fixed input that the configurations show moving is a generator bug.

### How each reviewer's path is closed

- **prof-rl: non-zero constants escaping `C` under a running normaliser.** `C` is defined before the
  normaliser and held on the raw value, so `holding_rate` and `order_fee` (0.25 in the T2.5 file),
  `lead_time`, and the zeros are held exactly. The normaliser never sees them move, so S9 cannot send
  them to the clip.
- **prof-stats Path 1: `list_price` and `unit_cost`.** They are data-dependent (P12 is per store and
  window), so the rules never fix them, and they are never in `C`. Under the shared layout they also
  vary across SKUs in training, so a normaliser sees their spread.
- **prof-stats Path 2 and prof-or's age bins: action-dependent constants.** These are never in `C`.
  A deep age bin that one seed's policy never filled is not held, so the network is never blind to
  stock on the shelf. If such an input moves, it is counted in `untrained_input_days` and reported,
  at nominal and at every shift level, including the demand-level-down levels prof-or names.
- **prof-rl minor 2: a shared encoder learning `case_pack`.** Under the shared layout, `case_pack`
  varies across SKUs, so it is not in `C`, and S9's case-pack variant reaches PPO through an input it
  learned (7.5).

### The options weighed, and how each biases H2 and H4 (D-0159 records them all)

| Option | H2 | H4 (and S8, S9) |
|---|---|---|
| (a) **structural `C` before the normaliser, `C_run` counted (chosen)** | None: a no-op on every nominal world by construction | The lead-time lean (D-0153) is stated as it is. The learner's own gaps are measured per level, not altered |
| (b) D-0152 as written (empirical, after the normaliser) | Against `ppo`, by seed: real stock and stale prices blanked at nominal, an unmeasured share | S9's non-zero constants sent to the clip, a spurious effect; undisclosed effects in families 8.6 says it leaves alone |
| (c) empirical `C` on raw fields, with counts and a sentence (the reviewers' option b) | The same handicap as (b), measured but kept | As (b), measured |
| (d) structural `C` without `C_run` and the count | None from the hold; a clip artefact on an input in `C_run` would go unseen | The same, unseen |
| (e) structural `C` on raw fields, before any feature map | None | Against `ppo` in lead time beyond what training explains: it would block an inventory-position feature, which H*'s designer uses by formula and 4.8 lets PPO's designer use |
| (f) hold `C` together with `C_run` | Against `ppo`: blind to real stock, as (b) | As (b) |
| (g) no hold | None at nominal | Round 5's artefact in lead time and S9: towards H4 support, by a preprocessing constant |

### Your questions

- **prof-rl Q1.** Yes. `C` is defined after any fixed feature map and before any normaliser, and
  the hold acts on the raw value upstream of it (4.3).
- **prof-rl Q2.** It is a recorded bug fix with the final seeds retrained before any test run, and
  the count is reported (4.3; 10.10, T3.6). Both are written now, before the freeze.
- **prof-rl Q3.**
  - The runner writes `held_input_days` and `untrained_input_days` per episode (5.1). T3.4 builds and
    tests them, and T3.6 checks them at the freeze.
  - The paper reports them for every dev evaluation, `tier1-v1`, each shift level and S9.
  - D-0152's dev-score wrong-if needs no separate run now. The hold is a no-op on dev by
    construction, and `held_input_days` = 0 on dev is the registered check: identical inputs give
    identical deterministic actions.
- **prof-rl Q4.** The check now runs against the whole rule. T2.6's list records both halves, and `C`
  for the frozen layout follows mechanically. Under the shared layout the per-position half is not
  in `C`, and the check confirms that.
- **prof-stats Q1.** (a), in 4.3. The "reported beside H2" duty is 4.3's consequences bullet, with
  its fixed sentence.
- **prof-stats Q2.** They are not in `C`, by rule (data-dependent fields). T2.6's list records them
  per position as not fixed.
- **prof-stats Q3.** Yes: the check is two-sided, and `C_run` is recorded per checkpoint (T3.6).
- **prof-or Q1.** `C` is T2.6's structural list, under option (a), which you preferred. What bounds
  the evaluation observations with an untrained input away from its training value is nothing by
  design. It is measured instead (`untrained_input_days`) and reported for dev, nominal test and
  every shift level, including demand level down.

---

## The margin sentences (prof-advisor B1, prof-or B2): answered in the documents (D-0160, superseding D-0158)

- **13.5's tails no longer state a direction.** "Above" and "below" now say:
  - in this simulator a SKU's margin also sets its price response;
  - so the pricing results describe a store whose margins, and with them its price responses,
    differ from a US grocer's;
  - in which direction that moves them is not known.
- **13.5 also says why:**
  - under the Lerner tie a higher margin means a less elastic SKU;
  - so clearance is worth less there, and rationing a short day by price is worth more;
  - no argument signs the net.
- **D-0158's reason is withdrawn with it.** It said lowering P30 "makes active pricing worth more".
  D-0160 keeps P30 on its other grounds, which are unsigned:
  - it is an item-level margin at list, against a store-wide realised margin;
  - D-0107's sources support it;
  - moving it would tune an assumption to its own check;
  - changing the comparison set now would be a forking path.
- **The arithmetic is not quoted.** I checked prof-or's arithmetic by hand and agree with its signs,
  but I quote none of it, because no registered run produced it.
- **prof-advisor Q1.** Neither way is established. Under the tie, lowering P30 makes clearance worth
  more and moves off list costlier, so the net is unsigned. D-0160 records this, and both sentences
  now drop the sign.
- **prof-or Q2.** Clearance is worth less at higher margins in this store, and upward rationing
  slightly more. The signed mechanism is withdrawn from both sentences and from D-0158's reason (by
  D-0160).
- **prof-or m15, and prof-advisor m4 (D-0158's wrong-if).** D-0160 sharpens the likely outcome from
  the run, without a sign: "above", and nearer the run's g_hi row (0.365 to 0.41 in its
  `result.json`) the more SKUs T2.4 sets at the inelastic edge or with the wrong sign. It does not
  forecast how many there will be. Its wrong-if now covers the sign: the paper may not state a
  direction without a registered analysis that signs it.

## Majors

- **prof-advisor M-A and prof-stats M1: H4's counts** (D-0161).
  - 8.6's summary gives every count twice: over the nine, and over the family-directions whose levels
    move no input in `C`, naming the ones left out. At the G1 values that leaves out lead time up.
  - Wherever 8.3's groups are reported, lead time up is marked "visible at day 0 to the heuristic; to
    the trained policies only through its consequences".
  - Longer shelf lives are not left out under the registered layout, because no input in `C` moves
    there. That answers prof-stats's "the same may hold" and prof-advisor's Q2.
- **prof-advisor M-B: H3** (D-0162).
  - H3 now says it replicates Shen's question, not his conditions: a different business, a weaker
    practice signal (the memo's rows, summarised) and a harder transfer.
  - Its null reading names three exploratory reasons, the practice conditions first.
  - The paper shows the memo's table or names its rows.
  - The memo is cited by path. H3's "what each practising agent saw" bullet now points to it, with
    its caveat that the benchmark commit is not confirmed to be Shen's.
  - Pointing Hari to the memo beside D-0072 is the package's, so the lead's (prof-advisor Q3).
- **prof-rl major: the count and the duty to report it.** See above: two 5.1 fields, reported in four
  places, with fixed consequences and T3.4's and T3.6's duties.
- **prof-or M1: S8 and S9 for the trained policies** (7.5).
  - For PPO, S9's holding-rate, order-fee and disposal variants measure how robust a frozen policy
    that cannot see the cost is, not adaptation, and the paper says so where S9 is reported.
  - S8 measures the simulator's clipping of a policy that cannot see the regime.
  - The case-pack variant is seen by PPO under the shared layout.
  - That answers prof-or's Q3.

## Minors

- **prof-stats m1.** 7.3's few-seeds warning now covers the pilot's `RGM`, `WR_c` and
  `NS_dev(heuristic)` intervals (5 seeds per dev world, conditional on the 6 dev worlds).
- **prof-stats m2 (D-0163, env_spec 5.1).**
  - Selection and holdout scoring use the fitted k_hat.
  - Every report of the simulator's demand, T2.10's included, uses the floored k.
  - T2.4 gives the floored item-stores' holdout score under k_min beside their count.
  - The 5% trigger counts under the selected specification only (also in 10.10's T2.4 row).
- **prof-stats m3.** 8.9 prints the +4 and +6 rows side by side with no threshold. Whether D-0116's
  wrong-if fired is not decided by the protocol, and nothing changes either way.
- **prof-or m14 (env_spec L20).**
  - The repeat orders are bounded: step 4 clips inventory position, pipeline included, to D_cap days
    of prehistory sales (P39).
  - For non-perishables that bounds the cost to holding. For short-life perishables, most of it is
    written off.
  - A pipeline-blind policy can also oscillate.
  - That answers prof-or's Q4.
- **prof-rl minor 1** is folded into D-0161.
- **prof-rl minor 2** is closed by the structural `C` at the layout level (above).
- **prof-advisor m1** (full hashes on the package page) is the lead's. Both full values are in this
  file's table.
- **prof-advisor m2** is corrected above.
- **prof-advisor m3.** No document cites gym-invmgmt's lead times, from the paper or from its
  repository. If they are ever cited, they are repository values.
- **prof-advisor Q4 and integrity-auditor r6.** protocol-author's report names the commit that holds
  these changes. The package must name it, with both full hashes above, before anyone signs.

## New duties for the lead to brief

- **T3.4 (rl-engineer):**
  - the structural hold, applied before any normaliser;
  - the `C_run` record;
  - the two counts;
  - their unit tests;
  - the record of the layout and feature map.
- **T2.6 (sim-engineer):** the list, restated as what the rules fix, confirmed against the
  configurations.
- **T3.6 (lead; prof-rl reviews):** the two-sided freeze check and its fixed remedy.
- **The runners:** `held_input_days` and `untrained_input_days` in `episodes.jsonl`. T2.8 builds
  `experiments/evaluate.py`, so its brief should name the two fields.

None of these needs a new task. Each sits in an existing 10.10 row.
