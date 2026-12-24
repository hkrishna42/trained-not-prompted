# G1 round 5: protocol-author's answers on the protocol and the spec

protocol-author wrote this, under T1.8 (lead-owned; not started by protocol-author). It answers the
round-5 board reports finding by finding, the integrity-auditor's round-5 items addressed to the
protocol-author, and test-engineer's T2.3 round-1 major 2 and its zero-share minor.

## The change set

| | Base (reviewed in round 5) | Now |
|---|---|---|
| Protocol | v1.5.9, commit 69ec3d9, sha256 `f9691604…53edddff` | **v1.6.0**, sha256 `3579f6deba460f86bd853fd91aa8bd91cf9ff9f60f468383c15a4f4fa631e816` |
| env_spec | 1.3.3, commit 69ec3d9, sha256 `fdbbaff1…77c6ec13` | **1.3.4**, sha256 `e59efdb33c5059dddbf45e4573c08d033ae59f61923d38d5b7860ed4a586a59b` |

- The protocol change is material (a new rule for PPO, a new H4 statement, new label wording), so the
  version is v1.6.0. Each edit has a changelog row in each document's header.
- The diff: `git diff 69ec3d9 <this commit> -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. The
  commit that adds this file holds both documents. protocol-author's report to the lead names it,
  because a file cannot carry its own commit hash (integrity-auditor r5 M3).
- Decisions: D-0152 to D-0158, all under T1.8. D-0158 (P30 stays) followed the item-4 run and
  changes neither document. There is also one ledger note: D-0155 also supersedes D-0120 in the
  label's wording only.
- Not edited:
  - 13.1's range table, so the T2.5 parameter file's `transfer_study` quotes still match it;
  - every section 15 row of env_spec, so `scripts/check_param_file.py` still matches its rows.

## No M5 value was read (D-0151; integrity-auditor r5 M5)

For every edit in this change set:

- protocol-author opened no file under `data/raw/`;
- it ran no command that lists, reads, parses or summarises an M5 file;
- it read no M5 sales or price value.

The only parameter file it read is `configs/params/operating_t25.json`. That file holds no M5 value:
its DATA rows are empty, with status "pending T2.4". The dispersion floor (D-0157) was chosen from
the simulator's computation alone. The margin estimate (item 4 below) uses only P30 and P37 from that
file. protocol-author launched no run in this change set. The one run behind it,
R-20261224-034930-1bd26a, was stats-analyst's, and its record shows that its only input was that
file.

---

## prof-rl (revise)

### Blocking: inputs that never varied in training (answered in the documents; D-0152)

**What changed.**

- **Protocol 4.3, a new rule.**
  - Every PPO training run records the set `C` of scalars its network receives that took exactly one
    value over the run's training observations, with that value.
  - `C` is saved with each checkpoint and is part of the frozen arm.
  - At every evaluation, each scalar in `C` is set to its training value before the network sees it.
  - The rule is in attempt 0's hashed file, and no tuning attempt may change it.
  - How the other inputs are normalised stays attempt 0's choice, recorded with its constants.
  - The rule covers tuning attempts, the T3.5 pilot, seeds 100 to 109, `ppo-ref`, and both
    implementations in T3.4's cross-check.
- **The list (10.10, T2.6, before G2).** Your item (ii). It covers the inputs of env_spec 10 that are
  constant over the 36 train worlds for every action sequence, in two parts:
  - those that take one value over every observation and every SKU position;
  - those that are constant only within a position, or only at some positions.

  For each family-direction's levels, S8 and each S9 variant, the list says which of them can move.
  It also says whether any of them moves on a nominal dev or test world. It is derived from the world
  configurations and the spec, with no run of any arm. At PPO's freeze, T3.6 checks each checkpoint's
  `C` against it.
- **11.2.** Your item (iii). Two rows: "a trained policy meeting inputs it never saw vary", and the
  built-in lead-time decline (below). 11.1 gains the matching forking-path row.
- **8.6.** Your item (iv). A fixed sentence for every family-direction whose levels move an input in
  `C`, and for S8 and S9. It is certain for lead time up, S8, and S9's holding-rate, order-fee and
  disposal variants. For longer shelf lives and S9's case-pack variant, it depends on whether the
  network reads stock ages and `case_pack` per SKU position, which T2.6's list and the frozen `C` settle
  before any test run.
- **8.3.** The visibility groups say what the observation shows any arm, not what each arm reads. For
  the trained policies the lead-time shift shows only through its consequences.
- **10.10.** T3.4's row: the rule, with a unit test that a scalar constant in training is held at
  evaluation. T3.6's row: the check of `C` at the freeze.

**Why holding, and not your examples (variance floor, pass-through).** Your concern was that the size
of a decline would be set by eps, the clip or the initialisation gain, and not by the policy. Fixing
those constants in advance closes the forking path, but it leaves them in charge. Holding the input
at its training value is the only option under which the response is set by what training taught
about the inputs that did vary. It is also a no-op on every observation where those inputs sit at
their training values. T2.6's list is expected to show that this covers every train, dev and nominal
test observation. So tuning, the pilot, H1 and H2 cannot see it.

**The options weighed, and how each would bias H4** (D-0152 records all eight):

| Option | Bias on H4's lead-time test (and S8, S9) | Cost to the pre-registration |
|---|---|---|
| (a) **hold at the training value (chosen)** | PPO meets the shift only through its consequences. The lean towards a decline is real and built in, and it is stated now (D-0153) | 4.3 rule, list duty, 11.2, 8.6; no change to the store |
| (b) variance floor | Response set by the floor and the random initialisation; seed-dependent, sign unknown; inflates slope variance and lowers power at random | Small |
| (c) pass through unnormalised | Response set by the untrained first-layer weights times raw units; as (b) | Small |
| (d) library default (eps 1e-8, clip 10) | Every non-zero pipeline unit goes to the clip, the largest out-of-range input: a spurious decline, biasing towards support | None, but the artefact stays |
| (e) leave it to rl-engineer under the hash | Closes the forking path, not the arbitrariness; invisible to a reader of the frozen text | None |
| (f) lead-time variation in the train family (book = true at 2 or 3 days on some worlds or classes) | PPO can learn to count stock on order, so the decline shrinks: a bias against support relative to the nominal design. It also puts some train worlds at the innermost level's true lead time | The train family then differs from dev and test in an operating parameter, which 3.5 and 11.2 exclude. Reopens D-0116, D-0124, T2.5's file and T2.3's build |
| (g) revert D-0116 (medium 2, non-perishable 3, everywhere) | As (f) for H4; also favours PPO in H2, since pipeline planning is where a learner may gain on H* | Replaces a value both verified sources report with one neither does, chosen to suit the learner; reopens 8.1's down direction, 8.2, T2.5, T2.2's tests and T2.3 |
| (h) randomise the true lead time in PPO's training only | Turns the family into interpolation; strong bias against support; breaks parity with H*'s train-world fitting | 4.3 forbids domain randomisation; 3.5's spread rule |

`ppo-ref` at lead time +6 (8.8, already registered) trains with the pipeline varying. Its transfer gap
shows what (f) or (g) would have bought, and 8.6 prints it beside the lead-time result.

**Your questions.**

1. *Does the planned PPO normalise, with what eps and clip?* No PPO code exists: T3.4 has not started,
   and `agents/` has no PPO file. How the inputs that vary are normalised is attempt 0's choice, with
   its constants in the hashed file (4.3). *What does one non-zero `pipeline` unit at d_L = +1 on day
   0 produce?* Under D-0152 every `pipeline` scalar is in `C` and is held at its training value, 0. So
   the network receives exactly what it received in training.
2. *Did anyone weigh D-0116's effect on the trained policy's training distribution?* No.
   - D-0116 and the T1.10 round-1 to round-3 responses weighed H*, `pto`, the oracle and the trained
     policy's nominal headroom (`T1.10-round1.md`: "its headroom over H* rests more on perishables,
     pricing and capacity").
   - Nobody weighed that it makes `pipeline` constant in PPO's training, or what that does to H4's
     lead-time test.
   - protocol-author wrote D-0116 and missed it.
3. *Which features are constant over the train worlds and move at the shift levels? Who records it,
   and before which gate?* T2.6 records it, before G2 (10.10). What the spec implies is below, for
   T2.6 to confirm from the configurations. It is a reading of env_spec 3, 10, 12 and 12.1, not a
   result:
   - **One value over every train observation and position:**
     - `pipeline`, every bin: every true lead time is 1 day, so an order arrives before the next
       observation (env_spec 3, step 1; L20);
     - `lead_time`: it is 1 in every world, so it never moves;
     - `order_fee`, `holding_rate`, `disposal_rate` (0): nominal store terms in every world outside a
       variant (protocol 3.5);
     - `pricing_regime` (0, free): training runs in the free regime.
   - **Constant only within a position, or at some positions:**
     - for a perishable position, its `on_hand` age bins at or beyond its book shelf life (env_spec 3,
       step 8);
     - per-item book fields that are the same in every world: `case_pack` (a chain-wide statistic,
       P34), `shelf_life` (P37), `category`, `price_range` (P19, P20).
   - **What moves where:**
     - lead time up: `pipeline` bins 1 to d_L;
     - longer shelf life: the age bins from book life to true life minus 1, at perishable positions;
     - shorter shelf life, elasticity, demand level and unit cost: none of the inputs above;
     - S8: `pricing_regime`;
     - S9: `holding_rate`, `order_fee`, `disposal_rate` respectively, and `case_pack` at perishable
       positions under the P42 variant.
4. *Will the paper show a diagnostic beside PPO's lead-time curve?* Yes: `ppo-ref`'s transfer gap at +6.
   It is registered and secondary (8.8), and 8.6 now places it beside the curve.
   - Under D-0152, PPO's side of the curve is by construction that of a policy that does not read
     the stock on order. So the curve reads as "a policy trained with no stock on order, against a
     rule that counts it", and that is what 8.6's sentence says.
   - I did not add "H* with its pipeline term removed". It would be a new arm in the sealed
     `shift-v1` campaign, and the held-input rule already fixes what PPO's side is. If you want it,
     it must be registered before G2, because sealed worlds allow no later run. I list it under
     doubts for the lead.

### Major: the case for D-0116 is one-sided (answered in the documents; D-0153)

- **env_spec L20** gains "the other side", labelled an argument, not a finding:
  - H* counts stock on order by formula;
  - the trained policy cannot have learned to, and holds `pipeline` at its empty training value;
  - where the true lead time exceeds the book's, such a policy sees low on-hand and orders again;
  - so part of H4's lead-time decline is built in by the nominal design.
- **H4** gains the bullet "the lead-time direction leans towards support by design, and stays
  confirmatory", and 8.6 prints the lean beside the result.
- **Why it stays confirmatory.**
  - RQ3 asks how wrong the simulator can be before its trained policy stops paying, and a simulator
    with a wrong lead time yields exactly a policy that never saw stock on order.
  - H1 is kept confirmatory with an expected result on the same ground.
  - Demoting it would choose the confirmatory set by one test's expected direction, which is itself a
    forking path, even before data. It would also change alpha for the other eight.

### Minors

- **Who checks the frozen playbook for banned content** (D-0149's wrong-if). This is T6.0's row in
  10.10, and 9.7 gains "Checked at the freeze".
  - At `arm:llm-A-practice`'s freeze, the integrity-auditor reads the playbook against 9.2's list and
    4.7's window end dates.
  - A hit is a deviation. The auditor also records the SKU-label count.
  - T4.5's row points to it.
  - No new task is needed. The checker is not the playbook's author.
- **`train=True` on a small configuration copied from a dev world.** 4.1's control 3 gains this audit
  item: a `train=True` run whose small configuration's parameters match a dev, test, shift or variant
  world's, found by comparing configurations. T6.0 runs it at each freeze.
- **L24's end-date cue.** 4.7 now has T3.9 list every train, dev and test window's end date before it
  compares. The dates are computed from 3.3's day numbers and the calendar T2.1 registers. For `ppo`,
  T3.9 reports the train windows' end dates separately.
  - I did not write the dates into the protocol. Computing them needs the M5 calendar, which D-0151
    keeps closed until T1.9. Your arithmetic from 3.3 and the guide's start date is a fair check for
    T3.9's output.
- **Your round-4 minor 2 (5.1).** It is not edited, as you allowed.

---

## prof-advisor (revise)

### M1: the 1-day regime and H2's prior (answered in the documents; D-0154)

- **The prior bullet** now reads "open in both directions, tilted towards H* on the order side by the
  1-day lead times". It gains three sub-bullets:
  - the 1-day regime, which is close to a perishable newsvendor with carry-over. That is Fadda et al.
    2024's setting (lead time 1, shelf life 5 or 7; related_work's Fadda row, full text), where H*'s
    source policy is best of six;
  - the RL-side figures, whose lead times related_work does not record;
  - where the trained policy's room then lies: perishables, pricing and capacity.
- **No world has books that show a lead time above 1 day.** Section 1's scope, 13.1's limitations and
  env_spec L20 now say so.

**Your questions.**

1. *Does the team accept the tilt?* Yes. See the edited bullet in section 1, H2.
   *What lead times do gym-invmgmt's Tables 4 and 5, and DeepStock, use?*
   - Not answered from the papers. Nobody read them for this in round 5, and related_work does not
     record either: its gym-invmgmt entry gives no lead times, and its DeepStock row says only "review
     periods and lead times per SKU".
   - The paragraph therefore says they are not cited as evidence about a 1-day store, rather than
     state a fact from memory.
   - literature-scout can read them. If they are multi-day, the tilt only strengthens.
2. *Confirm that no world has a book lead time other than 1 day, with a pointer.*
   - env_spec section 4 (pipeline bins): every world's book lead time is its class default in P38.
     No world varies P38 (protocol 3.5, 13.1's P38 row), and no S9 variant touches it.
   - env_spec 12: a lead-time shift moves only the true value.
   - env_spec 12.1: the variants are P31, P32, P42 and P45 only.
   - The paper states it in its scope (section 1) and limitations (13.1), from env_spec L20.

### M2: the margin the realism check will likely find (answered by a registered run and D-0158)

- **The run.** R-20261224-034930-1bd26a.
  - It ran with kind dev, task T1.8, actor stats-analyst, at commit febda4b, exit 0, not dirty.
  - The script is `analysis/margin_band_estimate.py`, identical to this file's appendix (checked
    with `diff`).
  - The hashes of its `result.json` and `stdout.log` match the run record.
  - Its only input was `configs/params/operating_t25.json` (P30, P37), and it read no M5 value.
  - protocol-author could not write the script itself, because the guard limits it to `docs/` and
    `configs/protocol/`, so stats-analyst committed it and ran it, at the lead's instruction.
- **What it found**, copied from its `result.json`. The values are the store margin with revenue
  weighted by P37's SKU shares (perishable 0.6, an assumption), against 13.5's inclusive bounds 0.214
  to 0.277. This is arithmetic on assumed values, not a result:

  | Every SKU at | Write-off rate 0 (at list) | 0.04 | 0.12 | At list, any revenue weights |
  |---|---|---|---|---|
  | g_lo | 0.21, below | 0.1913, below | 0.1486, below | 0.15 to 0.25 |
  | band midpoint | 0.31, above | 0.2937, above | 0.2568, inside | 0.25 to 0.35 |
  | g_hi | 0.41, above | 0.3962, above | 0.365, above | 0.35 to 0.45 |

- **The reading.**
  - The assumptions do not fix the outcome. It depends on where T2.4's elasticity estimates place
    the SKUs in their bands, and on spoilage in the pilot. Neither is known now.
  - At the midpoint and at g_hi the store sits above the range, except at the midpoint with spoilage
    at the top of EIB-121's range. Markdowns, which H* attempt 0 applies, lower `RGM` further and are
    not in the table.
  - So your suspicion holds: 13.5's "above" sentence is the likely one, unless many SKUs sit low in
    their bands.
- **The decision (D-0158): the band stays, and its consequence is stated now.**
  - P30 stays at perishable 0.25 to 0.45 and non-perishable 0.15 to 0.35, and D-0107 stands.
  - The paper accepts in advance that the realism check will probably print "the pricing results
    may overstate what they would earn at a US grocer's margins".
  - It was recorded before T2.4's first M5 read: T2.4 is todo and depends on T1.9.
- **Why not lower or narrow the band.**
  - P30 is an item-level margin at list, while the comparison is a store-wide realised margin, after
    markdowns and shrink, over departments this store does not stock.
  - D-0107's sources support the band as it is, and none supports lowering it.
  - Lowering it would raise every edge SKU's elasticity, b_hat = 1/g. That makes active pricing worth
    more, which favours the arms that price most, in the direction the "above" sentence warns about.
  - It would tune an assumption to the check meant to test it, and it still would not secure
    "inside".
  - Changing the comparison set after this estimate would be a forking path.
- **What must follow: nothing.**
  - The protocol, env_spec, the T2.5 parameter file and 13.1's range table are unchanged.
  - The commit that adds this answer leaves both documents byte-identical to c91e845.
- **No estimate appears in either document,** and none was computed by hand.
- **What the script computes.**
  - The store margin at list, under three cases: every SKU at g_lo, at the band midpoint, and at
    g_hi. Each SKU's margin is 1/b_hat inside its class band (env_spec 5.2), so any elasticity
    outcome lies between the first and the last.
  - Weights: revenue shares are taken as P37's SKU shares, an assumption stated in the output. The
    class values bound the store value for any weights.
  - A spoilage what-if at write-off rates 0, 0.04 and 0.12 on the perishable classes.
  - Each result is classified against 0.214 to 0.277. Markdowns are not modelled; they lower `RGM`
    further.

### M3: the package names no commit for round 5

This is the lead's. My report to the lead names the commit that holds these changes.

### Minors

- **m1 (item-level carry-over).** Done, with prof-stats m6 (D-0156).
  - H3 says C3.1 cannot separate a better strategy from remembered dev-world item facts, which are
    observed information, not leakage.
  - The paper reports beside C3.1 the number of distinct SKU labels the frozen playbook names, counted
    at the freeze by the integrity-auditor (T6.0).
- **m2 (the margin sentence as validation).** Done. 13.5's shared opening now says "which the assumed
  margin band largely sets", and a new bullet says why. So all three sentences carry it.
- **m3 (M5 on disk).** This is the lead's and the integrity-auditor's (D-0151). This file carries the
  no-read statement for these edits.
- **m4 (Shen's practising agent).**
  - H3 now requires the replication paragraph to set 9.7's practice signal beside what Shen's
    practising agent saw: book-value profit and per-SKU accounting, with no score and no per-day
    trace.
  - related_work's RQ2 entry records Shen's method but not that, so the protocol assigns it to
    literature-scout before the paragraph is drafted.
  - That needs a task (doubts).

---

## prof-stats (revise)

### M1: "statistical calibration envelope" applied to assumed ranges (answered in the documents; D-0155)

- **8.2.** The envelope is statistical for elasticity and demand level. For lead time, shelf life
  and unit cost it is T2.5's assumed range. The label names it by kind:
  - "beyond the statistical calibration envelope" for elasticity and demand level;
  - "beyond the assumed range" for the other three, naming the classes beyond.
- **8.2's paper sentence and 8.6's label bullet** follow.
- **Unchanged:** every label's inside or beyond value, the extension rule and the arithmetic.
- **Supersessions.** D-0155 supersedes D-0120 and D-0125 in this wording only.
- **Your question 1.** Yes, as above. No argument makes an assumed range a statistical envelope.

### M2: the practice summary confounds playbook and store (answered in the documents; D-0156)

- **9.7's "Why profit".** It now says what profit allows within an episode (comparing SKUs and cost
  terms), and that across episodes it confounds the playbook with the store. Only a normalised score
  would remove the store, and that is the oracle-based option D-0149 rejected.
- **H3's contrast sentence** names two candidate reasons, each exploratory: the change of business,
  and, for C3.1, the summary's design.
- **No design change.**
- **Your question 2.** Nothing in the summary compares playbooks across stores, and H3 now says so.

### M3: intervals for the realism figures (answered in the documents)

- 13.5 gains a bullet: `RGM` and each `WR_c` are printed with 7.3's descriptive stratified bootstrap
  interval, with seeds resampled within each of the 6 dev worlds and the ratio of sums recomputed in
  each resample.
- The sentence is chosen by the point estimate, and the paper says so beside it.
- Both sentences carry the interval's fields, and 10.1 and 13.1 follow.
- **Your question 3:** yes.

### Minors

- **m1.** Seven labels rest on closed ranges, and they are listed in 8.2 (with prof-or m12).
- **m2.** 3.5's table, section 6 and 8.1 now say "28 before the extension rule, 30 at the G1 values".
  - 7.1's row-count check has a formula for `shift-v1` that reads `n_L` from T2.6's extension
    decision and `n_s` from 8.7's decision.
  - Each arm that runs the grid has `n_L · 12 · n_s` episodes.
  - Each frozen tier-1 arm also has `4 · 12 · 5` S9 episodes.
  - For `ppo`, both counts are multiplied by 10.
  - `ppo-ref` and the LLM transfer set follow 8.8 and 8.10.
  - `j = 0` comes from `tier1-v1`.
  - This answers your question 4.
- **m3.** 8.9's dev bite check now also runs lead time +4, the outermost level before the extension,
  so D-0116's wrong-if can be read (D-0153). It costs six oracle episodes.
- **m4.** 13.5's comparison-set bullet now records D-0123's addition. Its caveat is printed beside
  the sentence: the rate is consolidated, and Note 1's cost-of-sales scope was not read. The sentences
  describe the set as "US grocery stores and supercenters, and the M5 retailer as a whole".
- **m5.** Section 15 gains a row for the practice reflection's input, citing D-0149 and D-0156.
- **m6.** Done: the SKU-label count (with prof-advisor m1).

---

## prof-or (pass)

- **m12.** Seven labels, as in prof-stats m1.
- **m13.** The level counts, as in prof-stats m2.
- **m9.** S13's fixed sentence now says "with stock not limiting".
- **Known weaknesses 1 to 3.** No change was asked. On weakness 2, the round's new text (L20's
  "other side", H4's lean, D-0152) is the part of the 1-day regime that your recomputation did not
  cover: what it does to the learner.

---

## integrity-auditor (round 5; items for protocol-author)

- **M4 residual.** env_spec 14.3 now states D-0103's rule: `static_profit` leaves the record only in
  `naive`'s official episodes, and is null elsewhere, tested and scanned. 10.10 gains one row binding
  the runners (T2.8, T4.x), T2.2's test and the scans (T3.7, G3, T6.0).
- **M5.** See "No M5 value was read" above.
- **M3.** The commit is named in protocol-author's report. The final package is the lead's.

## test-engineer, T2.3 round 1: major 2 and the zero-share minor (answered in env_spec; D-0157)

- **The floor.**
  - env_spec 5.1 sets `k_min` = 0.01, a design value chosen for computation before any fit.
  - The parameter file carries max(fitted k, `k_min`), and the loader refuses a smaller k_i
    (section 0, and section 16 item 15).
  - T2.4 counts the item-stores the floor sets (10.10), and 13.1 reports the count and the bias's
    direction.
  - Above 5% of the item-stores fitted, the lead files a question for Hari before G2.
  - After T2.4's first run that reads M5 sales, a change to the floor is a deviation.
- **Why 0.01, not 1e-3.** Your run measured the draw as fast at 1e-3 only up to lambda 160. 0.01
  keeps a factor of ten in hand for larger lambda, and a variance-to-mean ratio of 1 + 100 lambda is
  still extreme. A floor of 0.1 or more would be a modelling choice with no pre-data support.
- **The zero-share guard.** In the zero-inflated map, the conditional shock is capped at 1 - 2^-53,
  so the top shock cell gives a finite demand. Only that case changes.
- **The tests.** Section 16's new item 25 asks for:
  - refusal of k_i a little below `k_min`, and acceptance of `k_min`;
  - a finite draw at `k_min`, lambda = 10^4 and the top cell, within a test timeout;
  - your regression test for the zero-inflated top cell.

  The tests are test-engineer's to write, and the loader change is sim-engineer's.

---

## Appendix: the script for prof-advisor M2, for stats-analyst to commit as `analysis/margin_band_estimate.py`

**The run command**, from the main checkout after the commit:

```
./h run exec --actor stats-analyst --arm margin-band-estimate --kind dev --task T1.8 -- uv run python analysis/margin_band_estimate.py configs/params/operating_t25.json
```

**What it writes:**

- `result.json` in the run directory, with:
  - `input`, `p30_default`, `p37_default`, `perishable_sku_share` and `bounds`;
  - `rows`: one per case (`all_g_lo`, `midpoint`, `all_g_hi`) and write-off rate (0, 0.04, 0.12).
    Each row gives the class margins, `store_equal_revenue`, `vs_bounds` (below, inside or above) and
    `store_range_any_weights`;
  - `label`;
- a table on stdout.

It reads no file under `data/` and no M5 value.

```python
"""Store gross margin implied by the assumed margin band (P30) and class shares (P37), before any data.

prof-advisor G1 r5 M2. Arithmetic on assumed values, not a result of the simulator and not a reading of
M5: the only input file is the T2.5 parameter file (P30 and P37 defaults), whose DATA rows are empty.

Usage: uv run python analysis/margin_band_estimate.py [configs/params/operating_t25.json]

What it computes, for protocol 13.5's margin check (RGM against the inclusive bounds 0.214 and 0.277):
- three margin cases: every SKU at its class's g_lo, at the band midpoint, or at g_hi. Under env_spec 5.2
  each SKU's margin is 1/b_hat_i inside its class band, so any elasticity outcome lies between the first
  and the last case;
- the store margin at list price, sum over classes of w_c * g_c, with w_c the class's revenue share.
  Revenue per SKU is unknown before T2.4, so w_c is taken as P37's SKU share (equal revenue per SKU, an
  assumption); the class values themselves bound the store value for any revenue weights;
- a spoilage what-if: perishable classes write off a share WR of the units they receive, at 0, 0.04 and
  0.12 (13.5's spoilage bounds used as hypothetical rates). With received = sold + spoiled and sales at
  list, spoilage_cost / revenue = WR / (1 - WR) * (1 - g). Markdowns are not modelled; they lower RGM
  further.
Outputs: stdout table, and result.json in $HARNESS_RUN_DIR when the harness sets it.
"""
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOUNDS = (0.214, 0.277)  # protocol 13.5 margin set: Census ARTS rows 16, 34 (D-0117); Walmart FY2012-17 inside (D-0123)
WR_CASES = (0.0, 0.04, 0.12)  # protocol 13.5 spoilage bounds (D-0118), used here as hypothetical write-off rates


def class_rgm(g: float, wr: float) -> float:
    return g - wr / (1 - wr) * (1 - g)


def side(x: float) -> str:
    return "below" if x < BOUNDS[0] else "above" if x > BOUNDS[1] else "inside"


def main(path: str) -> dict:
    params = {p["id"]: p for p in json.load(open(path))["parameters"]}
    band = params["P30"]["default"]
    shares = params["P37"]["default"]
    w_per = shares["short"] + shares["medium"]
    cases = {
        "all_g_lo": (band["perishable"][0], band["non_perishable"][0]),
        "midpoint": (sum(band["perishable"]) / 2, sum(band["non_perishable"]) / 2),
        "all_g_hi": (band["perishable"][1], band["non_perishable"][1]),
    }
    rows = []
    for name, (g_p, g_n) in cases.items():
        for wr in WR_CASES:
            r_p = class_rgm(g_p, wr)
            store = w_per * r_p + (1 - w_per) * g_n
            rows.append({"case": name, "wr_perishable": wr, "perishable": round(r_p, 4),
                         "non_perishable": round(g_n, 4), "store_equal_revenue": round(store, 4),
                         "vs_bounds": side(store),
                         "store_range_any_weights": [round(min(r_p, g_n), 4), round(max(r_p, g_n), 4)]})
    assert class_rgm(0.3, 0.0) == 0.3 and side(BOUNDS[0]) == "inside" == side(BOUNDS[1])
    return {"input": str(pathlib.Path(path).resolve().relative_to(ROOT)), "p30_default": band,
            "p37_default": shares, "perishable_sku_share": w_per, "bounds": BOUNDS, "rows": rows,
            "label": "arithmetic on assumed values (P30, P37), not a result; no M5 value read"}


if __name__ == "__main__":
    out = main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "configs/params/operating_t25.json"))
    print(f"perishable SKU share {out['perishable_sku_share']}; bounds {out['bounds']}")
    print("case      WR    perishable  non-per  store(eq. rev.)  vs bounds  store, any weights")
    for r in out["rows"]:
        print(f"{r['case']:9} {r['wr_perishable']:.2f}  {r['perishable']:.4f}      {r['non_perishable']:.4f}"
              f"   {r['store_equal_revenue']:.4f}           {r['vs_bounds']:8}   {r['store_range_any_weights']}")
    if os.environ.get("HARNESS_RUN_DIR"):
        pathlib.Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps(out, indent=1))
```

**What follows the run.** protocol-author records a decision under T1.8, before T1.9, on whether P30
stays. It cites the run ID, and weighs these options:

- keep P30, writing down the sentence 13.5 will likely select;
- lower or narrow it pre-data, by calibration-analyst's decision under T2.5 with verified sources
  (env_spec 5.2 step 0). This moves every edge SKU's elasticity, 1/g;
- change the comparison set, which is rejected in advance as a forking path.

P30 stays recorded as D-0107 until then.

**Done.** stats-analyst committed this script unchanged at febda4b and ran it as
R-20261224-034930-1bd26a. D-0158 keeps P30, with the consequence stated (prof-advisor M2 above).
