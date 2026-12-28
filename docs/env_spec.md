# Environment specification: storegym

Task T1.6. Author: sim-engineer. Reviewer: prof-or.

- Round 1: written 2026-12-22 (US Eastern), commit 78a7997, sha256 `7bfc9125…42bb958b5` (the version
  `docs/reviews/task-T1.6__prof-or__r1.md` reviewed).
- Round 2: commit a996a8a, sha256 `62f7a543…4beb832f`. It answered round 1 in
  `docs/review_responses/T1.6-round1.md`.
- Round 3: commit 4d08e27. It answered round 2 in `docs/review_responses/T1.6-round2.md`, against
  protocol v1.1 (commit 9ec7374), including that version's requests N1 and N2.
- Round 4: commit d5f7522. It answered round 3 in `docs/review_responses/T1.6-round3.md`.
- Round 5: commit 214b18f. It answered round 4 in `docs/review_responses/T1.6-round4.md`.
- Round 6: commit c5a7e58. It answered round 5 in `docs/review_responses/T1.6-round5.md`. It passed
  prof-or's round 6 (`docs/reviews/task-T1.6__prof-or__r6.md`), and T1.6 closed at c5a7e58.
- Pre-freeze reconciliation with protocol v1.3 (commit 9aec75c): commit 760aaf1. It changed no
  mechanic or value. The edits are listed in `docs/review_responses/T1.6-reconciliation.md`.
- G1 round 1: commit 2031a4e. It answers the spec items of the five G1 round-1 reviews
  (`docs/reviews/gate-G1__*__r1.md`) in `docs/review_responses/G1-round1-spec.md`. Two rules change:
  the loader (D-0082) and the calibration rules (D-0083, since superseded by D-0093).
- The v1.4 cross-check (commit b011d10), G1 round 2 and the v1.5 edits: last committed at 9d48d23,
  sha256 `e3cf35c2…612c6100`. They are listed in `docs/review_responses/G1-round1-spec.md` and
  `docs/review_responses/G1-round2-spec.md`.
- G1 round 3: commit 4ffc462, sha256 `2626e621…f1ed795d`, **version 1.0**, the version G1 round 4
  reviewed. It answers ledger seq 520 in `docs/review_responses/G1-round3-spec.md`. Two rules change:
  the calibration candidate set (D-0099, superseding D-0093 in that part only) and the episode record
  (D-0100), which also fixes the sold-out flag at zero opening stock.
- T1.10: **version 1.1**, commit 6f3d3e4, sha256 `78ca6b99…7313e095`. It answers prof-or's T2.5
  round-1 review (`docs/reviews/task-T2.5__prof-or__r1.md`) in `docs/review_responses/T2.5-round1.md`.
  Three rules change: the smallest case of non-perishables (P42, D-0114), shelf life within a
  perishable class (P37, D-0115) and the default lead times (P38, D-0116).
- T1.10 round 2: **version 1.2**, commit 2b2f130, sha256 `0481a004…e4f82168`. It answers prof-or's
  T1.10 round-1 review (`docs/reviews/task-T1.10__prof-or__r1.md`) in
  `docs/review_responses/T1.10-round1.md`. One definition changes, P22's (D-0121).
- T1.10 round 3: **version 1.3**, commit 7227984, sha256 `fec50299…f9a5eb1c`, which prof-or passed in
  round 3. It answers prof-or's T1.10 round-2 review (`docs/reviews/task-T1.10__prof-or__r2.md`) in
  `docs/review_responses/T1.10-round2.md`. P38's label becomes CITED, as T2.5 set it (D-0124,
  D-0127); section 4's wording is corrected.
- T1.10 follow-up: **version 1.3.1**, commit 87ba328, sha256 `74ce1aa6…bbcc7cc358`. It answers the
  minors of prof-or's round-3 pass in `docs/review_responses/T1.10-round3.md`. Section 0 says how a
  CITED value's kept range is labelled (D-0130).
- T2.2 spec round 1: **version 1.3.2**, commit 2936cd2, sha256 `99f5e3f3…dd31e3e1`. It settles the
  points where prof-or's T2.2 review (`docs/reviews/task-T2.2__prof-or__r1.md`) and the T2.3 build plan
  (`docs/plans/T2.3-storegym-plan.md`, D2 to D13) found this spec silent, in
  `docs/review_responses/T2.2-spec-round1.md`. Rules change or are added for: the arm view's reward,
  the observation's day of year, the privileged channels' contents, the inverse CDF, rounding to the
  cent, the price grid, the static check, the final observation and the event names (D-0134 to
  D-0139, D-0141 to D-0143). The changelog below lists every edit.
- Before G1 round 5: **version 1.3.3**, commit 69ec3d9, sha256 `fdbbaff1…77c6ec13`, the version G1
  round 5 reviewed. It defines the text wrapper's end-of-episode summary, which protocol 9.7's
  reflection call reads (D-0149). It also makes section 0 say that the parameter-file check, not the
  loader, checks a DATA row's registration (D-0145). The edits are listed in
  `docs/review_responses/G1-pre-r5-9.7.md` and in the changelog below.
- G1 round 5: **version 1.3.4**, commit c91e845 (unchanged at 9536045), sha256
  `e59efdb3…a586a59b`, the version G1 round 6 reviewed. It answers the spec items of the round-5
  reviews and test-engineer's T2.3 review in `docs/review_responses/G1-round5-protocol.md`. One rule
  is added: the dispersion floor and the zero-inflated map's guard (D-0157). L20 gains the other side
  of D-0116's argument and states that no world has books showing a lead time above 1 day (D-0153,
  D-0154). 14.3 states D-0103's `static_profit` rule. No M5 value was read for any of it (D-0151).
- G1 round 6: **version 1.3.5**, commit 7d5ac99 (unchanged to 2ba498c), sha256 `7293afbc…e8767a2a`,
  the version G1 rounds 7 to 10 reviewed. It answers the round-6 spec items in
  `docs/review_responses/G1-round6-protocol.md`. 5.1 says which dispersion each report uses (D-0163).
  L20 cites the structural held set (D-0159, superseding D-0152) and the capacity clip's bound. No
  rule of the simulator changes, and no M5 value was read (D-0151).
- G1 round 10: **version 1.3.6**, the version signed at G1. 14.2 says that the wrapper's set-down of an order
  above Q_max is not a clip, and that `price_clips` and `order_clips` are section 6's clips only
  (D-0178; prof-or's T2.3b r3 review, major 1). It is listed in
  `docs/review_responses/G1-round10-protocol.md`. No rule of the simulator changes, and no M5 value
  was read (D-0151).
- The first amendment (T1.11): **version 1.4.0**. Capacity and the opening position are
  at most Q_max cases (D-0361); 14.2 takes the reply rules that `text.py` held; 14.5 and 14.6 give `sft-small` a training
  slot (D-0357); section 17 gains L27 and L28; L20 and 5.2 follow the protocol. No M5 value was read
  (D-0151). The edits are in `docs/review_responses/T1.11-amendment-1-draft.md`.
- The second amendment (T2.4b): **version 1.5.0**. It settles the points that section 5
  left open and that writing T2.4's fitting code showed (D-0301, D-0302, D-0304): how the demand model
  is fitted, what the draws and the price bounds read, the run-up to events, the rule for shelf-life
  classes and the world key. No M5 sales or price value was read for it (D-0151). The edits are in
  `docs/review_responses/T2.4b-amendment-draft.md`.
- Version 1.5.0 also holds one point of T3.7c's text (D-0306): 5.2's threshold names the two classes
  that it reads. It was written before any SKU had a source. The edit is in
  `docs/review_responses/T3.7b-amendment-draft.md`.
- Version 1.5.0 also holds T2.6d's text (D-0305, D-0308, D-0309): what this document left open about
  the worlds, what planning their generator showed, and what the red team's first attack found. That is
  the world ID, the secret part of the world key, the numbers that a draw takes, S8's worlds, the check
  before the seal, when the worlds are written again, made-up worlds, a ceiling for the dispersion, the
  refusal of a book cost above list, and where `static_profit` is written. No M5 sales or price value
  was read for it (D-0151). The edits are in `docs/review_responses/T2.6c-amendment-draft.md`.
- The third amendment (T2.9b; D-0309, D-0367): **version 1.6.0**. In every scored
  episode the arm plays in a process of its own (14.5, 16), and sections 7, 11 and 17 say what the
  end of an episode leaves open. Section 5.3 says where the standard error of an elasticity is
  probably too small, and 5.2 has a fourth fixed sentence for it. No rule of the simulator changes.
  No M5 sales or price value was read for it (D-0151). The edits are in
  `docs/review_responses/T2.9b-amendment-draft.md`.
- The fourth amendment (T2.9b; D-0376): **version 1.7.0**. The arm's process gets one
  thread for its numerical libraries (14.5), and L25 says which way too small a standard error
  leans. No rule of the simulator changes. No M5 sales or price value was read for it (D-0151). The
  edits are in `docs/review_responses/T2.9b-supplement.md`.
- The fifth amendment (T2.9c; D-0465, D-0479, D-0492): **version 1.8.0**, this version. The
  end-of-episode summary gives its five counts as bands and no longer as numbers, so that none of them
  tells how long the episode was (14.2). Where most elasticities are assumed, the paper says why, which
  way that leans and how the counts depend on the suspect days (5.2, 17). For this 5.2's second
  sentence, fixed before the sales were read, is replaced. All these words were written after T2.4's
  first fit had given the counts (D-0469), and before any arm had a score. No rule of the simulator
  changes. No M5 sales or price value was read for either (D-0151). The edits are in
  `docs/review_responses/T2.9c-supplement.md`, items U15 and U22.

**Status: frozen at G1, with five amendments.** Version 1.3.6 was frozen with the protocol version
at the commit Hari signed at G1 (D-0094; protocol section 2).

- **What freezes when (D-0036).** G1 freezes the structure, the order of events, the observation,
  the actions, the costs, and each parameter's label, source and range. G2 freezes the parameter
  values, in a registered parameter file produced by T2.4 and T2.5.
- **After G2** the simulator is frozen. A change needs a decision, a board review and a rerun of
  every official result.

**Who owns what (D-0043).** This document owns how the simulator works: the order of events, the
state, the observation's contents, action validity and clipping, costs and accounting. The protocol
owns the experiment: arms, shift families and their levels, splits, seeds, metrics and analysis. Where
one needs the other, it cites the section and does not restate its values.

This is a specification, not code. Nothing here has been run. Every number in it is one of:

- a field name in a data set;
- a design value;
- an assumption with a stated range;
- arithmetic on those assumptions, labelled as such.

None is a result.

**Decisions behind this spec:**

| Decision | Subject |
|---|---|
| D-0046 | Accounting, terminal value, the bounds' information; supersedes D-0031 |
| D-0032 | Book and true values; shift visibility |
| D-0033 | No cash floor; adopted by protocol D-0059 (which superseded D-0038) |
| D-0034 | Fallback for invalid language-model actions; adopted by protocol section 9.4 |
| D-0035 | Independent SKUs |
| D-0036 | Labels fixed at G1, values at G2 |
| D-0045, D-0052, D-0065, D-0069, D-0070, D-0083 | Earlier versions of the Lerner rule. All superseded by D-0093 |
| D-0093 | The Lerner rule in full, and the calibration rules (section 5.3); the band fixed before T2.4 reads any M5 sales: suspect stockout runs, the holdout, the candidate specifications (36, now 24 by D-0099) and the selection criterion, all fixed before any data; the band fixed before any elasticity estimate; sources including `weak`; one truncation per SKU through a shared department score whose loading is the fitted item-department correlation; book prices and costs to the cent |
| D-0099 | The calibration candidates without the hurdle form: 24 specifications (sections 5.1, 5.3). Supersedes D-0093 in that part only |
| D-0100 | The episode record's static profit by grid index, for protocol S13 (section 14.3); the sold-out flag is 1 on a day that opens with no sellable stock (section 10) |
| D-0047 | Stable SKU identity |
| D-0048 | Smallest perishable case |
| D-0049 | Robustness mechanics: picking share and pricing regime |
| D-0050 | Shapes, small configurations, the arm view |
| D-0051 | Seasonality |
| D-0053 | The calendar date is observable; date-keyed behaviour is audited |
| D-0061 | Variant worlds (book and true moved together, for protocol S9); disposal rate observed |
| D-0078 | `oracle-list` is the third caller of the privileged channel (the lead's decision; section 14.4) |
| D-0082 | The world loader: a world loads only for a run whose declared family matches; shifted train and dev worlds keep their base family; the declared family is recorded (section 14.7) |
| D-0113 | A range bounds what a sensitivity may vary; which ranges a registered run varies is protocol 13.1's table (sections 0, 15.2) |
| D-0114 | Smallest case by class: non-perishables 12 units; the pack rule's velocity term is 1 when no grid value fits (P34, P42) |
| D-0115 | Shelf life within a perishable class falls with the item's chain-wide sales rate (P37, L19) |
| D-0116 | Every default lead time is 1 day; the non-perishable range is 1 to 7 (P38, L20) |
| D-0118 | FIFO's direction of bias for H* (L7) |
| D-0121 | P22 is a mean per store over listed item-store-days, not a chain total |
| D-0124, D-0127 | P38 is CITED (T2.5's relabel, carried into this spec); its range is kept |
| D-0130 | A CITED value's kept range is an assumption, and every generated table prints it as assumed (section 0) |
| D-0134 | The arm view returns the reward only when built with `train=True`, and only on a train or small world; otherwise `None` (section 14.5) |
| D-0135 | The observation field `day_of_year`: the date is observable whatever K_s is (sections 10, 11, 14.2) |
| D-0136 | The keys of `privileged("model")`: true values in resolved form, none that depends on the seed (section 14.4) |
| D-0137 | The inverse CDF is the generalised one; the shocks' rows; demand at the applied price; how `hindsight` gets the demand path (sections 5.1, 14.4) |
| D-0138 | Rounding to the cent: a half cent rounds up, in integer cents; the revenue ceiling uses the rounded price (sections 5.2, 6, 7, 16) |
| D-0139 | The price grid is P06's default in every world; the loader refuses any other (sections 6, 15.2) |
| D-0141 | The static check's list of the simulator's internals (section 14.5) |
| D-0142 | The final observation is the morning of day T (section 9) |
| D-0143 | Event columns have fixed names in a fixed order; the text prints the names (sections 10, 14.2) |
| D-0145 | The parameter-file check, `scripts/check_param_file.py`, checks that a DATA row's file is registered and unchanged; the loader checks format only (section 0) |
| D-0149 | The end-of-episode summary: book-value accounting of the arm's own observations, as means per day, with no day count (section 14.2; protocol 9.7) |
| D-0103 | `static_profit` leaves the record only in naive's official episodes; the runners write null elsewhere, a test checks it, and the auditor scans for it (section 14.3) |
| D-0159 | The trained policies hold the inputs this spec's rules fix in every unshifted, unvaried world at their fixed values (protocol 4.3); it supersedes D-0152 and is cited in L20 |
| D-0163 | Which dispersion each report uses: the fitted k_hat for selection and holdout scoring, the floored k for every report of the simulator's demand (section 5.1) |
| D-0178 | `price_clips` and `order_clips` are section 6's clips only; the wrapper's set-down to Q_max is counted as protocol 5.1's `order_qmax_setdowns` (section 14.2) |
| D-0153, D-0154 | Both sides of the 1-day default's effect, and no world with books that show a lead time above 1 day (L20) |
| D-0157 | The dispersion floor k_min = 0.01; the zero-inflated map's conditional shock is held below 1 (sections 0, 5.1, 16) |
| D-0361 | Capacity and the opening position are at most Q_max cases (sections 6, 8) |
| D-0179, D-0180, D-0184, D-0185, D-0190, D-0244 | The reply's form, and the token count (section 14.2) |
| D-0357, D-0241 | `sft-small`'s training view and instances (sections 14.5, 14.6) |
| D-0304 | The points that section 5 left open, settled before any M5 sales or price value was read: the reference price, how a fit is made, levels, which days and prices enter, the price bounds, the run-up to events, the shelf-life classes, the check before G2 and the world key (sections 5, 6, 10 and 13 to 17) |
| D-0306 | The two classes that the threshold of section 5.2 reads |
| D-0308 | The points that sections 5, 10 and 12 to 17 left open about the worlds, settled before any M5 sales or price value was read: the world ID, the numbers of a draw, S8's worlds, the check before the seal, when the worlds are written again, the event columns, made-up worlds, and where `static_profit` is written |
| D-0309 | The secret part of the world key, in place of D-0304's rule for the key; the dispersion ceiling k_max = 1,000,000; a book cost above the list price is refused (sections 0, 5.1, 13 and 16); the arm's own process in every scored episode, and what the end of an episode leaves open (sections 7, 11, 14.5, 16 and 17) |
| D-0318 | How the words on the arm's own process are read where they left two readings (sections 14.5 and 16) |
| D-0328 | The static check also refuses the modules and names through which an arm could start or read another process (section 14.5) |
| D-0367 | What the paper says of elasticities that rest on their department, and what it leaves out under D-0329 (sections 5.2 and 5.3) |
| D-0376 | One thread for the numerical libraries of the arm's process (section 14.5), and which way too small a standard error leans (L25) |
| D-0465 | The five counts of the end-of-episode summary as bands (section 14.2; protocol 9.8) |
| D-0479 | What the paper says when most elasticities are assumed (sections 5.2 and 17; protocol 13.5 and 8.6) |
| D-0492, D-0510 | The second of the paper's fixed sentences on elasticities is replaced after the read, because its reason did not hold for all SKUs that are not `data` (sections 5.2 and 17; protocol 13.1 and 13.5) |

**Changelog.** Version 1.0 is the G1 round-4 text (commit 4ffc462). Versions 1.1 to 1.8.0 change
these sections and nothing else:

| Version | Section | Change | Finding (prof-or T2.5 r1) | Decision |
|---|---|---|---|---|
| 1.1 | header, decision table, this changelog | version lines; five decision rows; this table | | |
| 1.1 | 0, ASSUMPTION row | a range bounds what a sensitivity may vary; whether a run varies it is protocol 13.1's table | B1 | D-0113 |
| 1.1 | 7.1, case packs | the share check is T2.5a's, split as protocol 10.10 says | M2, question 6 | D-0115 |
| 1.1 | 12.1 | S9's P42 variant sets the perishable value | M1 | D-0114 |
| 1.1 | 15.2, preamble | no registered run varies the design values | B1 | D-0113 |
| 1.1 | 15.3, P34 | pack_min by class; the velocity term is 1 when no grid value fits; arithmetic at the sources' medians | M1, m3 | D-0114 |
| 1.1 | 15.3, P37 | shelf life within a perishable class by rank of mu_bar | M2 | D-0115 |
| 1.1 | 15.3, P38 | defaults 1, 1, 1 days; non-perishable range 1 to 7 | M3 | D-0116 |
| 1.1 | 15.3, P42 | by class: perishables 4 (1 to 12), non-perishables 12 (1 to 24) | M1 | D-0114 |
| 1.1 | 16, new item 23 | what T2.2 pins down for the pack rule, the shelf-life rule and the lead-time defaults | M1 to M3 | D-0114 to D-0116 |
| 1.1 | 17, L7, L19, L20 | FIFO's direction for H*; the rank rule and its remaining bias; the 1-day lead time and the protection interval | M5, M2, M3 | D-0118, D-0115, D-0116 |
| 1.1 | 18, both tables | protocol 13.1 names every range run or not run; T2.5a owns the share check | B1, M2 | D-0113, D-0115 |
| 1.2 | header, decision table, this changelog | version line; one decision row; rows below | | |
| 1.2 | 4, pipeline bins | the derivation of P = 12 restated: worlds use P38's defaults, so the longest true lead time is 7 days; 12 stays as the design bound of 11 days plus 1 | T1.10 r1 m-a | |
| 1.2 | 12, d_L row | "at most 11 days" becomes 7 in any world built, within the design bound | T1.10 r1 m-a | |
| 1.2 | 15.1, P22 | mean daily sales per store over listed item-store-days, not a chain total | T1.10 r1 m-c | D-0121 |
| 1.2 | 15.2, P03 and P05 notes | "the longest true lead time (11)" becomes the shape's design bound | T1.10 r1 m-a | |
| 1.2 | 15.3, P34 | its unit is days of mean item-store sales | T1.10 r1 m-c | D-0121 |
| 1.2 | 17, L20 and L23 | which arms the 1-day lead times probably favour | T1.10 r1 MB | |
| 1.3 | header, decision table, this changelog | version line; one decision row; rows below | | |
| 1.3 | 0, today's count | 14 DATA, 1 CITED, 33 ASSUMPTION; P38 is cited | T1.10 r2 m-g | D-0127 |
| 1.3 | 4, pipeline bins | P = 12 is kept from version 1.0 as a design bound, not derived from the grid | T1.10 r2 m-f | |
| 1.3 | 15.3, heading, preamble and P38 | P38 is CITED, with its sources and their limits; its range is kept | T1.10 r2 m-g | D-0124, D-0127 |
| 1.3 | 15.4, count | CITED 1: P38; ASSUMPTION 33 | T1.10 r2 m-g | D-0127 |
| 1.3 | 17, L16 | lead times are cited from European sources, not assumed | T1.10 r2 m-g | D-0127 |
| 1.3.1 | header, decision table, this changelog | version line; one decision row; rows below | | |
| 1.3.1 | 0, CITED row and rules | a CITED parameter may keep a range we chose; the label is the value's; the range is an assumption, printed as assumed in every generated table | T1.10 r3 m-i | D-0130 |
| 1.3.2 | header, decision table, this changelog | version lines; nine decision rows; rows below | | |
| 1.3.2 | 3, step 5 | demand is drawn at the applied price, after clipping | T2.2 r1 major 1 | D-0137 |
| 1.3.2 | 5.1, inverse-CDF coupling | the generalised inverse CDF, zero inflation included; p is the applied price | T2.2 r1 major 1, question 1 | D-0137 |
| 1.3.2 | 5.2, step 3 | the book cost rounds a half cent up, in exact decimal arithmetic | plan D3 | D-0138 |
| 1.3.2 | 6, price row and two new paragraphs | rounding to the cent in integer cents, a half cent up; the grid is P06's in every world, refused otherwise, and not an observation field | plan D3, D4 | D-0138, D-0139 |
| 1.3.2 | 7, revenue ceiling | uses the rounded top grid price | plan D12 | D-0138 |
| 1.3.2 | 9, final observation | o_T is the morning of day T; day T's arrivals are neither paid nor recorded | plan D7 | D-0142 |
| 1.3.2 | 10, `day_of_year`, `season`, `cal_events` | new field `day_of_year`; `season` computed from it; event columns have fixed names in a fixed order | plan D2, D13 | D-0135, D-0143 |
| 1.3.2 | 11, item 5 | the day of year comes from `day_of_year` | plan D2 | D-0135 |
| 1.3.2 | 14.2, field mapping | the date line maps `day_of_year`; events printed by name from the fixed list, E1 to E_cat without one; allowed prices from P06's grid | plan D2, D4, D13 | D-0135, D-0139, D-0143 |
| 1.3.2 | 14.4, after the kinds | the exact keys of each kind; no key depends on the seed; copies; the shocks' rows; how `hindsight` gets the demand path | T2.2 r1 majors 1, 2, questions 1, 5 | D-0136, D-0137 |
| 1.3.2 | 14.5, arm view and static check | `ArmView(env, *, train=False)`; the reward only with `train=True` on train or small worlds, `None` otherwise; the list of internals and how a name is matched | T2.2 r1 major 3, question 2; plan D6 | D-0134, D-0141 |
| 1.3.2 | 15.2, P06 | the loader refuses any other grid | plan D4 | D-0139 |
| 1.3.2 | 16, item 6 and new item 24 | the ceiling with the rounded price; what T2.2 pins for 1.3.2 | T2.2 r1; plan D2 to D13 | D-0134 to D-0139, D-0141 to D-0143 |
| 1.3.3 | header, decision table, this changelog | version lines; two decision rows; rows below | | |
| 1.3.3 | 0, the loader's refusals | the loader checks only that a DATA parameter names a data file and field; the parameter-file check checks that the file is registered and unchanged | lead, pre-G1 r5 item 2 | D-0145 |
| 1.3.3 | 14.2, new bullet | the end-of-episode summary: its source, its fields, its relation to the reward, and what T2.7's tests check | lead note seq 675; T2.2 spec r1 doubts | D-0149 |
| 1.3.4 | header, decision table, this changelog | version lines; four decision rows; rows below | | |
| 1.3.4 | 0, the loader's refusals | a SKU's k_i below k_min | test-engineer T2.3 r1 major 2 | D-0157 |
| 1.3.4 | 5.1, count family | the dispersion floor k_min = 0.01: the file carries max(k_hat, k_min), T2.4 counts it, Hari above 5%, a deviation after T2.4's first M5 read | test-engineer T2.3 r1 major 2 | D-0157 |
| 1.3.4 | 5.1, inverse-CDF coupling | the zero-inflated map's conditional shock held at or below 1 - 2^-53 | test-engineer T2.3 r1 minor | D-0157 |
| 1.3.4 | 14.3, `static_profit` | it leaves the record only in naive's official episodes, null elsewhere, tested and scanned | integrity-auditor G1 r4 M4, r5 | D-0103 |
| 1.3.4 | 16, item 15 and new item 25 | the floor's refusal and acceptance; the draw at k_min; the zero-inflated top cell | test-engineer T2.3 r1 major 2, minor | D-0157 |
| 1.3.4 | 17, L20 | the other side of the 1-day default (H* counts stock on order, the trained policy never saw any); no world has books that show a lead time above 1 day | prof-rl G1 r5 major; prof-advisor G1 r5 M1 | D-0152, D-0153, D-0154 |
| 1.3.5 | header, decision table, this changelog | version lines; the D-0152 row replaced by D-0159; one row for D-0163; rows below | | |
| 1.3.5 | 5.1, the dispersion floor | which k selection, holdout scoring and every report of the simulator use; the floored item-stores' holdout score; the 5% count under the selected specification | prof-stats G1 r6 m2 | D-0163 |
| 1.3.5 | 17, L20 | the held set is structural (D-0159); an inventory-position feature would let a policy read stock on order; the capacity clip bounds the repeat orders, by class; oscillation | prof-rl, prof-stats, prof-or G1 r6 blocking; prof-or G1 r6 m14 | D-0159 |
| 1.3.6 | header, decision table, this changelog | version lines; one decision row; rows below | | |
| 1.3.6 | 14.2, reply to action | the set-down of an order above Q_max is not a clip and is counted as `order_qmax_setdowns`; the two clip counts are section 6's, the same for every arm | prof-or T2.3b r3 major 1 | D-0178 |
| 1.4.0 | 6, 8 (steps 5 and 6), 15.2 (P07), 16 item 5, 17 (L11) | capacity and the opening position are at most Q_max cases | prof-or T2.3a, T1.11 r1 (events 1072, 2442) | D-0361 |
| 1.4.0 | 14.2 | the reply's form, tied prices, the set-down count, the token count | T2.7 | D-0179, D-0180, D-0184, D-0185, D-0190, D-0244 |
| 1.4.0 | 14.5, 14.6 | `sft-small`'s training view, instances and tail | T5.1 | D-0357 |
| 1.4.0 | 5.2 (Parity), 17 (L20, L27, L28) | H*'s base index; the decoder; the dispersion floor | T3.1, T3.4, T2.3 | D-0268, D-0258, D-0157 |
| 1.4.0 | 5.2 (Parity) | D-0096 is cited as carried by D-0102 | integrity-auditor G1 r4 to r11 | D-0363 |
| 1.5.0 | header, decision table, this changelog | version lines; one decision row; rows below. "Gap" is a point of T2.4a's list (`docs/review_responses/T2.4a-gaps.md`) | | |
| 1.5.0 | 5.1, 5.3 (item 4), 15.1 (P12) | the reference price on any day; in the fit the level follows it, by the term rho_g | gap 1; events 2813, 2817, 2820 | D-0304 |
| 1.5.0 | 5.3 (its first lines, item 5 and a new item 7) | how a fit is made: shrinkage, the weak prior, the covariance, convergence; the score is taken at the estimated parameters | gaps 2, 12, 15, 17; events 2813, 2818, 2826, 2833, 2848, 2877; stats T2.4b r1 | D-0304 |
| 1.5.0 | 5.1, 5.2 (step 5 and the reports), 15.1 (P28), 16 (item 20), 17 (L25) | which parameters are the item-store's; the level is measured at the middle of a world's window; levels are drawn independently; under the zero-inflated form a level's uncertainty is that of expected demand | gaps 4, 5, 9; events 2813, 2817, 2848, 2877; stats T2.4b r1 | D-0304 |
| 1.5.0 | 5.1, 5.3 (items 1 and 3), 15.1, 17 (L22) | no lift cap in the fit, and what that can cost; days priced outside 0.50 to 1.20 of the reference price enter no fit; which stores and days P19, P20 and P22 read | gaps 7, 20; events 2815, 2817, 2820, 2848; stats T2.4b r1 | D-0304 |
| 1.5.0 | 5.3 (item 2) | which days the second fit and the unpooled fit use | gap 6; event 2877; stats T2.4b r1 | D-0304 |
| 1.5.0 | 6, 15.1 (P19, P20) | the price bounds are ratios that were charged, compared in hundredths; the range is never widened, and when Hari is asked; how much of an allowed level rests on lasting price changes is reported | gap 19; events 2812, 2817, 2826; or T2.4b r1 | D-0304 |
| 1.5.0 | 5.1, 5.3 (item 1), 17 (L27) | elasticity in the test stores' fit is held at beta_tilde_i; the 5% question on the dispersion floor reads the train-and-dev stores only | gaps 8, 14; events 2809, 2813, 2815 | D-0304 |
| 1.5.0 | 5.1, 5.3 (item 5), 10, 14.2, 17 (L3) | the days before an event get a column and an effect of their own; how far the calendar has to reach; ties in the parameter count | gap 10; events 2813, 2817, 2820, 2846, 2885, 2886; or, stats T2.4b r1 | D-0304 |
| 1.5.0 | 15.3 (P37) | from an item's hash to its shelf-life class | gap 3; event 2812 | D-0304 |
| 1.5.0 | 5.2 (the check before G2), 13 | the check runs after T2.6; a new draw limit needs Hari's approval, and every world is then written again and every run that read the old ones made again; the world key and how a stream's name enters the seed | gap 18; events 2812, 2846, 2881; or T2.4b r1; aud T2.4b r2 | D-0304 |
| 1.5.0 | 5.3 (items 2 and 6) | the edges of suspect runs; which fit each source count comes from; the lift at deep discounts, in two ranges | gaps 11, 13, 16; events 2813, 2817, 2826 | D-0304 |
| 1.5.0 | header, 5.2 (the threshold) | "either class" means perishable and non-perishable; the counts for short and medium shelf life are printed beside it | point 17 of `docs/review_responses/T3.7b-gaps.md`; event 2842 | D-0306 |
| 1.5.0 | header, decision table, this changelog | T2.6d's lines and rows. "T2.6c gap" is a point of T2.6c's list (`docs/review_responses/T2.6c-gaps.md`), "T2.6c V" one that the rulings on that list added (`T2.6c-words.md` there), and "T2.9a V" one that the red team's first attack led to (`T2.9a-words.md` there) | | |
| 1.5.0 | 13 | the world ID | T2.6c gap 1; events 2875, 2878 | D-0308 |
| 1.5.0 | 5.2 (step 5), 13, 16 (item 20) | which numbers a draw takes, and from which generator | T2.6c gap 3; event 2875 | D-0308 |
| 1.5.0 | 12.1, 13, 14.7, 15, 16 (item 20) | S8's constrained-regime worlds: their key and family | T2.6c gap 4; events 2875, 2888 | D-0308 |
| 1.5.0 | 14.7, 16 (items 13 and 16) | `check_world`, who runs it, and what its errors may say | T2.6c gap 5; events 2875, 2878, 2888; or T2.6d r1 | D-0308 |
| 1.5.0 | 5.1, 5.3 | what T2.4 reports of the test stores stays closed until protocol 3.5 opens it | T2.6c gap 6; events 2873, 2875, 2888 | D-0308 |
| 1.5.0 | 10 | the order and the names of the event columns | T2.6c gap 8; event 2875; or T2.6d r1 | D-0308 |
| 1.5.0 | 5.2 | how the truncated masses are printed, with a sentence for the demand levels | T2.6c gap 9; events 2873, 2875; stats T2.6d r1 | D-0308 |
| 1.5.0 | 15, 17 (L25) | what a draw covers, and what that costs | T2.6c gap 10; events 2875, 2879, 2883 | D-0308 |
| 1.5.0 | 13 | every world is written again if a value in the world files changes | T2.6c V11; events 2873, 2881, 2897 | D-0308 |
| 1.5.0 | 12.1 | variant worlds are sealed before G2 | T2.6c V12; event 2888 | D-0308 |
| 1.5.0 | 17 (L10) | the store never closes | T2.6c V13; event 2873 | D-0308 |
| 1.5.0 | 14.7, 16 (item 16) | made-up worlds are refused in registered runs | T2.6c V16; event 2878; aud T2.6d r1 | D-0308 |
| 1.5.0 | 14.3 | `static_profit` is written to `by_sku.jsonl` | T2.6c V17; events 2886, 2888 | D-0308 |
| 1.5.0 | 13 | the world key takes a secret part: how it is drawn, who reads it, and what follows if it is lost or seen; which keys have to differ | T2.9a V18; events 2926, 2929, 2937, 2939 | D-0309 |
| 1.5.0 | 0, 5.1, 16 (item 15) | the dispersion ceiling k_max = 1,000,000 | T2.9a V19; events 2928, 2929 | D-0309 |
| 1.5.0 | 0, 16 (item 15) | a book cost above the list price is refused | T2.9a V20; events 2928, 2935 | D-0309 |
| 1.6.0 | header, decision table, this changelog | T2.9b's lines and rows. "T2.9a X" is a later point of `T2.9a-words.md` | | |
| 1.6.0 | 14.5, 16 (item 14) | in every scored episode the arm plays in a process of its own: what it is given and what not, its files, its seed, the fixed list of its arguments and variables, the record of it, who is exempt, its limit, and the tests; the static check refuses the modules and names that can start or read another process | T2.9a X1; events 2926, 2930, 2937, 2938, 2941, 3052, 3086, 3087, 3129, 3140, 3142 | D-0309, D-0318, D-0328 |
| 1.6.0 | 7, 11 (item 5), 16 (item 21), 17 (L12, L24) | an order that arrives after the last day pays its fee and brings nothing; the end value also credits an arm that overstocks; L12 is no upper limit for an end-game; the audits read protocol 4.7's tail and no longer the last 14 days | T2.9a X3; events 2928, 2930, 2935, 3052 | D-0309 |
| 1.6.0 | 5.2, 5.3 (item 7) | where an estimate rests on its department, its standard error is probably too small; a fourth fixed sentence for the paper says so, without its number if there are one to four `data` SKUs (D-0329) | T2.4a r1 stats major 1; events 3184, 3188 | D-0367 |
| 1.7.0 | header, decision table, this changelog | the lines and rows of T2.9b's supplement | | |
| 1.7.0 | 14.5 | one thread for the numerical libraries of the arm's process | event 3570 | D-0376 |
| 1.7.0 | 17 (L25) | which way too small a standard error leans, for each arm and for the shift levels, reasoned and not measured | or (event 3675), after events 3349 and 3361 | D-0376 |
| 1.8.0 | header, decision table, this changelog | the lines and rows of T2.9c's page | | |
| 1.8.0 | 14.2 | the five counts of the end-of-episode summary are given as bands and no longer as numbers | rl (events 4232, 4280) | D-0465 |
| 1.8.0 | 5.2, 17 (L4, L26) | **the second fixed sentence, fixed before the sales were read, is replaced after it:** it blamed the precision of the data for all SKUs that are not `data`, and most of them have a precise estimate that our band overrides. It now gives both reasons with their numbers, what the precision goes by and what it does not show. The same reason is corrected in the paragraph on r = 1, L4 and L26. Written after the count of precise estimates and before any arm had a score | stats, lead (events 4433, 4488, 4494; T2.9c r1) | D-0492, D-0510 |
| 1.8.0 | 5.2, 17 (L4 and the phrase on the data) | under that sentence: which way the assumption leans, and the counts under both treatments of suspect days. Written after the first fit's counts were known (D-0469) and before any arm had a score | advisor, stats (events 4334, 4335, 4339) | D-0479 |

## 0. How to read the labels

Every parameter in section 15 carries exactly one label.

| Label | Means | What must accompany it |
|---|---|---|
| **DATA** | Calibrated from a public data set by T2.4 | The data set, file and field it comes from, and the registered data file it was fitted on. Also whether FreshRetailNet-50K, the CC BY 4.0 fallback (`docs/data_licence_memo.md` F1), has an equivalent field |
| **CITED** | Taken from a source | A `./h ref add` key, verified on the day it was read. If it keeps a range we chose, that range is marked as assumed (rules below) |
| **ASSUMPTION** | Chosen by us, not measured | A default and a range. The range bounds what a sensitivity may vary. Whether any registered run varies it is protocol 13.1's table, and a range that no run varies is reported as not run (D-0113). For the shift factors the range is the protocol's grid (section 8.1) |

Rules (D-0036):

- An ASSUMPTION becomes CITED only in T2.5, with a decision record and a verified ref.
- **A CITED parameter may keep a range we chose** (today only P38; D-0116, D-0124, D-0130). Its label
  describes the value only. The range stays an assumption. The parameter file records it with the
  decision that set it, and every table generated from that file, the paper's included, prints it as
  "assumed", so a sourced value never makes its range look sourced.
- A DATA parameter that cannot be calibrated, for example if Q-020 rules M5 out, does not quietly
  become an ASSUMPTION. That is a superseding decision for Hari.
- The simulator refuses to load a parameter file in which:
  - a parameter has no label;
  - a DATA parameter names no data file and field. The loader checks only that both are given.
    Whether the file is registered in the ledger and unchanged is checked by the registered
    parameter-file check, `scripts/check_param_file.py`, run under `./h run exec`, not by the loader
    (D-0145);
  - an ASSUMPTION has no range;
  - a SKU's negative-binomial size k_i is below k_min = 0.01 or above k_max = 1,000,000
    (section 5.1, D-0157, D-0309);
  - a SKU's book unit cost is above its list price. Section 5.2 never gives one. The check reads the
    book cost only: in a cost-shift world the true cost may lie above list (protocol 8.1);
  - a SKU has no elasticity source (section 5.2);
  - the margin band differs from the one fixed before T2.4 read any M5 sales, without a deviation
    decision (section 5.2, step 0).
- The paper's parameter table is generated from that file, label column included.
- One quantity, each SKU's elasticity, takes its label per SKU. It is DATA (P11) where the estimate
  lies inside the band and is precise enough. It is ASSUMPTION (P27) where the band edge sets it, or
  where the estimate is too imprecise (section 5.2). Every SKU carries exactly one of the two.

**Today's count: 14 DATA, 1 CITED, 33 ASSUMPTION, 48 in all** (section 15). One operating
parameter is cited: P38, the lead time (D-0124, D-0127). T2.5 found sources for margins, holding cost,
order cost, case packs, shelf lives and lead times; only the lead time's sources give its value.

Whether M5 may be used is open (Q-020, D-0026). This spec does not assume the answer. Each DATA
parameter names its M5 field and says whether FreshRetailNet-50K has an equivalent. No data were
downloaded for this spec.

Sources read on 2026-12-22 for field names:

- the M5 Competitors' Guide (`m5guide2020`), section "The dataset". The PDF is the organisers' copy;
  its SHA-256 matches the licence memo's (`f2650a2d…bf17109`).
- the FreshRetailNet-50K dataset card (`dingdong2025freshretailnet`), its data-field table.

## 1. Scope

One grocery store, N SKUs, one day per step, T days per episode.

- **Decisions.** Each morning the agent sets a price and places an order for every SKU.
- **Supply.** Orders arrive after a lead time, in whole case packs.
- **Spoilage.** Stock spoils at the end of its shelf life, oldest first.
- **Lost sales.** Demand that finds no stock is lost. The agent sees sales, never demand.
- **Costs.** The cost of goods sold, the cost of spoiled stock, holding cost and an order fee per
  order line. Three further cost terms default to zero or neutral (section 7).
- **Independence.** SKUs are independent of each other (D-0035).

One environment serves every arm. Reinforcement learners use the Gymnasium interface. Language models
use the text wrapper (section 14.2), which carries the same information.

## 2. Indices and words

- **Indices.** i = 1..N: SKUs. t = 0..T-1: days of the episode. d = -W..-1: days of the
  prehistory.
- **World**: (store, window of dates, parameter draw). Built by the world generator (T2.6) under
  protocol section 3.5.
- **Seed**: selects the demand shocks of one episode in a world. The same world and seed give the
  same shocks to every arm (section 13).
- **Book value**: what the store's records say, and what every arm observes. **True value**: what
  drives the dynamics. They are equal except in shift worlds, where one family's true values move
  (D-0032, section 12).
- **Cohort**: units of one SKU received on the same day. **Age**: days since receipt; 0 on the day
  of arrival.
- **Inventory position (IP)**: on-hand units plus units ordered and not yet arrived.
- **Case pack** `pack_i`: the order unit. Orders are whole cases.
- **Shelf-life class**: short, medium or non-perishable (P35 to P37).

## 3. Order of events in a day

For day t, in this order, for every SKU at once:

1. **Arrivals.** The order placed on day t - L_i (true lead time) arrives. It becomes a cohort of age
   0 with the full true shelf life S_i. Its purchase cost, `c_i x units`, is paid now (cash).
2. **Observation.** The environment emits o_t (section 10): the store as it stands this morning,
   after arrivals, before opening.
3. **Action.** The agent returns a price index and an order in cases for every SKU (section 6).
4. **Clipping and ordering.**
   - The price index is clipped to the SKU's allowed range, and under the constrained regime to the
     regime's rule (P47).
   - The order is clipped so that inventory position after the order does not exceed the capacity
     `cap_i`.
   - If the order is still positive, the order fee K is charged and the order enters the pipeline,
     due on day t + L_i.
5. **Demand.** Demand D_{i,t} is drawn at today's applied price, after step 4's clipping, from the
   pre-drawn shock U_{i,t} (section 5.1). It depends on nothing else the agent did.
6. **Sales.** Sales s_{i,t} = min(D_{i,t}, sellable on-hand).
   - floor(phi x s + 0.5) of the day's sales are taken newest cohort first and the rest oldest
     first, with phi = 0 (pure FIFO) by default (P43).
   - The rest of the demand, D - s, is lost and never shown to the agent.
7. **Revenue.** p_{i,t} x s_{i,t}.
8. **Spoilage.** After sales, every unit of age S_i - 1 still on hand is written off.
   - A unit is therefore sellable on S_i days, counting its arrival day. A shelf life of 3 means days
     t, t+1 and t+2.
   - Non-perishable SKUs never spoil.
9. **Holding cost.** h_i x on-hand units at the end of the day, after write-offs.
10. **Reward.** r_t (section 7) is computed. Overnight every cohort ages by one day.
11. **Time.** t becomes t+1. After day T-1 the episode is truncated (section 9).

Days -W..-1 (the prehistory) are generated before day 0 by section 8, not by this loop.

## 4. State

Everything the environment holds. The observation (section 10) is a strict subset.

Shapes are fixed for every world, from the maxima of the parameter ranges and of the protocol's shift
grid (D-0050):

- **Age bins A = 61.** The longest book shelf life in P36's range is 30 days. The protocol's
  longest-life factor is f_S = 1/2 (protocol 8.1). So the longest true shelf life is 60 days, and a
  perishable unit can reach age 59. Bins 0..59 hold one age each; bin 60 holds "60 or older", which
  only non-perishables reach.
- **Pipeline bins P = 12.** Every world's book lead time is its class default in P38, since no world
  varies P38 (protocol 13.1) and no S9 variant touches it. At the 1-day defaults and the lead-time
  levels up to +6 that protocol 8.2's extension rule gives at the G1 values, the longest true lead
  time is 7 days, so at observation an outstanding order is at most 6 days old and bins 7 to 12 stay
  empty. P = 12 is kept from version 1.0 as the **design bound**, a true lead time of up to 11 days.
  It is not derived from the current grid.
- **If the grid is extended.** If the extension rule (protocol 8.2) or T2.5 produces a world that
  needs more, the shapes are recomputed by decision before G2, before any arm is trained. The loader
  refuses a world that exceeds them.

| Component | Shape | Notes |
|---|---|---|
| On-hand by age | N x A | As above |
| Pipeline by order age | N x P | Units ordered k = 1..P days ago, not yet arrived |
| Day index t, horizon T | scalars | Not observed (D-0046). Given to the three reference arms only (section 14.4) |
| Cash | scalar | Starts at 0. Tracked for the cash identity; not observed (D-0033) |
| Histories of sales, prices, sold-out flags, write-offs | N x H each | Filled from the prehistory at day 0 |
| Demand shocks U | (W+T) x N | Pre-drawn at reset (section 13). Private |
| Book and true values of every parameter | per SKU | Section 15. True values are private |
| Episode record | per day, per SKU | Section 14.3. Private until the episode ends |

## 5. Demand model

### 5.1 The form

For SKU i on day t at price p. T2.4 calibrates it and chooses the family and pooling within this
form.

```
log lambda_{i,t}(p) = alpha_i                                     item-store level        (P10)
                    + tau_i * years_since(date_t, ref_date)       trend                   (P16)
                    + sum_k [a_{g,k} sin(2 pi k doy_t/365.25)
                             + b_{g,k} cos(2 pi k doy_t/365.25)]   seasonality, k=1..K_s   (P26)
                    + w_{g(i), weekday(t)}                        weekday effect          (P13)
                    + sum_e e_{g(i), e} * event_e(t)              event effects           (P14)
                    + sigma_{g(i)} * snap_{state}(t)              SNAP-day effect         (P15)
                    + log(1 + s_D)                                0 outside shift worlds  (P51)
                    + log( min( (p / p_ref_i)^beta_i , Lambda_max ) )   price response    (P11, P25)

D_{i,t} = CDF^{-1}( U_{i,t} ; lambda_{i,t}(p), k_i [, pi_i] )
```

- **Pooling.** g(i) is the SKU's department (`dept_id`). The weekday, event, SNAP and seasonal
  effects are department-level. The elasticity is pooled within the department, with item effects
  shrunk towards it (section 5.3). Level, trend, k and pi belong to the item-store. The department
  effects are one set per fit, common to its stores: one set for the train-and-dev stores and another
  for the test stores.
- **Level and reference date.** Weekday effects sum to zero over the seven weekdays, so alpha_i is the
  log level on an average weekday with no event, no SNAP day and the seasonal terms at zero.
  years_since counts calendar days divided by 365.25. In a world, ref_date is day t = 89 of its window,
  and alpha_i is the fitted log level on that date at the world's list price, trend and reference-price
  term included. Under the zero-inflated form, the level's standard error, its correlations and its
  envelope widths (section 5.2, step 5; protocol 8.2) are those of alpha_i + log(1 - pi_i), the log of
  expected demand, by the delta method. pi_i stays at its estimate in every world, so a draw moves
  expected demand by exactly its ratio. In a fit, ref_date is the middle calendar day of the days
  fitted; that choice changes no predicted demand and no draw.
- **Seasonality.** K_s is 0, 1 or 2, chosen by section 5.3's criterion (D-0051, D-0093).
- **Events.** Each event has a 0/1 column for the event day. With event leads E = 3 it has a second
  column, its run-up, for the three days before it, with an effect of its own. `event_e(t)` is the
  value of column e on day t, and the sum over e runs over all these columns. A day may carry several;
  under type coding a type counts once in each column. Run-up days of an event after the last fitted
  day are kept. A column that covers no fitted day has effect 0 and is not counted as a parameter, and
  T2.4 names it. Whether events are coded by type or by name, and whether E is 0 or 3, are chosen by
  section 5.3's criterion. The calendar lookahead F (P05) is at least E.
- **Count family.** The CDF is that of a negative binomial with mean lambda and size k_i (variance
  lambda + lambda^2/k_i), or its zero-inflated form with zero share pi_i (P18), whose mean is
  (1 - pi_i) lambda. Section 5.3's criterion chooses between the two.
  - **Both means are proportional to lambda,** so a price change moves expected demand by exactly
    the price response, and section 5.2's Lerner tie holds.
  - **The dispersion has a floor** (D-0157; test-engineer T2.3 r1 major 2). In every world k_i >=
    k_min = 0.01, a design value chosen for computation before any fit, not a measurement of
    demand.
    - As k falls the draw slows sharply, and below k_min a world might not finish.
    - The parameter file carries k_hat_i held between k_min and k_max, where k_hat_i is T2.4's
      fitted value, and the loader refuses a k_i below k_min (section 0).
    - T2.4 records how many item-stores the floor sets. Above 5% of the train-and-dev item-stores fitted, the lead files a
      question for Hari under D-0036 before G2 (protocol 10.10).
    - Where the floor binds, it understates that SKU's dispersion, which makes the store slightly
      easier for every arm.
    - After T2.4's first run that reads M5 sales, a change to k_min is a deviation (protocol 12).
    - **Which k each report uses** (D-0163; prof-stats G1 r6 m2). Section 5.3 selects and scores the
      candidate specifications with the fitted k_hat, since the floor guards the simulator and is no
      part of the model. Every report of the simulator's demand, T2.10's realism report included,
      uses the k the simulator carries. Beside the count of floored item-stores, T2.4 gives
      their holdout score under k_min. The 5% trigger counts item-stores under the selected
      specification only. The item-stores of the train-and-dev stores and those of the test stores are
      counted apart. Only the train-and-dev count, as a share of the train-and-dev item-stores fitted
      (300 for M5), is held against the 5%. The test count stays closed until protocol 3.5 (L3) opens
      it, and it triggers nothing, because k_min applies to every world and no test-store fit may
      inform it (protocol 3.5, L2). The holdout score under k_min uses the selected specification's
      selection fit, over the train-and-dev item-stores below the floor in that fit, with their number
      and their score under k_hat beside it.
  - **The dispersion has a ceiling,** k_max = 1,000,000, also chosen for computation before any fit
    (D-0309). For very large k the draw loses its precision and then fails without a sign.
    - The parameter file carries k_hat_i held between k_min and k_max, and the loader refuses a
      value outside. At k_max the variance is above the Poisson variance by lambda squared over
      1,000,000, which is 0.01% of it at a mean of 100 units a day, so the ceiling changes no result
      that can be measured.
    - Selection and holdout scoring use k_hat, as for the floor, and every report of the simulator
      uses the k it carries.
    - T2.4 counts the item-stores that the ceiling sets, train-and-dev and test stores apart. The
      test count is closed under protocol 3.5 (L3). The count triggers nothing. It does not count
      the item-stores whose sales vary no more than Poisson counts: section 5.3's prior on ln k holds
      k_hat_i down, so the count can be zero although there are many. This family cannot represent
      sales that vary less than Poisson counts.
    - After T2.4's first run that reads M5 sales, a change to k_max is a deviation (protocol 12).
  - **A hurdle form is not a candidate** (D-0099). Its zero share does not move with price, so its
    mean, (1 - pi_i) lambda / (1 - P(0 | lambda)), responds to price less than lambda does, most for
    slow movers. List would then not be the static optimum at r = 1. Arithmetic on assumed values:
    at k_i = 1 the mean given a sale is 1 + lambda, so with b_hat = 4 and lambda = 1 at list, the
    1.20 price earns 0.45 x 1.48 / (0.25 x 2) = 1.33 times list's static profit.
- **Inverse-CDF coupling.** Demand is the inverse CDF at a pre-drawn uniform U_{i,t}.
  - **The inverse CDF is the generalised one** (D-0137): CDF^{-1}(U) is the smallest integer x >= 0
    with F(x) >= U, where F is the count family's CDF, zero inflation included:
    F(x) = pi_i + (1 - pi_i) F_NB(x), with pi_i = 0 for the negative binomial.
  - **In the zero-inflated form** demand is 0 when U <= pi_i. Otherwise it is F_NB's generalised
    inverse at q = min((U - pi_i) / (1 - pi_i), 1 - 2^-53), the largest double below 1. In floating
    point, (U - pi_i) / (1 - pi_i) can round to exactly 1 at the top shock cell, which would give an
    infinite demand. The guard changes only that case (D-0157; test-engineer T2.3 r1 minor).
  - **p is the applied price**: section 6's rounded grid price at the index after clipping, the price
    charged and recorded. It is never the requested price.

  Two consequences follow, and both are tested:
  - the shocks do not depend on the agent's actions, so every arm on the same world and seed faces
    the same shocks;
  - for a fixed U, demand never increases when the price rises.
- **Price-lift cap.** The price response is capped at Lambda_max = 8 times demand at list (P25,
  D-0045). Constant elasticity is a local approximation. Without the cap, the protocol's x3
  elasticity scale would give demand at the 0.50 multiplier of 2^28.8, about 5 x 10^8 times demand at
  list (arithmetic). The cap binds only below list. The cap belongs to the simulator, not to the fit
  (section 5.3, item 1).
- **Reference price.** p_ref_i (P12) is the item's regular price at this store. It is both the
  reference in the demand model and the list price the agent sees, so T2.4 must fit beta with the
  same definition. On any day the reference price is the most frequent weekly price, in whole cents,
  among the item's price records at the store in the R_ref price weeks before the price week that holds
  the day. If prices tie, the one charged most recently counts. Where some of those weeks have no
  record, the others serve. With none, the day's own price serves, so that day says nothing about price
  response. In the fit every day has its own reference price, p_ref_i(t). A world's list price is the
  same function at its window's first day, held for the whole window. A lasting price change therefore
  counts as a deviation until the new price is the most frequent one, after R_ref / 2 weeks for a
  single clean change, and as the regular price from then on.
- **The level follows the reference price in the fit.** Every fit of section 5.3 carries one more term,
  rho_{g(i)} x log(p_ref_i(t) / p_ref_i(ref_date)), with one coefficient per department and fit. In a
  world p_ref_i is constant, so the term is part of alpha_i and the form above is unchanged. Without
  it, a lasting price change would count as a price response for about 13 weeks and then as none,
  although sales may stay where the change put them. That pulls beta towards zero. The new term takes
  the pull out as far as a department's items share one lasting response. An item whose own differs
  keeps a smaller pull, in proportion to the difference. rho_g is reported and is not read as an
  elasticity, and T2.4 gives its standard error and beta_d beside it. T2.4 also reports, by department,
  the share of item-store-days charged off the reference price, in two parts: runs of weeks at one
  price that end because that price has become the reference price (lasting changes), and all others.

### 5.2 Margins and elasticities are tied (D-0093)

**The problem.** Take constant elasticity, a unit cost c = (1-g) p_ref and price multiplier m. With
stock not limiting, daily profit is proportional to (m - (1-g)) m^beta.

- For |beta| <= 1 profit rises with price, so the best price is the top of the allowed range.
- For |beta| > 1 the best multiplier is m* = (1-g)|beta| / (|beta| - 1). It equals 1 (list) only when
  |beta| = 1/g. This is the Lerner condition.

Arithmetic on round 1's assumed values (g = 0.25, grid up to 1.20, no cap binding), not results:

| |beta| | 0.2 | 1.0 | 1.5 | 2.0 | 2.67 | 3.0 | 4.0 | 6.0 |
|---|---|---|---|---|---|---|---|---|
| m* | top | top | 2.25 | 1.50 | 1.20 | 1.125 | 1.00 | 0.90 |
| best grid price | 1.20 | 1.20 | 1.20 | 1.20 | 1.20 | 1.10 | 1.00 | 0.90 |
| static gain over list | 73.6% | 50.0% | 36.9% | 25.0% | 10.7% | 5.2% | 0 | 12.9% |

Under round 1's elasticity ceiling of -0.2 and an independently assumed margin, most SKUs would have
had a static optimum away from list. The naive arm, which prices at list, would then lose a margin
that is an artefact of two unrelated assumptions, and every arm that moves off list would gain it.

**The rule** (D-0093, which supersedes D-0083, D-0070, D-0069, D-0065, D-0052 and D-0045 and restates every part it keeps).

0. **The band is fixed before T2.4 reads any M5 sales** (prof-or B5; D-0093). That is the same
   trigger as section 5.3's calibration rules, and protocol 10.1's ordering.
   - **The classification band** is P30 as recorded in the ledger before T2.4's first registered run
     that reads M5 sales. It decides every SKU's source and the 50% test below.
   - **Before that run, T2.5 may replace the G1 default** (perishable 0.25 to 0.45, non-perishable
     0.15 to 0.35). It may do so only by a decision whose inputs are verified sources, and which
     states the mapping from source to band. No M5 data, no elasticity output and no analysis of
     price response may be among its inputs.
   - **That run and every elasticity run record** the band they used and the seq of the decision that
     fixed it, or "G1 default".
   - **At G2 the integrity-auditor checks** the ledger: the band's record precedes T2.4's first run
     that reads M5 sales, and the parameter file's P30 equals the band the runs recorded. The loader
     also checks it (section 16, item 15).
   - **Any later change to P30 is a deviation** under protocol section 12. The source counts and the
     50% result at the pre-registered band are reported next to the new ones.
   - **Specification and standard errors, fixed in advance** (prof-or M-F1, G1 prof-stats M3).
     - Classification uses one specification only: the one selected by section 5.3's criterion,
       which is fixed in this spec now and never reads a source count.
     - The standard-error method is fixed here, in step 1. No other method may set s_i.
     - The source counts under every other specification T2.4 fitted are reported beside the
       selected one. That covers the other 23 candidates of 5.3, the fit that keeps suspect days, and
       the unpooled fit. They change nothing.
1. **The estimate.**
   - beta_tilde_i is T2.4's chain-wide raw point estimate of item i's own-price elasticity, signed,
     from the specification section 5.3 selects (its primary fit). It is fitted on train-and-dev
     stores' data up to the end of the dev window (protocol 3.5, rules L1 and L2).
   - s_i is the **marginal** standard error of ln|beta_tilde_i|, department part included. It comes
     from the selected model's own estimate of its uncertainty: the delta method on its covariance
     matrix for a frequentist fit, or the posterior standard deviation for a Bayesian fit. It is
     about SE(beta)/|beta|.
   - s_d is the same quantity for the department's pooled log elasticity. The correlation between
     the two estimates comes from the same covariance or posterior draws, and is the loading of
     step 4 (P28).
   - A bootstrap may be run as a diagnostic of these. It never replaces them.
2. **Each SKU's elasticity source** is set by beta_tilde_i, s_i and the classification band of the
   SKU's shelf-life class. The band's interval [1/g_hi, 1/g_lo] is [2.22, 4.00] for perishables and
   [2.86, 6.67] for non-perishables at the defaults.
   - **The precision limit** s_max = 0.5 is fixed now: a `data` estimate must be at least about twice
     its standard error.
   - **s_max moves labels only (prof-or m15).** `data` and `weak` SKUs are simulated identically, so
     s_max cannot change the dynamics. It changes only the 50% count and the paper's sentence.
   - At s_i = 0.5 about 46% of the stated uncertainty falls outside the limit (step 4), so a `data`
     SKU near s_max is drawn almost uniformly across it.

   | Source | Condition | b_hat_i | Label | r |
   |---|---|---|---|---|
   | `data` | beta_tilde < 0, 1/g_hi <= abs(beta_tilde) <= 1/g_lo, s_i <= 0.5 | abs(beta_tilde) | DATA (P11) | drawn |
   | `weak` | beta_tilde < 0, inside the band, s_i > 0.5 | abs(beta_tilde), used by assumption | ASSUMPTION (P27) | drawn |
   | `edge_inelastic` | beta_tilde < 0 and abs(beta_tilde) < 1/g_hi, near-zero estimates included | 1/g_hi | ASSUMPTION (P27) | 1 |
   | `edge_elastic` | abs(beta_tilde) > 1/g_lo | 1/g_lo | ASSUMPTION (P27) | 1 |
   | `wrong_sign` | beta_tilde >= 0 | 1/g_hi, the least price response the band allows | ASSUMPTION (P27) | 1 |

3. **Book margin and cost.** g_i = 1/b_hat_i. The book unit cost is
   c_i = p_ref_i x (1 - 1/b_hat_i), rounded to the cent (prof-or m12), a half cent up, as section 6
   rounds (D-0138). The product is computed in exact decimal arithmetic. For an edge SKU, 1 - 1/b_hat_i
   is 1 - g, a decimal, so ties are common and the rule decides them.
   - That rounded value is the book cost in both the array and the text, and it is the true cost
     outside the cost family.
   - In cost-shift worlds the true cost is (1 + s_c) times it.
   - For `data` SKUs the margin follows from the data through the Lerner assumption (L21). For the
     others it follows from an assumption: the band's edge, or an imprecise estimate.
4. **The world's elasticity** is beta_{i,w} = -b_hat_i x r_{i,w}, further multiplied by s_b in shift
   worlds (section 12).
   - **`data` and `weak` SKUs: one truncation per SKU, through a shared department score** (D-0093;
     prof-or M-E3, B6, B7). With a = ln(3)/3, protocol 3.5's limit:
     1. z_d is a standard normal, one per department and world, shared by every drawn SKU of that
        department. e_i is a standard normal, one per SKU and world. Both come from the world's
        parameter stream, in the order of section 13.
     2. z_i = w_i z_d + sqrt(1 - w_i^2) e_i. The **loading w_i** is:
        - **max(0, Corr(ln|beta_tilde_i|, ln|beta_tilde_d|))**: the correlation between the item's
          estimate and its department's pooled estimate, both on log scale. It comes from the same
          covariance matrix or posterior draws of the selected model that give s_i and s_d (step 1,
          P28), so it lies in [0, 1] (prof-or B7).
        - **It reduces to s_d / s_i** exactly when the item's estimate loads on the department's
          estimate with coefficient 1. Under partial pooling it is smaller, about
          (1 - lambda_i) s_d / s_i.
        - **w_i = 0 when the fit gives no department estimate or no such correlation.** The draws
          are then independent, which errs towards less train-world spread, against the hypothesis
          of transfer.
        - **A negative fitted correlation is floored at 0.** T2.4 reports how many were floored.
     3. ln r_i is the inverse CDF of N(0, s_i^2) truncated to (-a, a), evaluated at Phi(z_i):
        ln r_i = s_i Phi^(-1)( Phi(-a/s_i) + Phi(z_i) (Phi(a/s_i) - Phi(-a/s_i)) ), where Phi is the
        standard normal CDF. s_i = 0 gives ln r_i = 0.
        - **Tail stability.** It is evaluated in a tail-stable form, log-space or erfc-based (for
          example `scipy.stats.truncnorm`). For small s_i, Phi(-a/s_i) underflows, and the naive
          formula loses precision (prof-or m16).
        - **The clamp.** Phi(z_i) is clamped to [1e-12, 1 - 1e-12], so that rounding can never land
          exactly on the limit. The clamp changes a draw only when |z_i| > 7.03, which has
          probability about 2e-12 per draw. The clamped draw is then still strictly inside the limit.
   - **Why it is exact, checkable by reading** (prof-or B6):
     - z_i is exactly standard normal, because w_i^2 + (1 - w_i^2) = 1. So Phi(z_i) is exactly
       uniform on (0,1).
     - Step 3 is the inverse CDF of N(0, s_i^2) truncated to (-a, a). Each SKU's ln r therefore has
       exactly the truncated marginal that protocol 3.5 requires. It lies strictly inside the limit,
       in one step, with no loop and no redraw.
     - Two SKUs of the same department have score correlation w_i w_j; SKUs of different
       departments are independent. When the fitted errors have a one-factor structure (items
       correlated only through their department), w_i w_j is the fitted correlation of the two
       items. Otherwise the copula keeps each item's fitted correlation with its department, and
       carries the item-item correlation through it.
     - Step 3 is increasing in z_i, so a department draw z_d moves every member's r the same way.
       No item part is pushed against its department, unlike D-0065's sequential truncation.
     - The only compression of the department shift is the truncation of each marginal itself,
       which the protocol's limit imposes on any construction.
   - **If the fit gives no department correlation**, w_i = 0 and the draws are independent across
     SKUs. L25 then states the consequences.
   - **Truncated mass.** For each SKU, 1 - (Phi(a/s_i) - Phi(-a/s_i)) is recorded: the share of its
     stated uncertainty that the nominal worlds leave out. It replaces a count of redraws.
   - **Edge and wrong-sign SKUs.** r = 1 in every world. Section 5.2, "What r = 1 means", states the
     consequences.
   - **The same rule in train, dev and test worlds.** Elasticity is chain-wide (protocol 3.5, L2), so
     a test store's own data never enter it.
5. **Demand levels** are drawn the same way, with a = ln(2)/3, around each item-store's own point
   estimate alpha_hat_{i,s}, the level of section 5.1 at the middle of the world's window. Its standard
   error is that of the same linear combination of coefficients, from the fit's covariance, with
   section 5.1's term in pi_i under the zero-inflated form. The trend stays at its estimate.
   - a shared standard normal score per department, and an item one;
   - loading w = 0. Section 5.1 does not pool levels, so the fit gives no (store, department) level
     estimate. The mean of the items' own levels does not stand in for one: each item is part of that
     mean, so n independent estimates of equal precision would each correlate 1/sqrt(n) with it. The
     shared score stays in section 13's draw order and is unused. T2.4 reports, per store and
     department, the mean pairwise correlation of the level estimates at the middle of each window, in
     the fit's covariance;
   - one truncated inverse-CDF step, evaluated tail-stably as in step 4.

   Test stores' levels come from test-store data (protocol L2). Censoring bias is not in these draws:
   it enters the calibration envelope of protocol 8.2.

Round 1's P23 and P24 (elasticity ceiling and floor) are replaced by step 2.

**What it gives.** At r = 1, list is the static optimum for every SKU, to within the cent rounding of
step 3, ignoring inventory costs. This needs a count family whose mean is proportional to lambda,
which both of section 5.1's candidates are (D-0099).

- Spoilage, holding and order fees raise the marginal cost of a sold unit, so for perishables the
  static optimum lies slightly above list.
- By prof-or's arithmetic (G1 r1, m2) the gain is second order, about 0.3% at g = 0.45 with a 5% cost
  uplift. It is not a finding.
- Edge and wrong-sign SKUs always have r = 1, so at nominal they never have a static corner.
Off r = 1, which only `data` and `weak` SKUs reach, by arithmetic on the assumed band (the cap does
not bind near list):

| b_hat (g) | r = 0.693 | r = 0.833 | r = 1 | r = 1.2 | r = 1.442 |
|---|---|---|---|---|---|
| 2.22 (0.45) | 1.57 -> 1.20, +9.1% | 1.20 -> 1.20, +3.1% | 1.00, 0 | 0.88 -> 0.90, +3.0% | 0.80 -> 0.80, +13.6% |
| 2.50 (0.40) | 1.42 -> 1.20, +9.4% | 1.15 -> 1.20, +2.6% | 1.00, 0 | 0.90 -> 0.90, +2.9% | 0.83 -> 0.80, +11.8% |
| 3.33 (0.30) | 1.23 -> 1.20, +9.4% | 1.09 -> 1.10, +2.3% | 1.00, 0 | 0.93 -> 0.90, +1.6% | 0.88 -> 0.90, +10.6% |
| 4.00 (0.25) | 1.17 -> 1.20, +8.6% | 1.07 -> 1.10, +1.9% | 1.00, 0 | 0.95 -> 1.00, 0 | 0.91 -> 0.90, +10.2% |
| 5.00 (0.20) | 1.13 -> 1.10, +7.8% | 1.05 -> 1.10, +0.9% | 1.00, 0 | 0.96 -> 1.00, 0 | 0.93 -> 0.90, +6.9% |
| 6.67 (0.15) | 1.09 -> 1.10, +7.3% | 1.04 -> 1.00, 0 | 1.00, 0 | 0.97 -> 1.00, 0 | 0.95 -> 1.00, 0 |

Each cell reads: m*, then the best grid price, then that price's static gain over list. The columns
r = 0.693 and r = 1.442 are the protocol's truncation limits, the worst case; typical draws lie closer
to 1. These rows assume m_hi >= 1.20. If the data put m_hi at 1.00, every "1.20" and "1.10" above
becomes list, which is also naive's price.

**Counting and reporting (prof-or B4a).**

- **The parameter file.** It records each SKU's source. The loader refuses a SKU without one
  (D-0036).
- **The paper's parameter table** is generated from that file:
  - one row for P11 and one for P27, each with its SKU count by shelf-life class;
  - the realised distribution of margins and elasticities by source, not just the band.
- **The threshold.** If more than 50% of the SKUs, overall or within the perishable or the
  non-perishable SKUs (the two classes of the margin band, P30), are not `data` at the classification
  band of step 0, the lead files a question for Hari under D-0036 before G2. `weak` SKUs count as not
  `data`. The counts for short and medium shelf life are printed beside it and trigger nothing here.
- **The paper's sentences are fixed now.** The first is used at or below the threshold, the second
  above it, the third with either, and the fourth with either if <n_dep> is not 0:
  - At or below it: "Own-price elasticities are calibrated to the data, pooled within department
    where the calibration pools, for <n_data> of the 50 SKUs: their estimates lie inside the assumed
    margin band and are at least about twice their standard error. For the other <n_rest>, the
    elasticity is an assumption. <n_edge> estimates fell outside
    the band or had the wrong sign, and are set at its edge. <n_weak> lay inside it but were less
    precise, and are set at the estimate."
  - Above it: "For <n_rest> of the 50 SKUs, elasticity is an assumption, and the paper's pricing findings
    rest on that assumption. We take an elasticity from the data only if its estimate lies inside our
    assumed margin band and is precise, that is, at least about twice its standard error. <n_edge>
    estimates fell outside the band or had the wrong sign, and are set at its edge. <n_over> of these
    were precise all the same. There the sales gave an answer, and we replace it by the edge of our
    assumed band. <n_weak> estimates lay inside the band but were not precise, and are set at the
    estimate. For <n_vague> of the <n_rest> altogether the standard error is more than half the size of
    the estimate. That limit is relative: an estimate near zero can miss it although its whole interval
    lies outside our band. The precision goes by the standard error that the fit states. That one treats
    days as independent, and the residuals of this fit are not, so it is probably too small, also for the
    <n_data> SKUs whose elasticity comes from the data. On simulated sales with few price changes it was
    too small as well, a little for estimates that rest on the SKU's own prices and clearly for those that
    rest on its department; <n_dep> of the <n_data> and <n_dep_over> of the <n_over_low> precise ones at
    the inelastic edge do (<where>). A small standard error also does not make an estimate right: prices
    were not set by an experiment, and the estimates depend on how suspected stockout days are treated."
    - A sentence whose number is 0 is left out. If <n_over> is 0, "There the sales gave an answer, and we
      replace it by the edge of our assumed band" goes with it, and if <n_vague> is 0, the sentence on the
      relative limit. <n_dep> and <n_dep_over> are given when they are 0 too, as "none".
    - <n_edge> counts the `edge_inelastic`, `edge_elastic` and `wrong_sign` SKUs, <n_over> those of them
      with s_i of 0.5 or less, <n_over_low> those of them that are `edge_inelastic`, <n_weak> the `weak`
      SKUs, and <n_vague> all SKUs with s_i above 0.5, so <n_over> and <n_vague> make <n_rest>. <n_dep> and
      <n_dep_over> count the SKUs that rest on their department (protocol 8.2) among the `data` SKUs and
      among the <n_over_low>. <where> is the place that gives the figures of T2.4a's study of s_i, as
      simulated, with those on the SKUs that a world draws beside them (D-0493, D-0497).
    - **This sentence replaces one that was fixed before the sales were read** (D-0492, D-0510; prof-stats,
      event 4488 and T2.9c r1). Up to version 1.7.0 it said that for all <n_rest> "the data did not
      identify the own-price elasticity to the stated precision". At most that is true of the <n_vague>,
      and for some of these the sales may have spoken against our band all the same. The new sentence was
      written after T2.4's first fit and the count of precise estimates, and before any arm had a score.
      The paper's deviations table gives the old words and the new ones.
  - Directly under the second, in the body and not in an appendix, two more texts (D-0479). They too were
    written after T2.4's first fit had given the counts (D-0469), and before any arm had a score:
    - **Which way it leans:** "For <n_low> of these SKUs the estimate was less price-sensitive than the
      assumed margin band allows, and for <n_wrong> it had the wrong sign. The simulator sets them all
      at the least price-sensitive edge of the band, so they respond to price more strongly than their
      estimates say. This raises the value of active pricing, and can favour the arms that price most."
      If <n_high> is not 0, it goes on: "For <n_high> SKUs the estimate was more price-sensitive than the
      band allows. They are set at its most price-sensitive edge, so they respond less strongly than
      their estimates say." <n_low>, <n_high> and <n_wrong> count the `edge_inelastic`, `edge_elastic`
      and `wrong_sign` SKUs.
    - **Both treatments of suspect days** (5.3, item 2). A table gives, for the fit that drops them and
      for the fit that keeps them, the number of SKUs from each source and the pooled price response
      of each department whose values may be printed (D-0329). For the first fit it also gives how many
      SKUs have s_i of 0.5 or less, for all SKUs outside the band or with the wrong sign together and for
      each such source of five SKUs or more, and says whether more than half of the `data` SKUs are `data`
      in both. Under it:
      "The counts depend on how suspected stockout days are treated, which we fixed before we saw the
      sales. With them dropped, <n_data> SKUs count as `data`, <n_low> lie at the inelastic edge,
      <n_high> at the elastic edge and <n_wrong> have the wrong sign. With them kept it is <m_data>,
      <m_low>, <m_high> and <m_wrong>. The number of `data` SKUs hardly moves, but that is no sign of
      stability: the number with the wrong sign goes from <n_wrong> to <m_wrong>, and the price response
      of the two larger departments goes from clearly negative to weak or none. We cannot say which
      treatment is right. Under both, most SKUs respond to price more strongly in the simulator than the
      sales say, and by more if the suspected days were true days without demand."
    - **No count inside a small group** (D-0329, D-0497, D-0499). For a group of one to four SKUs only its
      name and its size are printed, and not how many of them have a property, also where that would
      follow by subtraction. If the sources outside the band with one to four SKUs have fewer than five
      between them, or if none or all of theirs are precise, <n_over> is "at least" the sum over the other
      such sources, and the two sentences on <n_vague> are left out. If <n_edge> is one to four, "Some of
      these may be precise all the same, and we would then replace an answer of the sales by the edge of
      our assumed band" stands in place of the two sentences on <n_over>, and those on <n_vague> are left
      out. If <n_data> is one to four, nothing is said on `data` in both and <n_dep> is left out. If the
      `edge_inelastic` SKUs are one to four, or <n_over_low> is less than five, <n_dep_over> is left out.
    - The numbers come from the open records on the fit named in D-0469, and these words were written
      for it, those on its residuals included. If another fit takes its place, they are held against the
      new record, by a decision, before any arm plays its worlds.
  - With either: "For the <n_edge> SKUs set at a band edge, the nominal worlds carry no uncertainty
    in elasticity at all. For the others, they leave out <truncated mass> of the stated uncertainty."
    This goes beside the truncated-mass figure (prof-or M-E1 i). <truncated mass> is the mean over the
    drawn SKUs, in per cent, with the smallest and the largest in brackets. If no SKU is drawn, the
    sentence that begins "For the others" is left out. The demand levels get a sentence of their
    own: "For demand levels, the nominal worlds leave out <mass> of the stated uncertainty." There
    <mass> is the mean over the item-stores and windows of all nominal worlds, each item-store and
    window counted once although two test worlds share it, in per cent, with the smallest and the
    largest in brackets. While the test stores' numbers are closed (protocol 3.5), it is given for
    train and dev worlds only.
  - With either, if any `data` SKU rests on its department (protocol 8.2): "Of the <n_data> SKUs
    whose elasticity counts as calibrated, <n_dep> take it mainly from the other items of their
    department. Their standard errors treat the spread between items as known and are probably too
    small, so for them an estimate of twice its standard error is weaker evidence than it looks." If
    <n_data> is one to four, D-0329 keeps <n_dep> out: the sentence is then printed whatever <n_dep>
    is, with "some may" in its place.

**The check before G2** (T2.4, with T2.5's parameter file). It is a registered analysis run on the
train and dev nominal worlds; test worlds are not used. It runs with T2.4's frozen code after T2.6 has
written those worlds from the parameter file. T2.4 can close before it; G2 cannot pass before it. It
reports:

- the classification band used, and the seq of the decision that fixed it (step 0);
- the holdout criterion, the seq of the decision that fixed it, and the specification it selected;
- the raw, signed distribution of beta_tilde by shelf-life class, the count of SKUs from each source,
  and the wrong-sign count, all under the selected specification; the counts under every other
  specification fitted, beside them;
- the distribution of s_i and of s_d, the elasticities' fitted loadings w_i and how many were floored
  at 0, the mean pairwise correlation of the level estimates (step 5), and the truncated masses of
  step 4;
- for each department, the realised standard deviation over the 36 train worlds of its mean ln r,
  next to s_d. It is computed from the draws alone, with no simulation (a check on the draw of step 4);
- corners by source. A corner is a SKU-world whose best allowed grid price, with stock not limiting,
  is the top or bottom allowed level and is not list. Edge SKUs have none at nominal, by
  construction;
- the distribution of the static gain over list.

**If more than 10% of `data` SKU-worlds are corners**, the corners come from the spread of the draws,
not from the band. The margin band is not changed for this reason.

- **The lever is the draw limit of protocol 3.5.** Narrowing it reduces corners. The lead takes that
  to protocol-author, by decision before G2, which Hari approves under protocol 12, since it changes
  the test and shift worlds. T2.6 has written worlds by then, so it writes every world again under the
  new limit, test, shift and variant worlds included, with the same world keys, and this check is run
  again, as is every other run that read the old worlds (protocol 4.10's check of the Poisson count,
  T2.6b, T2.8, T2.9 and T2.10 among them).
- **The protocol's rule applies to any change of the limit** (protocol 3.5). A limit must stay strictly
  inside the innermost shift levels. If it were ever widened beyond them, for example because the
  truncated masses were judged too large, the shift grid would widen with it under protocol 8.2.
- **The current limits sit exactly at the innermost levels**, as open intervals, so any widening
  triggers that rule.

**What clipping does (prof-or M-L1).** Arithmetic on assumed values, not findings.

- **(i) Edge SKUs respond to price more than their data say.**
  - Example: a raw |beta| of 1.0 is set to 2.22. A 0.80 multiplier then lifts demand
    0.8^(-2.22) = 1.64 times, where the data imply 0.8^(-1) = 1.25.
  - This inflates the value of active pricing relative to the evidence. Every arm that prices
    actively can gain from it, the oracle included, so the gap D grows too.
  - The arms that gain most are those that price most actively. If those are the learned policies,
    the bias runs in the direction of H1 and H2.
  - Two things limit it. Wrong-sign SKUs sit at the inelastic edge, which keeps the bias as small as
    the band allows. The protocol's elasticity-down levels (8.1) show what happens if price response
    is weaker: s_b = 1/3 takes 2.22 to 0.74.
  - L4 and L21 say this.
- **(ii) Margins pile up at the top of the band.** Edge-inelastic and wrong-sign SKUs carry the top
  margin of their band: 0.45 for perishables, 0.35 for non-perishables. A one-day perishable's
  newsvendor ratio at that edge is 0.45 (section 7.1). The paper shows the realised margins by
  source.
- **(iii) Margin and elasticity move together.** For edge SKUs, moving g_hi (a sensitivity on P30)
  moves margin and elasticity at once, so it is not a margin-only experiment. The unit-cost shift
  (P54) isolates margin: it changes the true cost, and leaves the elasticity and the book values
  unchanged.

**What r = 1 means for edge SKUs (prof-or M-E1).** It is the right trade against static corners,
since a draw below the inelastic edge would bring them back. It has three consequences, stated here
and in L26.

- **(i) Uncertainty is inverted.** The SKUs whose estimate the band replaces carry no world-to-world
  uncertainty, while those that keep their estimate are drawn. The truncated mass covers drawn
  SKUs only. For edge SKUs the nominal worlds leave out all of the uncertainty, and the third fixed
  sentence above says so beside the truncated-mass figure.
- **(ii) The source can be read off, in effect.**
  - b_hat_i = p_ref_i / (p_ref_i - c_i) is computable from the observation.
  - For an edge SKU it equals 1/g_hi or 1/g_lo, to within the cent rounding of c_i. The band is
    designer knowledge (protocol 4.8). So a designer can tell an edge SKU from a `data` or `weak`
    one, and then knows its nominal elasticity exactly, since r = 1.
  - The nominal worlds therefore test no elasticity learning on edge SKUs, which may be up to half
    the store.
  - This helps the model-based arms (`heuristic`, `pto`) as much as anyone, which is conservative for
    H2.
  - For drawn SKUs the book cost gives the point estimate, and the true value differs by the world's
    r.
- **(iii) Report by source.** The elasticity shift family is the only place where edge SKUs meet a
  misspecified elasticity. Results split by source are therefore required, not optional, for any
  claim about pricing. The episode record carries each SKU's source (section 14.3) so that the
  protocol's by-source analysis can be computed. G1 should check that the protocol carries it.

**What it means for the arms and the paper.**

- **At nominal values, list price is the static optimum, ignoring inventory costs.** This holds for
  every SKU at r = 1, and for every edge SKU always. It rests on an assumption: regular prices sit at
  the chain's own elasticity estimate.
- **So a pricing gain over naive at nominal can come from only two sources:**
  - pricing that responds to stock, freshness or the calendar;
  - a draw of a `data` or `weak` SKU away from its point estimate, worth a static gain of a few per
    cent at typical draws.
- **Under the elasticity shift,** list stops being optimal by design (protocol 8.1).
- **Parity.** The heuristic's price rule holds list plus a shared static offset, or, for a perishable
  whose case outlasts its demand, a lower level computed from book values (D-0268). It moves each SKU to
  any allowed lower level through stock-triggered markdowns (protocol 4.10, T3.1; D-0096, as carried
  by D-0102).
- **What the paper may say.** Pricing gains at nominal are dynamic, not corrections of mispriced list
  prices. It reports the source counts in the fixed sentence above, and it states point (i).

**Bounds after any shift (prof-or M6, m14).** At the protocol's levels, by arithmetic:

- **At P30's defaults:** |beta| lies in [2.22 x 0.693 / 3, 6.67 x 1.442 x 3] = [0.51, 28.8]. Above
  list, the price effect is at least 1.2^(-28.8), about 0.005.
- **At the ends of P30's range:** the band's interval runs from 1.82 to 10.0, so |beta| lies in
  [1.82 x 0.693 / 3, 10.0 x 1.442 x 3] = [0.42, 43.3]. Above list, the effect is at least
  1.2^(-43.3), about 4 x 10^(-4).
- Below list, the cap limits the price effect to 8 times in either case.
- So `demand_units` and the fill rate stay finite and comparable at every level. In particular,
  demand at a deep markdown is at most 8 times demand at list, times the calendar and level effects.

### 5.3 Calibration rules, fixed before any data are read (D-0093, D-0099; G1 prof-stats M3)

These rules bind T2.4. They are fixed now, before T2.4 reads any M5 sales. T2.4 applies them and
records what they produce; it chooses none of them. What sections 5.1 to 5.3 have it report of the test
stores stays closed until protocol 3.5 (L3) opens it.

The constants below (such as 7 days, 1%, 0.001 nats and the 24 candidates) are rules of the calibration
procedure. They do not enter the simulator, so like s_max and the 50% threshold they are not
parameters of section 15.

1. **Which days enter.**
   - Only days on which the item has a price record at that store, its listed days, enter any fit.
     The guide says a missing price means the item was not sold that week.
   - Chain-wide quantities, and the item-store quantities of train and dev worlds, are fitted on the
     train-and-dev stores up to the last dev day (protocol 3.5, L1 and L2).
   - The item-store quantities of test worlds are fitted on the test stores up to day T, with the
     specification selected in item 4. There is no reselection on test-store data. Elasticity is not
     estimated there. It is held at beta_tilde_i, the value with which the train and dev levels are
     fitted. Items 2 and 7 apply unchanged, and suspect days are dropped.
   - **Prices the simulator can charge.** A day enters a fit or the holdout score only if its price is
     0.50 to 1.20 of its reference price, both included, in the hundredths of section 6. On those days
     the price response is fitted and scored as (p / p_ref)^beta, with no cap. Suspect runs and mu_bar
     (item 2) and P19, P20 and P22 are computed before these days are set aside. T2.4 reports how many
     days this removes, by item, and on how many of the remaining days the fitted lift exceeds
     Lambda_max, by item, beside the item's source.
2. **Suspect stockout runs** (the "suspect zero runs" of section 15.1, and protocol 3.5 and 8.2).
   - For an item-store, mu_bar is its mean daily sales over its listed days in the data being fitted.
   - A run of consecutive listed days with zero sales is **suspect** if its length is at least
     max(7, ceil(ln(100) / mu_bar)) days. That means at least a week, and at least as long as a run
     a Poisson process at rate mu_bar would produce with probability below 1% per run, that is, for
     a run starting on a given day.
   - Every day of a suspect run is a suspect day. An unlisted day ends a run. In a fit, runs are looked
     for within the days being fitted. For the holdout they are looked for in all days up to the last
     dev day, so a run that began earlier keeps its length. An item-store with no sale has mu_bar = 0
     and no suspect day; T2.4 reports how many there are.
   - **The primary fit drops suspect days** from the likelihood, treating them as censored.
   - **The second fit** keeps them as zeros. It serves only protocol 8.2's calibration envelope,
     together with an unpooled (own-item) elasticity fit of the same specification. Both are fitted on
     the days of the refit (item 3), up to the last dev day. The unpooled fit drops suspect days, as
     the primary fit does.
   - The rule over-flags, for two reasons (G1 r2 prof-stats n2).
     - Poisson flags more runs than an overdispersed count model would.
     - The 1% is per run start. Over the hundreds of listed days in a series, the chance that at
       least one run of that length occurs with no stockout is much higher. Some flagged runs in long
       series are therefore genuine zero-demand runs.

     The two fits carry both errors into the envelope. T2.4 reports the share of days flagged, by
     shelf-life class. No rule changes.
3. **The holdout.** It is time-split.
   - The holdout is the dev window, days T-567 to T-388 (protocol 3.3), on the train-and-dev stores.
   - Every candidate specification is fitted on the listed, non-suspect days before the holdout
     (day T-568 and earlier) whose price item 1 lets in.
   - It is scored on the holdout's listed, non-suspect days, under the same price rule. Suspect status
     there uses mu_bar from the fitting days.
   - The selected specification is then refitted on all data up to the last dev day for the
     parameter file.
4. **The candidate set, fixed.** Every combination of:
   - count family: negative binomial or zero-inflated negative binomial. A hurdle form is not a
     candidate (section 5.1; D-0099);
   - seasonality: K_s = 0, 1 or 2;
   - events: coded by `event_type` or by `event_name`;
   - event leads: E = 0 or 3 days.

   That is 24 specifications. Every one also has the item-store level, the trend, the reference-price
   term of section 5.1, department weekday and SNAP effects, and own-price elasticity pooled within the
   department with item shrinkage. None has a store-day shock (L6).
5. **The criterion.**
   - It is the mean log predictive probability of the observed daily unit sales, per holdout
     observation, pooled over the 50 selected items and the train-and-dev stores. The probability is
     that of the count distribution at the estimated parameters. Highest wins.
   - Where several specifications lie within 0.001 nats per observation of the best, the one with
     the fewest parameters among them wins; if several have the fewest, the one with the higher score.
     Parameters are the coefficients estimated in the fit.
   - This one criterion chooses the count family, K_s, the event coding and the leads, and so the
     specification that classifies elasticity sources (section 5.2, step 0).
6. **What T2.4 records.**
   - A decision naming the selected specification, citing this section.
   - In its registered run: all 24 scores, both fits, the share of suspect days, and the source
     counts under every specification. The counts of the other 23 come from their selection fits (days
     to T-568). The selected one is counted from its selection fit too, for comparison, and from its
     refit, which alone sets the sources.
   - For comparison with P25, the lift at deep discounts, in two ranges: 0.50 to 0.70 of the reference
     price, and below 0.50 (the days item 1 sets aside), in the hundredths of section 6. In each range,
     for each item: the units sold on its listed, non-suspect item-store-days, divided by the units the
     selected specification's refit expects on the same days at the reference price. Items with fewer
     than 28 such days in the range are left out. T2.4 gives, for each range, the number of items that
     qualify, the median lift, and the largest with its days and expected units. If none qualifies, it
     says that the data hold no comparison. None of this changes P25.
7. **How a fit is made.**
   - **Elasticities.** beta_i = beta_d + u_i on the signed scale, with u_i normal, mean 0 and standard
     deviation omega_d, one per department. omega_d solves n_d omega_d^2 = sum over the department's
     n_d items of (u_i^2 + Var(u_i)), with u_i and its variance taken from the fit at that omega_d, the
     uncertainty of beta_d included. This is the restricted maximum likelihood estimate under Laplace's
     approximation with the information held at the estimate. It is found separately in each fit and is
     never below 0.01. In the unpooled fit each item has its own chain-wide beta_i and no beta_d.
   - **Weak prior.** Every other coefficient, beta_d included, and each beta_i of the unpooled fit, has
     a normal prior with mean 0 and standard deviation 10 on its own log or logit scale. It makes every
     estimate finite. T2.4 names every estimate whose standard error exceeds 5: there the data say
     little.
   - **Covariance.** It is the inverse of the observed information of the penalised log likelihood at
     the estimate, over all coefficients, ln k and logit pi included, with omega_d taken as known. It
     leaves out the uncertainty of omega_d and any dependence between days, so s_i is more likely
     too small than too large. This weighs most where an estimate rests on its department (protocol
     8.2), and most of all where omega_d comes out far below the true spread or at its floor: s_i
     then leaves out most of the item's own difference from its department, and the truncated mass
     of such an SKU is understated with it. No other rule for s_i replaces this one. T2.4 reports
     beside each s_i a standard error clustered by item and price week, with one cluster for each
     such pair over all stores of the fit: the delta method on H^-1 (J + P) H^-1, with H the
     information above, J the sum over clusters of the outer product of their summed scores, taken
     from the log likelihood without the priors, P the priors' precision, and no small-sample
     factor. That one sets nothing (section 5.2, step 1). T2.4 also gives the source counts it would
     have led to, and the paper prints them beside section 5.2's fixed sentence.
   - **Convergence.** A fit has converged when half its squared Newton decrement is below 0.01 nats for
     the whole fit and no omega_d is more than 0.1% from the solution of its equation, judged from its
     last two updates, unless it sits at its floor. The search starts at omega_d = 1. If the equation
     has no solution above 0.01, omega_d is 0.01. The code may be stricter. A fit that does not
     converge stops the run, whichever fit of this section it is. No candidate is dropped from the 24,
     and what is done next is a decision.

## 6. Actions and their limits

Per SKU, every day:

| Action | Space | Meaning | Limit and what happens at it |
|---|---|---|---|
| Price index a^p_i | {0, ..., 7} | p = p_ref_i x M[a^p_i], rounded to the cent, with the grid M = (0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20) (P06). The same index means the same multiplier for every SKU. The rounded price is the one charged and shown (prof-or m12). Rounding is defined below the table | Clipped into [lo_i, hi_i], the grid indices inside the SKU's data-supported range [m_lo, m_hi] (P19, P20). Index 5 (list price) is always allowed. Under the constrained regime (P47), see below. A clip is flagged in `info` and counted |
| Order a^q_i | {0, ..., Q_max}, Q_max = 64 cases (P07) | Order a^q_i x pack_i units | Clipped to floor(max(0, cap_i - IP_i) / pack_i) cases, with IP_i measured after this morning's arrivals. A clip is flagged in `info` and counted |

**Rounding to the cent (D-0138).** A half cent rounds up, computed exactly in integer cents, never by
rounding binary floats. With P_i = 100 p_ref_i and m_j = 100 M[j], both integers (list prices are whole
cents, section 16 item 18), the grid price in cents is floor((P_i m_j + 50) / 100). For example, 0.99
at 0.50 is 0.50, and 2.49 at 0.50 is 1.25. The simulator, the text wrapper and every reference arm
compute it the same way.

**The grid is the same in every world (D-0139).** The loader refuses a world whose grid is not P06's
default, small configurations included. No registered run varies P06 (section 15.2; protocol 13.1),
and the action space's 8 levels already fix its length. So the grid is design knowledge, like Q_max,
and is not an observation field. The wrapper lists each SKU's allowed prices from `list_price`,
`price_range` and this grid. A run that varied P06 would first need the grid as an observation field,
by decision.

**Pricing regime (P47, D-0049).**

- `free` is the default, as above.
- `constrained` also clips the index to at most 5 (list) for every SKU. A non-perishable SKU may
  change its index only on the first day of the M5 week (`calendar.csv` `wday` = 1). On other days it
  is held at yesterday's index.
- Under `constrained`, a perishable SKU may move on any day to any allowed level at or below list:
  further down, back up, or back to list (prof-or m10).
- Whether the constrained regime is run is the protocol's call.

Why these limits:

- **Price bounds come from the data.** Outside the range of relative prices the store actually
  charged, the demand model is an extrapolation. A learner would find whatever profit that
  extrapolation invents, so the allowed range stops where the data stop.
- **The comparison is in hundredths.** With p and P the charged and the reference price in cents, the
  ratio is floor((200 p + P) / (2 P)) hundredths, a half up. So 2.69 against 2.99 is 0.90, a ten-point
  markdown. A grid level M is allowed if m_lo <= M <= m_hi in whole hundredths. For a level below list,
  that means the department charged M or less on at least 1% of its days (P21). A level just outside is
  not allowed for being close: at m_lo = 0.91, 0.90 is out. Every SKU of a department has the same
  range. T2.4 reports how many items lie at or beyond each bound. For each allowed level other than
  list, T2.4 also gives the share of the item-store-days at or beyond it that belong to lasting changes
  (section 5.1). This changes no level.
- **The range is never widened.** T2.4 reports the allowed levels by department, and the number of
  perishable SKUs with no level below list. If they are more than half of the perishable SKUs, the lead
  files a question for Hari before G2.
- **The capacity bound is on inventory position, not on-hand.**
  - If IP after an order is at most cap, on-hand can never exceed cap later, because nothing enters
    on-hand except what IP already counted.
  - So no delivery is ever refused and no stock is ever destroyed for lack of room.
  - This is stricter than a shelf limit (section 17).
- **Q_max is the size of the action space, and it bounds capacity.** It is fixed across worlds so that
  one policy fits every world; the binding limit on an order is the capacity. Section 8, step 6 keeps
  cap_i at or below Q_max x pack_i, so Q_max never binds before the capacity, in any world and for any
  seed (D-0361).
- **Selling below unit cost is allowed** (clearance).

**Validity (owned here, D-0043).**

- An action outside the action space is a programming error, and `step` raises. Examples: a negative
  order, a price index of 8.
- Everything inside the space is valid and is clipped as above. The same rule applies to every arm.
- Protocol 9.4 handles the call-level events around language-model replies.
- How a language-model reply becomes an action, including the per-SKU fallback, is in section 14.2
  (D-0034).

## 7. Costs, reward and score

All costs use true values (section 12).

| Cost | Formula | Charged |
|---|---|---|
| Purchase (cash) | c_i per unit received. c_i is the book cost of section 5.2, shifted in the cost family | On arrival (step 1) |
| Cost of goods sold | c_i per unit sold | In the reward, at sale |
| Spoilage | c_i per unit written off | In the reward, at write-off (step 8) |
| Disposal | d x c_i per unit written off; d = 0 by default (P45) | At write-off |
| Holding | h_i = r x c_i / 365 per unit per day (P31) | On end-of-day on-hand (step 9) |
| Order fee | K per SKU order line with a positive order after clipping (P32) | When ordered (step 4) |
| Lost-sale penalty | pi_L x p_ref_i per lost unit; pi_L = 0 by default (P44) | In the reward only; not cash |
| Terminal stock value | Stock left at the end is worth v_T x c_i per unit; v_T = 1 by default (P46) | On the last day, in the reward only |

**Reward** (D-0046): the day's profit, with stock valued at cost.

```
r_t = sum_i [ (p_{i,t} - c_i) s_{i,t} - (1 + d) c_i z_{i,t} - h_i I_{i,t}^end - K 1(q_{i,t} > 0) - pi_L p_ref_i l_{i,t} ]
      and on day T-1 also  - (1 - v_T) sum_i c_i I_{i,T}
```

Here s is sales, z units written off, I^end end-of-day on-hand, q the order after clipping, and l lost
units. With the defaults (d = 0, pi_L = 0, v_T = 1), this is round 1's reward exactly.

**Cash**, tracked but not observed:

```
cash_{t+1} = cash_t + sum_i [ p s - c_i arrivals - h_i I^end - K 1(q > 0) - d c_i z ],   cash_0 = 0
```

**Score and identities.** J = sum_t r_t. By conservation of units the two accountings agree exactly:

```
J = (cash_T - cash_0) + sum_i c_i (I_{i,T} - I_{i,0}) - lost_sales_penalty - terminal_adjustment
```

where I_{i,0} is on-hand before day-0 arrivals and I_{i,T} is on-hand at the end of day T-1.

- At the defaults, the last two terms are 0.
- Stock left at the end is worth its cost.
- Orders still in the pipeline are neither paid for nor counted.
- Two gaps remain (L12; probed by T2.9). A unit that would spoil after day T-1 is still valued at
  cost. An order that would arrive after day T-1 pays its fee and brings nothing.

**Revenue ceiling** (tests check it): daily revenue is at most sum_i p_{i,hi_i} x cap_i, where
p_{i,hi_i} is section 6's rounded grid price at index hi_i. Rounding can add up to half a cent to
p_ref_i x M[hi_i] (D-0138).

The normaliser is the protocol's (section 5.4: the model-oracle, with hindsight as fallback). Its
metrics read the episode record, whose fields are defined in section 14.3.

### 7.1 What the costs imply (arithmetic on assumed values, not results)

**Critical ratios.** For a lost-sales base-stock policy reviewed daily, the critical ratio is
underage / (underage + overage).

- The underage is what a lost sale costs: (g + pi_L) p_ref, which is g p_ref at the default
  pi_L = 0 (P44).
- For a non-perishable unit, the overage of carrying one more unit for a day is h = r (1-g) p_ref /
  365, so CR = (g + pi_L) / (g + pi_L + r (1-g) / 365). At pi_L = 0:

  | g \ r | 0.10 | 0.25 | 0.40 |
  |---|---|---|---|
  | 0.15 | 0.9985 | 0.9961 | 0.9938 |
  | 0.25 | 0.9992 | 0.9980 | 0.9967 |
  | 0.35 | 0.9995 | 0.9987 | 0.9980 |

- For a perishable with a true shelf life of 1 day (the newsvendor), the overage is the whole cost
  plus disposal, (1 + d)(1 - g) p_ref. So CR = (g + pi_L) / (g + pi_L + (1 - g)(1 + d)) (corrected
  in round 3, prof-or m8):
  - at the defaults (d = 0, pi_L = 0) it is g, which is 0.25 to 0.45 across the perishable band;
  - at g = 0.45, d = 0.10 and pi_L = 0 it is 0.45 / 1.055 = 0.427;
  - edge-inelastic and wrong-sign perishables sit at g = 0.45 (section 5.2, M-L1 ii).
- For shelf lives of 2 days or more, CR lies between that value and the non-perishable one. Where it
  falls depends on how many days of demand a case and the base-stock level cover, so it needs the
  simulator and the calibrated demand.

**What this means.**

- Non-perishable SKUs carry almost no inventory signal from holding cost: every sensible policy holds
  a high service level. This is realistic for shelf-stable grocery.
- At P37's defaults, non-perishables are 40% of the Foods SKUs. The inventory side of the ranking
  therefore rests on three things:
  - the perishables;
  - the slow movers, through case packs and the order fee;
  - capacity.
- This is stated in the paper.

**Capacity.** How often capacity binds under a base-stock policy at these ratios needs runs.

- T2.8 reports it on train worlds, before G2, for its simple base-stock policy at the newsvendor ratio
  (protocol 4.2: no arm is scored on dev worlds before attempt 0).
- If capacity binds on more than 5% of SKU-days, D_cap (P39) is revisited by decision before G2.

**Case packs and shelf life (D-0048).** Take deterministic demand mu a day, true shelf life S, a case
of n units, and cases ordered one at a time.

- If n > mu S, at least a share 1 - mu S / n of each case spoils at list price. Examples:

  | mu | S | n | Share that spoils |
  |---|---|---|---|
  | 0.5 | 5 | 4 | 37.5% |
  | 0.3 | 3 | 4 | 77.5% |
  | 2.0 | 5 | 4 | 0 |

- Such a SKU can be stocked at a profit at list price only if min(1, mu S / n) > 1 - g. Below that,
  only markdowns or not stocking it help.
- T2.5a reports the share of perishable SKUs that fail this test (section 15.3, P42), split by the
  shelf-life assignment and by pack_min as protocol 10.10 says (D-0115).

## 8. Prehistory and initial state

A store does not open empty on day 0, and its manager knows its recent history. Both come from a
W-day prehistory (P03): days -W..-1, the calendar dates just before the window. Everything uses true
values (D-0032).

1. **Shocks.** Draw U for days -W..T-1 (section 13).
2. **Prehistory demand.** D_{i,d} at list price (multiplier 1.00), from the shock for day d.
3. **Prehistory sales equal prehistory demand.** The store is assumed to have been in stock, at list
   price, with no write-offs, throughout the prehistory (L11).
4. **On-hand at day 0, before arrivals.**
   - Cohorts received on days -1..-J, where J = min(J_init, S_i - 1) for perishables and J = J_init
     otherwise (P41).
   - The cohort received on day -j holds pack_i x ceil(D_{i,-j} / pack_i) units and has age j.
5. **Pipeline at day 0.**
   - One order for each of days -1..-L_i (true lead time).
   - The order of day -k holds pack_i x ceil(D_{i,-k} / pack_i) units.
   - The order of day -L_i arrives in step 1 of day 0.
   - W >= 11 covers the longest true lead time.
   - **The opening position is at most Q_max cases** (P07, D-0361). Take the receipts of step 4 from age
     J down to age 1, then the orders of this step from day -L_i to day -1, which is the order in which
     they reach the shelf. Each keeps its whole cases up to what is left of Q_max cases after those
     before it, and the rest is dropped. A SKU whose steps 4 and 5 give at most Q_max cases is
     unchanged. For a faster SKU the most recent orders are cut, as in a store that never holds more
     than Q_max cases on hand and on order.
6. **Capacity.** cap_i = min( Q_max x pack_i, max( n_min x pack_i, ceil(D_cap x mean of
   D_{i,-W..-1}), initial IP_i ) ) (P07, P39, P40), with initial IP_i read after step 5's cut. It is
   computed from the prehistory, which the agent sees, so it reveals nothing the history does not.
   - **Why the outer bound** (D-0361). One order holds at most Q_max cases. With it, every order that
     capacity allows fits in the action space, for every world and seed. So no world or seed is refused
     or skipped because of Q_max, and no arm's order is cut by it unseen.
   - The opening position is never above cap_i, by step 5.
7. **Histories.** The observation's histories (H days, P04) are filled from days -H..-1: sales as
   drawn, price multiplier 1.00, sold-out 0, write-offs 0.
8. **Cash** is 0.

The day-0 stock is J days of receipts, while the prehistory's flows say sales equalled demand. The two
are not a consistent stock-flow history (prof-or m2). This is a warm start, and it matters only in the
first days (L11).

## 9. Termination

- Episodes last T days (P02; protocol section 2 uses 180). After day T-1, `truncated = True`. It is a
  time limit, not a terminal state: the store goes on, and learners may bootstrap from the last
  state.
- **The final observation** o_T, returned by the step of day T-1, is the morning of day T, built like
  every o_t (D-0142). It shows the stock aged overnight, then day T's arrivals (section 3, step 1) as
  age-0 units, and the pipeline after them. Its histories run through day T-1, and its calendar starts
  at day T, so the world's calendar covers days 0 to T+F-1.
  - Day T's arrivals are not paid for and not recorded. They are outside the record's `arrivals`,
    outside cash, and outside I_T, which stays the stock at the end of day T-1 (section 7: orders still
    in the pipeline are neither paid for nor counted).
  - A learner that bootstraps from o_T therefore reads an observation of the same form as every
    other.
- `terminated` is never True. There is no cash floor (D-0033, adopted by protocol 5.3 and D-0059).
- **If a cash floor were adopted** after the freeze (a protocol amendment):
  - initial cash C_0 and floor C_floor become ASSUMPTION parameters with ranges;
  - cash enters the observation and the text wrapper;
  - the episode is terminated when end-of-day cash falls below C_floor.

  Observing cash makes the true unit cost inferable, which removes the cost family's invisibility
  (section 11).

## 10. Observation (what a manager knows that morning)

A Gymnasium `Dict`. Shapes are fixed for every world (section 4) so that one policy fits all of
them. N = 50, H = 28 and F = 14 by default (P01, P04, P05).

**SKU positions are fixed across worlds** (D-0047). Position i is the same item in every world:
protocol 3.4's item list, in its hash order. The text wrapper labels the positions S01 to S50. No M5
`item_id` appears.

**Store-level fields**

| Field | Shape | Content |
|---|---|---|
| `weekday` | 7 | One-hot of today's weekday |
| `day_of_year` | 1 | Today's day of the year, 1 to 366; 1 January is 1 (D-0135). Present whatever K_s is |
| `season` | 2 K_s | sin and cos of 2 pi k doy / 365.25 for k = 1..K_s, today, with doy = `day_of_year`. Empty if K_s = 0 (D-0051). It is a function of `day_of_year`, so K_s changes the features, not what the observation tells |
| `cal_events` | F x E_cat | For today and the next F-1 days, the event indicators the demand model uses, at the model's granularity (event name or event type, as T2.4 chooses; E_cat categories). **The columns have fixed names in a fixed order, the same in every world** (D-0143), as SKU positions are (D-0047). They are every event name, or every event type, of the M5 calendar, whichever T2.4 selects. The event columns stand in ascending order of name, by character code, each followed by its run-up column if E = 3. A run-up column is named by the name of its event column, a space and the word run-up. The list covers the whole calendar file, and it is the same for every world. E_cat counts all columns. The array carries positions only; the text prints the names (section 14.2). The text wrapper prints a run-up column under its own name. A run-up column at the end of the lookahead can show that an event falls up to three days beyond it; every arm that reads the calendar sees the same columns. T2.6 checks that the calendar reaches F + 3 days beyond the last day of the data. If it does not, no world is written and what is done is a decision |
| `cal_snap` | F | For today and the next F-1 days, whether SNAP purchases are allowed in this store's state |
| `order_fee` | 1 | Book order fee per order line |
| `holding_rate` | 1 | Book annual holding rate |
| `disposal_rate` | 1 | Book disposal cost per written-off unit, as a share of unit cost (P45). 0 in every world except an S9 variant (section 12.1) |
| `pricing_regime` | 1 | 0 free, 1 constrained (P47) |

The calendar and the date are public knowledge. A manager knows next week's holidays and the SNAP
schedule. Their effects on demand are hidden.

**Per-SKU fields** (each N x ...)

| Field | Shape | Content |
|---|---|---|
| `category` | N x n_dept | One-hot department (`dept_id`) |
| `list_price` | N | p_ref_i, book |
| `unit_cost` | N | Book unit cost (section 5.2) |
| `case_pack` | N | pack_i |
| `lead_time` | N | Book lead time, days |
| `shelf_life` | N | Book shelf life, days; 0 means non-perishable |
| `price_range` | N x 2 | lo_i and hi_i, the allowed grid indices |
| `capacity` | N | cap_i, units of inventory position |
| `on_hand` | N x A | Units by age, as in section 4. Age-0 units arrived this morning |
| `pipeline` | N x P | Units by days since ordered, not yet arrived |
| `sales_hist` | N x H | Units sold on each of the last H days |
| `price_hist` | N x H | Price multiplier charged on each of the last H days |
| `soldout_hist` | N x H | 1 if every sellable unit was sold that day, that is, if sales equalled the sellable on-hand. That includes days when demand exactly equalled stock, so demand was at least the sales. It also includes days that opened with no sellable stock after arrivals: sales were 0 and say nothing about demand (D-0100) |
| `spoiled_hist` | N x H | Units written off at the end of each of the last H days |

The sold-out flag is the censoring indicator a manager sees: the shelf was empty at closing. It says
that demand was at least the sales, not by how much. The protocol's `stockout_sku_days` (5.1) instead
counts SKU-days with lost units, which needs true demand, so the two can differ on days when demand
equalled stock exactly, including a day with no stock and no demand.

## 11. What the agent cannot see

**What "cannot see" covers** (protocol 16.3, N1). This section is about what the environment, the
arm view and the text wrapper emit during an episode.

- It does not cover what an arm's designer knows from this document. That includes the form of the
  demand model (5.1), the Lerner rule (5.2) and the mechanics (sections 3 and 6).
- Protocol 4.8 lets every arm's designer use that knowledge and build it into the arm. That means
  code for `heuristic` and `pto`, and prompts for the language-model arms, which state the form
  without coefficients.
- The same rule forbids any world's true parameter values and anything about test or shift worlds
  (protocol 4.8 and L3).
- The wrapper's own rules text stays as section 14.2 limits it.

None of the following is an observation field, appears in the text wrapper, or is returned in `info`
during an episode:

1. **Demand**, today's or any past day's, and therefore lost sales. Only sales and the sold-out flag.
2. **The future**: future demand, future shocks, future prices other than its own choices. The only
   future information is the public calendar for F days.
3. **True demand parameters**: alpha, beta, tau, the seasonal, weekday, event and SNAP effects,
   dispersion k, zero share pi, the world's draw ratio, and each SKU's elasticity source
   (section 5.2), as values. The model's form and the family T2.4 chooses are in this document, so
   an arm's designer may know them (see "What cannot see covers" above). The environment and the
   wrapper never emit them.
4. **True values of every parameter, and every RQ3 shift factor** (P50 to P54): the elasticity scale,
   the demand-level shift, the lead-time shift, the shelf-life divisor and the unit-cost shift. The
   observation carries book values, which the shifts never move (D-0032).
5. **Identity**:
   - no world, store, state, window or M5 item identifier as a field;
   - no day index, episode length or days remaining as a field (D-0046).

   Two kinds of identity can still be read off, and both are stated plainly:

   - **The item.** SKU positions are stable across worlds (D-0047), so the agent knows which item is
     which. That is chain knowledge, open to every arm alike.
   - **The date, and with it the year** (corrected in round 3, prof-or M-b; D-0053). The weekday
     together with the day of year fixes the date. The day of year is the field `day_of_year`
     (section 10; D-0135), which the wrapper prints as "day <doy>", whatever K_s is. In 2011
     to 2016 the date also fixes the year, since 1 January falls on a different weekday in each.
     - A manager knows the date, so it is not hidden.
     - The consequence: train windows are fixed 180-day blocks (protocol 3.3), so on train worlds a
       learner can infer the day index and the days remaining.
     - The end-game such knowledge could earn comes from the two gaps of L12. T2.9 measures its size
       for scripted policies, which is no upper limit.
     - It is audited, not hidden. T3.9 compares each trained arm's actions on train-window end dates
       with its actions elsewhere (section 16, item 21).
6. **Money**: cash, the reward, daily profit at true cost, and the reward's cost terms. Revenue at the
   agent's own prices can be computed from the observation; cost at true values cannot.
7. **The split**: whether the world is train, dev, test or shift. Test, shift and variant worlds are
   loaded only by official runs that declare that family (section 14.7), and no field marks them as
   such.

   The observable date does reveal one thing (item 5; protocol 11.2). Test windows lie later than
   every train and dev date, so an arm can tell that a world's window is later. "Not marked" holds
   only for explicit markers.
8. **The episode record and the privileged channels** (sections 14.3 to 14.5).

**One parameter can be read off the observation, by design (D-0093).** The book unit cost is set by
the Lerner rule, so b_hat_i = p_ref_i / (p_ref_i - c_i), to within the cent rounding of c_i. A policy
can therefore read b_hat_i, which a real pricing team would also know:

- for a `data` or `weak` SKU, the chain's point estimate;
- for an edge or wrong-sign SKU, the band edge that stands in for it.

**Corrected in round 4 (prof-or M-E1 ii).** Round 3 said an arm cannot read which source a SKU has.
In effect it can.

- An edge SKU's b_hat equals a band edge (1/g_hi or 1/g_lo) to within rounding, and the band is
  designer knowledge (protocol 4.8).
- An arm can therefore pick out the edge SKUs. Since r = 1 for them, it then knows their true
  elasticity at nominal values exactly.
- It cannot read a drawn SKU's draw r, any true elasticity under a shift, or whether a drawn SKU is
  `data` or `weak`.
- Section 5.2 ("What r = 1 means") and L26 state the consequences.

**How a shift can still become visible.** A shifted world is a different store, not a relabelled
one (D-0032). Its consequences reach the agent only through channels a manager would also see:

| Shift family | Field at day 0? | Visible through | When |
|---|---|---|---|
| Unit cost | No | Nothing. Cost enters only the reward and cash, neither observed | Never, by construction. Test: observations identical to the base world's for any actions |
| Elasticity scale | No | Sales at prices other than list. The prehistory is at list price, where elasticity has no effect | Only after the agent moves a price away from list. Test: identical observations while every price is at list |
| Demand level | No | Sales history from the prehistory on, and the stock and capacity computed from it (section 8) | At day 0 |
| Lead time | No | `pipeline`: an order placed L_book or more days ago that has not arrived | At day 0 |
| Shelf life, shorter (f_S > 1) | No | `spoiled_hist`, at the first write-off the book shelf life would not have produced; `on_hand` holds no unit older than S_true - 1 | At the first unit that reaches its true last day unsold, which can be within the first S_true days. If every cohort sells out before then, the shorter life neither shows nor costs anything. At day 0 only if S_true <= J_init (= 3) |
| Shelf life, longer (f_S < 1) | No | `on_hand`: a unit older than S_book - 1 still on hand; no write-off at the book date | Only once a cohort outlives its book shelf life, at the earliest day S_book - J_init. Never at day 0 |

**The protocol's three reporting groups** (protocol 8.3) follow from these rows:

| Group | Family-directions | Why |
|---|---|---|
| Visible at day 0, in the store's history | 3: demand level down and up; lead time up | |
| Visible during the episode, from the store's own records | 2: shelf life shorter and longer | The prehistory has no write-offs and day-0 stock is at most J_init = 3 days old (section 8, L11), so shelf life is mostly not visible at day 0 |
| Visible only through the arm's own price moves, or never | 4: elasticity down and up; unit cost down and up | |

**Two precisions for the middle group.**

- A shorter shelf life shows only when some unit reaches its true last day unsold. That happens
  within days for any SKU whose stock does not sell out first, whatever the arm does. Where it never
  happens, the shift has no effect either.
- A longer shelf life shows only if a cohort outlives its book life, which needs the arm, or slow
  sales, to hold stock that long.

**The cost family, named for what it is.** Prof-or's m4: the cost family models books that
understate (s_c > 0) or overstate (s_c < 0) the true unit cost, with no invoice that ever corrects
them. It is not a market price change, which a manager would see on the invoices. The paper should
name it so.

## 12. Book values, true values and shift mechanics

Book values are observed. True values drive sections 3, 5, 7 and 8. Outside shift worlds they are
equal.

- In a shift world exactly one family moves, for every SKU, from the first prehistory day on
  (D-0032 option (c), adopted by protocol 8.3).
- **A shift factor may apply to any base world** (D-0082).
  - A shifted test world is a **shift world**, sealed with the test worlds (protocol 3.5), and loads
    as section 14.7 says.
  - A shifted train or dev world keeps its base world's family. Protocol 8.8's `ppo-ref` trains on
    shifted train worlds, and any check the protocol registers on shifted dev worlds uses those.
  - Its factor is recorded in the world configuration and the episode record.
  - Which runs may use shifted train or dev worlds is the protocol's to state. The integrity-auditor
    can find every such run from the recorded factor.
- **The levels and the grid are the protocol's**: section 8.1 gives the levels, and section 8.2 the
  widen-only extension rule (D-0043; D-0063, which superseded D-0055 and D-0039). This spec gives
  only how each factor acts:

| Factor | True value | Book value | Bounds that hold at every protocol level |
|---|---|---|---|
| Elasticity scale s_b (P50) | beta_i^true = s_b x beta_i (beta_i as in section 5.2, step 4) | Not observed in any world | |beta| in [0.51, 28.8] at P30's defaults, [0.42, 43.3] at the ends of its range; price effect capped at Lambda_max (section 5.2) |
| Demand-level shift s_D (P51) | lambda_true = lambda x (1 + s_D) | Not observed in any world | 1 + s_D > 0 |
| Lead-time shift d_L (P52) | L_i^true = L_i^book + d_L | L_i^book | L^true >= 1 always. At most 7 days in any world built at the G1 values (1 + 6), within the pipeline shape's design bound of 11 days (section 4) |
| Shelf-life divisor f_S (P53) | S_i^true = max(1, floor(S_i^book / f_S + 0.5)) for perishables; non-perishables unchanged. f_S > 1 shortens, f_S < 1 lengthens | S_i^book | S^true at most 60 days, within the age shape (section 4) |
| Unit-cost shift s_c (P54) | c_i^true = (1 + s_c) c_i^book; holding cost follows c^true | c_i^book | c^true > 0 |

Pack sizes, capacity rules, prices and the calendar are never shifted. The initial stock and capacity
are computed from the shifted prehistory, as section 8 does for every world.

The protocol's spread rule (3.5) keeps train-world variation of elasticity and demand level inside
the innermost shift level. Without it, the transfer study would measure interpolation, not transfer.

### 12.1 Variant worlds: book and true moved together (protocol 16.3, N2; D-0061)

A sealed world configuration may set one operating parameter of section 15.3 to a value inside that
parameter's stated range. Protocol S9 uses this for P31, P32, P42 and P45 at their upper range ends
(for P42, its perishable value). S8's constrained-regime worlds set P47 and are no variant worlds: their
family is test (protocol 7.5).

- **Book and true both take the value.** The world is a different store, not a store with
  misspecified books, so it hides nothing that the base world does not hide. This is what separates
  a variant from a shift (section 12), where only the true value moves.
- **The ordinary rules carry the consequences.**
  - A different P42 changes case packs, and through them the capacity and the day-0 stock
    (section 8).
  - P31, P32 and P45 appear in the observation as the book values `holding_rate`, `order_fee` and
    `disposal_rate`.
- **What the loader refuses:**
  - a value outside the parameter's range;
  - more than one variant in a world;
  - a variant combined with a shift factor, unless a decision allows it;
  - a variant that exceeds the shapes of section 4. None of S9's four can do so.
- **Recording.** The world configuration and the episode record carry the variant as (parameter ID,
  value). Protocol 5.1 records it as the field `variant`, beside `shift_family`.
- **Sealing.** Variant worlds built on test worlds are sealed with the shift worlds before G2. They load
  only in official runs declared `--worlds shift` (section 14.7; protocol S9).

## 13. Randomness, seeds and determinism

- **Per world.**
  - The parameter draw is fixed once by the world generator from the world key (protocol 3.5).
  - **The world key** is the integer value of the first 12 hexadecimal digits of `h(world, r|x)`
    (protocol 3.1). `x` is the `store_id`, the window's first day counted from day 1 of the data,
    and the number of the draw in that store-window (1, or 1 and 2 for test worlds), joined by
    vertical bars. `r` is the secret part. T2.6 checks that the keys of all worlds whose
    `base_world_id` is null differ.
  - **The secret part** `r` is 64 hexadecimal digits, the same for every world. If the key were a
    public rule alone, code that knows the rule could try every key against the sales history of day
    0 and then know every later shock.
    - *The draw.* run-operator draws it once, in a registered run of a committed script, after Hari
      has approved this rule and before T2.4's first run that reads M5 sales or prices. The script
      makes it with one call of `secrets.token_hex(32)`, writes it, with no line break, as the only
      content of the file `world-secret.txt` in the run's `blobs/` folder, and prints only the
      file's SHA-256. It refuses to run if any run's `blobs/` folder already holds a file of that
      name, unless its command names Hari's decision for a new draw. A decision records the hash,
      and the ledger with it is pushed before T2.4 starts.
    - *Who reads it.* Only the generator, apart from programs that only hash it. The generator takes
      the file whose hash the latest such decision records, and refuses any other. No person or
      agent opens it or prints it before protocol 3.5 (L3) allows it. It is published then, so that
      a reader can check the hash and every key. The paper gives the number of runs of the script,
      failed ones included.
    - *If it is lost or seen.* Before the first complete set of worlds exists, Hari decides on one
      new draw, and the paper prints both hashes. Later none is drawn. If it is lost then, a later
      writing takes each key from the frozen world files, by decision, and the paper says that the
      keys cannot be recomputed. If somebody has seen it too early, that is a deviation (protocol
      12).
  - **The world ID** is `x` with hyphens in place of the vertical bars. A shifted, variant or
    constrained-regime world adds a suffix that begins with a full stop. Every rule that hashes or
    orders worlds by ID (protocol 6, 7.2, 8.10, 9.5, 9.7) uses the base world's ID, and orders IDs as
    strings, by character code. The file's name is the ID with `.json`, and the generator and T2.12
    check that the name, the ID inside and the hash in the index agree.
  - **Writing the worlds again.** If a decision before G2 changes any value that a world file holds,
    T2.6 writes every world again with the same secret part and so the same keys, and every run that
    read the old files is made again. Protocol 3.5 says who approves it.
  - **A stream name** enters `SeedSequence` as the integer value of its ASCII bytes, most significant
    byte first. The entropy is `[key, params]` for the parameter draw and `[key, seed, demand]` for the
    shocks.
  - The draw's standard normals come from `numpy.random.SeedSequence` on (world key, stream "params"), in
    this order (prof-or m17):
    1. one z_d per department, in ascending `dept_id`;
    2. one e_i per SKU in position order (protocol 3.4's hash order), drawn for every SKU,
       including edge SKUs, whose draw is then unused. A change of a SKU's source therefore never
       shifts another SKU's draw;
    3. one level score per department, in ascending `dept_id` (unused, section 5.2 step 5);
    4. one per item-store, in SKU position order.

    Section 5.2's single inverse-CDF step maps them. A world has one store, so item 3 gives one score
    per department. The departments are those of the 50 items. With D departments and N SKUs, the
    numbers are one call of `standard_normal(2 (D + N))` of
    `numpy.random.default_rng(SeedSequence([key, params]))`, whose bit generator is PCG64, cut in this
    order. T2.6 records the NumPy version. If a later version gives other numbers, the frozen world
    files hold.
  - **Shifted, variant and constrained-regime worlds use their base world's key** for both the
    "params" and the "demand" streams. That covers shift worlds on test bases, and shifted train and
    dev worlds (section 12). Their parameter draws and shocks are therefore the base world's, and only
    the named factor or the pricing regime differs (protocol 8.3, 8.8, S8, S9). Small configurations
    (section 14.6) use their own keys and never touch a sealed world's streams.
  - The draw always terminates and needs no redraw.
  - SKU positions are fixed across all worlds (D-0047).
- **Per episode.** The episode is set by the world key and seed. It gets one uniform U_{d,i} for
  every day d in -W..T-1 and SKU i:
  - drawn from `numpy.random.SeedSequence` on (world key, seed, stream "demand"), at reset;
  - the array shape is fixed, so U_{d,i} is indexed by (world, seed, day, SKU) and depends on
    nothing the agent does.
- **No other randomness.** Lead times and shelf lives are deterministic, and so are the picking
  split (section 3, step 6) and the pricing regime.
- **Determinism.** The same world, seed and action sequence give a bit-identical trajectory
  (compared by a hash of the episode record), in float64 on CPU.
- **Logging.** For registered runs the seed comes from `HARNESS_SEED`, and it is logged in the
  episode record.

## 14. Interfaces

### 14.1 Gymnasium

- `reset(seed=..., options={"world": <world config>})` returns `(obs, info)`. `step(action)` returns
  `(obs, reward, terminated, truncated, info)`.
- Action space: `Dict(price=MultiDiscrete([8]*N), order=MultiDiscrete([Q_max+1]*N))`.
- `info` holds only `price_clipped` and `order_clipped` (N booleans each). Nothing hidden.
- It passes `gymnasium.utils.env_checker.check_env`.
- It is vectorised over SKUs in NumPy. Throughput in store-days per second (the protocol's budget
  unit, 4.3) is measured by a registered smoke run (T2.3).

### 14.2 Text wrapper (built in T2.7)

The wrapper renders the observation as text and parses replies into actions.

- **Same information.** The rendered text carries every field of section 10 and nothing else.
  - Values are exact: units as integers, prices to the cent, the allowed prices listed explicitly.
  - Age and pipeline bins are printed only where non-zero; zero bins carry no information.
  - A parity test parses the text back and compares it with the array observation, field by field.
  - How the text reaches the model is the protocol's context policy (9.3): all of it in one message
    per day, with no read tools.
- **Field-level mapping** (T2.7 documents it value by value and tests it):

  | Array field | Text |
  |---|---|
  | `weekday`, `day_of_year`, `season` | "Today is <weekday>, day <doy> of the year.", with doy = `day_of_year`. The seasonal regressors follow from the day of year |
  | `cal_events`, `cal_snap` | A calendar for today and the next F-1 days, by weekday and offset, with the same event categories as the array, and SNAP days. Each event is printed by its name from section 10's fixed list (D-0143), and its run-up column by the run-up's own name there. The wrapper takes the list as a fixed input, the same for every world and never read from the world, so the text carries no world information the array lacks. A configuration with no list (the small configurations of 14.6) prints E1 to E_cat |
  | `order_fee`, `holding_rate`, `disposal_rate`, `pricing_regime` | Store terms, stated once per message |
  | `category`, `list_price`, `unit_cost`, `case_pack`, `lead_time`, `shelf_life`, `capacity` | A per-SKU line under its stable label (S01..S50) and department |
  | `price_range` | The allowed prices for the SKU, in currency and as multipliers, from P06's grid, the same in every world (section 6; D-0139) |
  | `on_hand`, `pipeline` | Units by age, and units on order by days since ordered |
  | `sales_hist`, `price_hist`, `soldout_hist`, `spoiled_hist` | Daily rows for the last H days |

- **The rules text** may describe the mechanics of sections 3 and 6:
  - what lead times, case packs, FIFO spoilage, lost sales, the price grid, clipping and the pricing
    regime mean;
  - that the sold-out flag is also 1 when demand exactly equalled stock (prof-or m5), and on a day
    that opened with no sellable stock (D-0100).

  It states no parameter value (the observation carries the book values), no true parameter, no
  demand-model coefficient, no episode length and no store or M5 item identity.

  These limits bind the wrapper's text only. What an arm's own prompt may add is protocol 4.8's: the
  demand model's form, without coefficients, as every arm's designer may know it (section 11,
  N1).
- **Reply to action (D-0034).** A reply gives, per SKU, a price and an order in whole cases.
  - **Form** (D-0180, D-0184, D-0185, D-0190). One JSON object, alone or inside one Markdown code fence:
    `{"skus": {"S01": {"price": ..., "order": ...}, ...}, "notes": "..."}`.
    - *The fence* is a line of three backticks, with any info string that holds no backtick, or none;
      then the object; then a line of three backticks. A line ends in LF, CR LF or CR. Spaces and tabs
      before either fence line, and blank space around the whole, are ignored. A tilde fence, a longer
      run of backticks, an unclosed fence, a fence closed on the object's last line and text outside
      the fence are not this form.
    - *A number* is a JSON number of any length, or a string that holds a decimal numeral: an optional
      minus, digits, and at most one point with digits on both sides. Blank space around the numeral
      inside the string is ignored. It is read exactly and never
      rounded. A string in exponent
      form is unusable; a JSON number in exponent form is a number. A bare `NaN`, `Infinity` or
      `-Infinity`, which is not JSON, does not spoil the reply: only the field that holds it is unusable.
    - *A reply that cannot be parsed as a whole* is one that is not such an object, has no `skus`
      object, or repeats a key in any object, ignored ones included. Every SKU then gets the fallback
      below, and protocol 9.4 counts the day as `fallback_days_parse`.
    - *Ignored:* labels outside S01 to S<N>, and other keys. `notes` is used if it is a string and is
      empty otherwise. Half of a surrogate pair in it becomes "?", since UTF-8 cannot hold it (D-0244).
  - **Price.** It must match one of the eight grid prices for that SKU to the cent. The parser maps
    it to its grid index. A grid price outside the SKU's allowed range is passed on and clipped like
    any action (section 6). A price that is not a grid price makes the field unusable. At a list price
    of 0.09 or less, neighbouring levels can share a price to the cent. The parser then takes the
    level nearest list (5). The price charged is the same either way (D-0180).
  - **Order.** It must be a whole, non-negative number of cases. An order above Q_max is set to Q_max
    and then clipped like any other. The set-down is not a clip: the runner counts it as protocol
    5.1's `order_qmax_setdowns`, and only section 6's clips count as `order_clips` (D-0178). It is
    counted also where the same SKU's price was unusable, so that the SKU falls back (D-0184). Anything
    else makes the field unusable.
  - **A SKU with an unusable or missing field** gets "keep yesterday's price index, order 0 cases".
    On day 0, yesterday's index is list (5), the prehistory's price.
  - Every fallback, every clip and every set-down is counted. `price_clips` and `order_clips` are
    section 6's clips as the view flags them, the same for every arm (D-0178). Protocol 9.4 adds the
    call-level events (transport errors, unparseable replies, refusals) and the whole-day fallback.
- **Tokens.** Tokens per simulated day are reported (T2.7). The wrapper's count (D-0179) is the larger
  of two numbers: the pieces into which cl100k_base's pre-tokenizer pattern splits the text, with
  letters and digits as ASCII classes, and the UTF-8 bytes divided by 4, rounded up. It is the same for
  every model and calls no API. Protocol 9.3's cap on the notes uses it. A model's own token counts
  come from its call log, never from this count.
- **End-of-episode summary (D-0149).** After an episode is truncated, the wrapper renders a summary
  of it. Protocol 9.7 says who receives it and when: only the practice arm's reflection call, never at
  evaluation.
  - **Source.** Every value comes from what passed through the arm view in that episode: the
    observations o_0 to o_T, the `info` returned and the actions the wrapper sent, at the book values
    the observations carry. Nothing comes from the reward, the episode record, a privileged channel
    or the world configuration. So the summary holds nothing the arm was not shown during the
    episode. Revenue at its own prices and costs at book values can be computed from the observation
    (section 11, item 6).
  - **No day count.** Money and units are means per day over days 0 to T-1. The summary states no
    number of days, no date, day of year or weekday, and no world, store, window or split identity
    (section 11, item 5; protocol 4.7, 9.2). SKUs carry their labels S01 to S50.
  - **Fields**, in this order. Day t's sales s, write-offs z and charged multiplier are the last
    column of `sales_hist`, `spoiled_hist` and `price_hist` in o_{t+1}. c_i is the book `unit_cost`.

    | Field | Mean per day of | Printed |
    |---|---|---|
    | `revenue` | sum_i p_{i,t} s_{i,t}, with p the charged multiplier's grid price, rounded as section 6 rounds it | to the cent |
    | `cogs` | sum_i c_i s_{i,t} | to the cent |
    | `writeoff_cost` | sum_i (1 + d) c_i z_{i,t}, with d the book `disposal_rate` | to the cent |
    | `holding_cost` | sum_i h_i I_{i,t}^end, with h_i = `holding_rate` x c_i / 365 and I^end the units of age 1 or more in o_{t+1}'s `on_hand` | to the cent |
    | `order_fees` | the book `order_fee` times the SKU lines whose order after clipping is positive. That order is min(sent, floor(max(0, cap_i - IP_i) / pack_i)) cases, with IP_i from o_t's `on_hand` and `pipeline` (section 6) | to the cent |
    | `profit` | `revenue` - `cogs` - `writeoff_cost` - `holding_cost` - `order_fees` | to the cent |
    | per SKU: `units_sold`, `units_written_off` | s_{i,t} and z_{i,t} | one decimal |
    | per SKU: `soldout_share` | `soldout_hist` = 1 | whole per cent |
    | per SKU: `price_multiplier` | the charged multiplier | two decimals |
    | per SKU: `profit` | that SKU's terms of the store's `profit` | to the cent |
    | `fallback_days`, `fallback_sku_fields`, `price_clips`, `order_clips`, `notes_truncations` | not a mean: the episode's counts of protocol 9.4, with its four whole-day fallback counts summed as `fallback_days`, each as a share: `fallback_days` and `notes_truncations` of the episode's days, `price_clips` and `order_clips` of its SKU-days, `fallback_sku_fields` of its price and order fields, two for each SKU-day (D-0465) | the band of protocol 9.8, in its words |

  - **How it relates to the reward.** `profit` times the number of days equals J = sum_t r_t
    (section 7) when the world's true values equal its book values (no unit-cost shift, section 12),
    pi_L = 0 and v_T = 1. Every practice world meets all three (protocol 9.7). Elsewhere it leaves out
    exactly what the reward knows and the observation does not: the true cost, the lost-sale penalty
    and the terminal adjustment. The summary is not the view's reward and leaves D-0134's rule as it
    is: on every day of a practice episode the view returns `None`.
  - **What T2.7's tests check**, in `tests/sim/test_text_wrapper.py`, written by test-engineer
    before the summary code:
    1. **Agreement.** On an unshifted small configuration (14.6) with perishables, orders, clips and
       write-offs, at pi_L = 0 and v_T = 1, once with d = 0 and once with d > 0: each store value
       before rounding, times the number of days, equals the record's `revenue`, `cogs`,
       `spoilage_cost` + `disposal_cost`, `holding_cost`, `order_cost` and `profit` to within 1e-6.
       The SKU `profit` values sum to the store's.
    2. **Invariance.** The same world, seed and fixed action sequence, with only s_c, pi_L or v_T
       changed: the summary text is byte-identical to the base world's, while the record's `profit`
       differs, so the test can fail.
    3. **Content.** The text parses back to exactly the fields above, in order and at the stated
       precision, and to nothing else. It contains no day count, date, day of year, weekday or
       identity.
    4. **Timing.** Building the summary before truncation raises, as `episode_record()` does.
    5. **Source.** The summary code passes section 14.5's static check, and its inputs are the
       episode's observations, `info`, actions and protocol 9.4's counts alone.

### 14.3 Episode record

`episode_record()` returns, per day and SKU:

- demand, sales, lost units;
- write-offs, arrivals;
- orders requested and placed;
- prices, clip flags, the sold-out flag;
- each reward term, and cash;
- the seed and the privileged flag;
- once per episode: `declared_worlds`, the run's `HARNESS_WORLDS` (or "none"), next to the loaded
  world's family, its base world, and any shift factor or variant (D-0082, section 14.7). The audits
  compare the declared family with the loaded one;
- per SKU, once per episode: its elasticity source (section 5.2) and its draw r. These are for the
  protocol's by-source analysis; no arm reads them (prof-or M-E1 iii).
- per SKU, once per episode: `static_profit`, the expected profit over the window at each grid
  index, with stock not limiting and at the world's true parameters (protocol 7.5, S13; D-0100):
  - for index j, static_profit[j] = sum over t = 0..T-1 of (p_{i,j} - c_i) E[D_{i,t}(p_{i,j})].
    Here p_{i,j} is section 6's rounded grid price and c_i the true unit cost (section 7). E[D] is
    the mean of section 5.1's count family at lambda_{i,t}(p_{i,j}), with the Lambda_max cap and any
    shift factor: lambda, or (1 - pi_i) lambda for the zero-inflated form;
  - indices outside [lo_i, hi_i] are null. The free regime's range is used whatever the run's
    regime. No holding, spoilage, disposal or order cost enters;
  - section 5.2's static gain over list is the largest entry minus the entry at index 5;
  - the simulator computes it at reset from the parameters it holds. It depends on the world alone
    (section 13), so every episode on a world carries the same values, whatever the arm does;
  - **it adds no reader of the privileged channel and no run.** It reaches metric code through this
    record, as demand and r already do. The arm view exposes no record (section 14.5), and no arm
    reads it. Protocol S13 reads it from naive's official test-world episodes;
  - **it leaves the record only in naive's official episodes** (D-0103; integrity-auditor G1 r4 M4).
    The episode runners write it to the protocol's `by_sku.jsonl` (protocol 5.1) only when the arm is
    `naive` and the run kind is official, and as null in every other line of that file. T2.2's test
    checks this, and the integrity-auditor's scans count any non-null value elsewhere (protocol 10.10).

It raises if called before the episode is truncated. Only the runner and metric code read it
(section 14.5).

Episode totals, in this spec's terms, for the protocol's `episodes.jsonl` (protocol 5.1). All costs
are at true values.

| Field | Definition |
|---|---|
| `revenue` | sum p s |
| `cogs` | sum c s |
| `spoilage_cost` | sum c z |
| `disposal_cost` | sum d c z (0 by default, P45) |
| `holding_cost` | sum h I^end |
| `order_cost` | sum K 1(q > 0) |
| `lost_sales_penalty` | sum pi_L p_ref l (0 by default, P44) |
| `terminal_adjustment` | (1 - v_T) sum c I_T (0 by default, P46) |
| `purchase_cost` | sum c x arrivals, the cash outflow for goods |
| `profit` | J = revenue - cogs - spoilage_cost - disposal_cost - holding_cost - order_cost - lost_sales_penalty - terminal_adjustment |
| Cash identity | cash_T - cash_0 = revenue - purchase_cost - disposal_cost - holding_cost - order_cost |
| Link | profit = (cash_T - cash_0) + sum c (I_T - I_0) - lost_sales_penalty - terminal_adjustment |
| `demand_units`, `sales_units`, `lost_units`, `spoiled_units` | Sums of D, s, l, z. D is capped as in section 5.2 |
| `received_units` | On-hand before day-0 arrivals plus all arrivals |

Protocol 5.1 records every term above, and asserts the profit identity, the cash identity and the
link as this table states them.

**Re-scoring at other values of P44 and P46 is exact** (G1 prof-or M4).

- The lost-sale penalty (P44) and the terminal stock value (P46) enter only the reward and the
  score, never the dynamics. At evaluation, no arm receives the reward (sections 14.1, 14.5).
- So a frozen arm's trajectory on a pair is the same at any pi_L or v_T, and J at other values follows
  from the recorded episode alone, with no new run:
  J' = J - pi_L' sum p_ref l - (1 - v_T') sum c I_T, from a record made at pi_L = 0 and v_T = 1.
- In training, pi_L > 0 would change the reward, and so the trained arm. Re-scoring is exact only for
  frozen arms.

### 14.4 Privileged channels, for the three reference arms only

Three reference arms built in T3.3 need more than the observation, and nothing else may have it.
They get it through `privileged(kind)` and nowhere else:

| Arm | Kind | What it is |
|---|---|---|
| `oracle` | `"model"` | The model-oracle |
| `oracle-list` | `"model"` | The model-oracle with every price held at list (grid index 5), so that only its orders are planned (protocol 4.5). Holding list is an ordinary action: index 5 is always allowed (section 6), and no other mechanic is involved |
| `hindsight` | `"hindsight"` | The hindsight bound |

- `kind="model"`: every true parameter of the world, including any shift factor, plus t and T; not
  the shocks.
- `kind="hindsight"`: all of the above, plus the shock array U.

**What each kind returns** (D-0136; prof-or T2.2 r1 question 5). `privileged("model")` returns a dict
with exactly these keys, each at its true value (section 12), and no others:

| Key | Shape | Content |
|---|---|---|
| `t` | scalar | Steps taken in this episode: 0 after reset, so t on day t before its step |
| `T`, `W` | scalars | Episode and prehistory lengths |
| `shift` | null or dict | The world's shift factor, as in its configuration: `{"factor", "value"}` |
| `lambda_max`, `picking_share` | scalars | Lambda_max (P25) and phi (P43) |
| `order_fee`, `disposal_rate`, `lost_sale_penalty`, `terminal_value` | scalars | K, d, pi_L and v_T (P32, P45, P44, P46) |
| `lead_time`, `shelf_life` | N | L_i^true and S_i^true; shelf life 0 means non-perishable |
| `unit_cost`, `holding_cost` | N | c_i^true, and h_i = r c_i^true / 365 per unit per day |
| `elasticity` | N | beta_i^true, with s_b applied |
| `dispersion`, `zero_share` | N | k_i, and pi_i (0 for the negative binomial) |
| `log_mean_at_list` | (W+T) x N | Row r holds day r - W: log lambda_{i,d}(p_ref_i), every term of section 5.1 at true values, log(1 + s_D) included. The price term is 0 at list |

- **Not repeated.** Fields the observation carries and no shift moves are read from the observation:
  `case_pack`, `list_price`, `price_range`, `capacity`, `pricing_regime`. The grid is P06's (section 6).
- **No key depends on the seed.** Two episodes on one world with different seeds return equal
  values for every key at the same t. So no key carries the shocks, realised demand or anything
  computed from them.
- **The values are copies.** Changing them changes nothing in the simulator.

`privileged("hindsight")` returns the same keys plus `shocks`, (W+T) x N, whose row r holds U for day
r - W (section 13).

**How `hindsight` gets the realised demand path** (D-0137; prof-or T2.2 r1 question 1). The channel
carries no demand array, because demand depends on the price the solver chooses. Demand is a
function of the channel and the price alone, the map of section 3 step 5:

```
D_{i,t}(p) = CDF^{-1}( shocks[W+t, i] ;  exp(log_mean_at_list[W+t, i]) x min( (p / p_ref_i)^elasticity_i , lambda_max ),
                       dispersion_i, zero_share_i )
```

- CDF^{-1} is the generalised inverse of section 5.1, and p is the applied price: section 6's rounded
  grid price at the index after clipping.
- Prehistory day d (-W..-1) is the same map at row W + d and at list price, which gives the history
  of section 8.
- T3.3's solver computes demand by this map and no other, so every arm's action sequence is feasible
  for it with exactly the demand that sequence meets. That is what makes `hindsight` a bound.

A call marks the episode as privileged in its record, so a privileged episode can never be scored as
an ordinary arm.

What each one is (D-0046; prof-or M10):

- **Hindsight is an upper bound** on the profit of every arm on the same pair, because any arm's
  action sequence is feasible for it. Knowing T keeps it a bound, and only loosens it (L12).
  - Its reported value must be the solver's proven upper bound. That is either the optimum, proven,
    or the dual bound of a per-SKU problem with exactly this spec's constraints, or of a relaxation of
    them. The constraints are: case packs, the inventory-position capacity, the allowed grid, FIFO
    spoilage with picking share phi, lost sales, and the price-lift cap.
  - An incumbent solution without a proven bound is not a bound.
- **The model-oracle is a reference policy** that knows the true parameters, t and T. On full-size
  worlds its dynamic programme cannot be solved exactly (per SKU, an inventory state of 61 age
  bins and 12 pipeline bins), so there it is a policy, not a bound. It is an upper bound in expectation only where
  solved exactly, as on T3.3's small instances (section 14.6). The protocol uses it as the normaliser
  (5.4). Its value is not called a bound.
- **The list-price oracle** is the same reference policy with its prices held at list. It is not a
  bound either. The protocol uses it only for the pricing share (5.6).

### 14.5 What each arm may touch (D-0050; prof-or question 9)

- **The runner** holds the simulator. Each arm, in training, tuning and evaluation alike, meets it
  only through an arm view, which exposes:
  - `reset`;
  - `step`, returning the observation, the reward (only in train-world fitting and training) and
    `info`.
- **In every scored episode the arm plays in a process of its own** (protocol 4.1, control 1): in
  the dev evaluator, the pilot, practice episodes and every official run. It is started new for the
  episode and never holds the simulator. It is started with Python's string hashing fixed
  (`PYTHONHASHSEED=0`), the same for every arm, so that the order of a set does not change from one
  process to the next, and with one thread for its numerical libraries (`OMP_NUM_THREADS` and
  `VECLIB_MAXIMUM_THREADS` are 1).
  - It is given the two spaces, the arm's seed, its own files and, each morning, the observation and
    `info` (`price_clipped` and `order_clipped`, nothing else). It gives back the action, and plain
    data that enters no score. What comes back is read as JSON and checked for shape and type. An
    action with a key besides those of section 14.1 is refused, as one outside the action space.
    Nothing that comes from the arm is unpickled or run in the simulator's process.
  - It is not given the world file, its path or its hash, the world ID, the world key, the
    evaluation seed, the episode length, the run ID, the declared family or any `HARNESS_` variable,
    in its arguments, its environment or its messages, and the command line of its parent process
    shows none of them. What the arm prints is kept as a log, in a file of the run's folder or in
    the run's own output, and never read as a result. On a store built from M5 that log stays out of
    git (D-0307).
  - **Its own files** are its code and what that code reads: fitted parameters, a checkpoint with
    its normaliser, and for an arm that calls a model its configuration, prompt and playbook. The
    runner puts what the code reads into the arm's temporary directory under fixed names, so that no
    path or file name that the arm is given names the run, the world or the pair. Which checkpoint
    of a trained arm plays is the runner's choice (protocol 4.3 and 4.6 fix it), and `train_seed` in
    the record comes from the runner and not from the arm.
  - For each scored episode the runner records, in the run folder, the command lines of the arm's
    process and of its parent, the environment variables the arm's process was given, each with its
    value, the name and sha256 of each of its own files, and the sha256 of the first morning's
    message. The process gets only the arguments and environment variables of a fixed list in the
    runner's code. They are the same in every episode of an arm but for two: the path of the arm's
    temporary directory, whose name the runner draws at random and which holds no world ID, run ID,
    key or seed; and, where it is passed as an argument, the arm's seed. Before it starts the
    process, the runner checks that the arguments and the environment equal that list but for those
    two, and that no argument or value contains the world file's path or hash, the world ID or the
    run ID. It refuses to start the process otherwise, and the record says that the check passed.
    The audit at each arm's freeze (protocol 4.1) checks that no forbidden name or value is among
    what the arm's process was given or in its parent's command line.
  - **The arm's seed** is the integer value of the first 16 hexadecimal digits of `h(arm, k|s)`
    (protocol 3.1; the label is the word `arm` for every arm, not the arm's name), with `k` the
    world key and `s` the evaluation seed, both as decimal numbers. It tells the arm neither of
    them, nor the family.
  - No code of an arm runs in the simulator's process before the episode's record and every score
    taken from it are written out. That includes what the runner computes with arm code, such as the
    input counts of protocol 5.1.
  - A language-model arm's calls go through the runner as before. The world ID, the seed, the
    simulator's day and the episode length are added to the call's record on the simulator's side.
  - **Fitting and training are exempt,** where the view is built with `train=True`: there it may
    share the process. The frozen result is then scored in a process of its own.
  - **`oracle`, `oracle-list` and `hindsight` are exempt,** since they need section 14.4's channel.
    After each of their scored episodes a clean process without arm code plays the recorded actions
    again, and the two records must be equal but for the `privileged` flag (section 13). Otherwise
    the run fails.
  - **The limit** (D-0318, D-0328). All of this covers only what the process is given. A program of
    the same user can list the machine's processes and open its files, so an arm that goes looking
    is not stopped by it. Against that, the static check refuses in every arm's code the modules and
    names that can start or read other processes (below), and the integrity-auditor reads each arm's
    source for files it opens and processes it starts (protocol 10.10, T3.6).
  - Otherwise the static check stays as a second line. The seal does not rest on it.
- **How the view knows its phase, and what it returns at evaluation** (D-0134; prof-or T2.2 r1
  question 2). The view is `ArmView(env, *, train=False)`.
  - **The runner sets `train=True` only** for train-world fitting (`heuristic` and `pto`, protocol
    4.3) and training (`ppo`, `ppo-ref`, and `sft-small` on the training instances of 14.6; D-0357).
    Every other view, the dev evaluator's, every official run's and every other view a language-model
    arm gets, `sft-small`'s evaluation included, uses the default.
  - **`train=True` is refused off train worlds.** A view built with it raises `PermissionError` at
    reset on a world of family dev, test, shift or variant. It is allowed on family train, shifted or
    not, and on small configurations (14.6), so the rule holds on every dev and sealed world even if
    the runner errs.
  - **What step returns.** With `train=True`, the simulator's r_t, equal to the record's `reward[t]`.
    With `train=False`, `None` in the reward's place, on every day of every world. The observation,
    `terminated`, `truncated` and `info` are the same in both.
  - **Why not `HARNESS_RUN_KIND`.** One `tune` run both trains PPO on train worlds and plays the dev
    evaluator, so the run kind cannot tell the two phases apart.
  - **Why `None`.** Any constant carries no information. `None` also fails loudly if code ever reads
    the view's reward where the episode record is meant.
- **The arm view exposes neither `episode_record` nor `privileged`**, and gives no path to the
  simulator object.
- **Classical arms.** When `heuristic` and `pto` fit their parameters on train worlds (protocol 4.3),
  they see what PPO sees: censored sales, sold-out flags and the reward. `pto` may use the sold-out
  flag, which is an observation.
- **True demand.** No arm sees true demand while pi_L = 0 (P44, the default). With pi_L > 0 the
  training reward reveals the day's aggregate lost units (prof-or m9). Every arm gets the same
  reward, so parity holds, but the censoring claim then holds only at pi_L = 0.
- **Enforcement.**
  - A test shows that the arm view has no attribute leading to the simulator.
  - A static check rejects arm code that names `episode_record` or the simulator's internals, with no
    exception.
    - **The internals are these names** (D-0141). The simulator objects are `StoreEnv`, `load_world`
      and `unwrapped`. The routes to objects behind the view are `__closure__`, `cell_contents`,
      `__globals__`, `__self__`, `f_locals`, `f_globals`, `f_back`, `_getframe`, `currentframe`,
      `get_referrers`, `get_objects`, `getclosurevars` and `ctypes`.
    - **How a name is matched.** As a whole word anywhere in the arm's source, strings and comments
      included, so `getattr(x, "name")` is caught. A longer identifier that contains a name is not
      a match.
    - **Other processes** (D-0328). Beside `ctypes`, the list also holds the modules and names
      through which Python code can start or read one: `os`, `posix`, `nt`, `pty`, `pwd`,
      `subprocess`, `_posixsubprocess`, `multiprocessing`, `ProcessPoolExecutor`, `socket`,
      `asyncio`, `psutil`, `importlib` and `__import__`, each matched as a whole word like every
      other name, so that an import in any form is refused. `signal` is refused as a module only:
      `import signal` and `from signal import`, in any form; the word itself, as a name or in text,
      is not refused. No arm needs them: the runner makes a language-model arm's calls and hands
      every arm its files, and paths go through `pathlib`. The list does not claim to be complete.
    - **Changes.** The list changes only by decision, with a test, and T2.9's red team proposes
      additions. A name added later applies to every arm not yet frozen, and is checked again at
      each arm freeze.
  - The same check rejects arm code that names `privileged`, with exactly three exceptions: the code
    of `oracle`, `oracle-list` and `hindsight` (section 14.4).
  - The red team (T2.9, T3.9) probes the rest; within one process Python cannot make this airtight.
- **Who calls `privileged`.** The runner gives a `privileged` handle to those three arms and to no
  other: `kind="model"` to `oracle` and `oracle-list`, and `kind="hindsight"` to `hindsight`.

### 14.6 Small configurations (prof-or M10)

The simulator accepts any N >= 1 and T >= 1, with W, H and F as small as the test needs, and given
packs, capacities, lead times and shelf lives. It serves:

- T2.2's tests;
- T3.3's brute-force checks;
- T3.3's exact-DP quality report on the largest single-SKU instances it can solve exactly at full T,
  with prices free and with prices at list (protocol 4.5);
- the training instances of `sft-small` (protocol 4.6; D-0357). Each is a slice of one train world: some
  of its SKUs, over some of its days, with its own key (section 13), so it never uses the train
  world's shocks. A tested builder makes them, from unshifted, unvaried train worlds only.
  - **The tail.** An instance ends with days on which the runner plays protocol 4.5's naive arm and the
    arm in training makes no call. Its length is the longest shelf life plus lead time among the
    instance's SKUs, plus 1 day (D-0241). They let stock that was ordered late sell or spoil inside the
    scored span. The naive arm takes over a running store, so on its first day it does count the day
    before.

In small configurations the shapes follow the configuration. Official worlds use the sealed shapes
of section 4.

### 14.7 Which runs may load which worlds: the seal (D-0082; G1 prof-rl B1)

The world loader serves a world only to a run whose declared world family, `HARNESS_WORLDS` (set by
`./h run exec --worlds`), matches it. Otherwise it refuses with an error naming both families.

**What "match" means.** A loaded world matches a declaration when the table below permits it. A run
declared `dev` that loads train worlds, as a PPO tuning attempt does, therefore matches. The audits
that compare `declared_worlds` with the loaded family (protocol 4.1, 7.1) use this definition.

| Declared `HARNESS_WORLDS` | Run kind | May load |
|---|---|---|
| `train` or `dev` | any | Train and dev worlds, shifted or not (section 12), and small configurations (14.6) |
| `test` | `official` only | Test worlds only, S8's constrained-regime worlds among them (protocol 7.5) |
| `shift` | `official` only | Shift worlds (shifted test worlds) and variant worlds (12.1) only |
| none (unset) | any | Train and dev worlds and small configurations only |

- **Test, shift and variant worlds are therefore served only to runs that the harness counts as
  test-world evaluations.** The harness's freeze, G2 and campaign checks, and check C14, read the
  same declaration.
- **The loader reads `HARNESS_RUN_KIND` and `HARNESS_WORLDS` as the runner set them** before the
  arm's process started. The arm cannot change either (protocol 4.1).
- **The episode record carries both** the declared and the loaded family (section 14.3), so the
  audits can compare them for every run.
- **A check before the seal.** `check_world` applies every rule of the loader except this table, to
  a world of any family, the rule on made-up worlds below included. The loader itself calls it, so
  there is one copy of the rules. It returns nothing, and an error names the world, the field and
  the rule, but no value. T2.6 runs it on every world, read back from the file just written, and so
  does each run of the second agent (protocol 10.10, T2.6), the last of them with the code that G2
  is asked to freeze. On a sealed world only these runs and the loader call it. If a world is
  refused, the rule, the value or the code is repaired by a decision (protocol 3.5) and every world
  is written again with the same keys. No world is dropped, replaced or changed by hand.
- **Made-up worlds.** A train, dev, test, shift or variant world names in `data_origin` where its
  parameters come from. Unless that is "fitted-M5" (its parameters were fitted on M5's public data;
  the world itself is simulated), it loads only outside registered runs and in smoke runs. Small
  configurations (14.6) carry no such mark.

## 15. Parameter table

Defaults are used in every world unless the world is a shift, variant or constrained-regime
world. Protocol 3.5 says no world randomises an operating parameter, and that elasticities
and demand levels are drawn from T2.4's uncertainty within its spread rule.

### 15.1 Demand and prices: DATA (calibrated by T2.4)

- **File names** are those of the Kaggle data tab (`docs/data_licence_memo.md` S2). The guide calls
  the sales file `sales_train.csv`; T2.1 checks which arrives. Fields are as listed in the guide's
  "The dataset" section.
- **FreshRetailNet-50K column.** "Yes" means an equivalent field exists. "Partial" means it gives
  part of what is needed. "No" means the parameter would have to become an ASSUMPTION, by Hari's
  decision (D-0036).
- **What fits which parameters** (protocol 3.5, L1 and L2).
  - **Chain-wide parameters** apply to every world, test worlds included. They come from the train
    and dev stores only, with no data after the dev window and no test-store data. They are:
    - the elasticity estimates beta_tilde_i behind P11 and P27, with P28's elasticity terms;
    - the price bounds P19 and P20, and the case-pack statistic P22. All three use the train-and-dev
      stores only (protocol 3.2), never a test store or the reserve store, and only the days of the
      train windows (protocol 3.3; M5: 266 to 1,345). In the table below, train stores and train years
      mean these stores and these days. All three use the 50 selected items, and every listed
      item-store-day counts once, suspect days included; P19 and P20 pool them by department. The
      reference price of such a day also reads the prices of the R_ref weeks before it, at the same
      store.
  - **Item-store parameters** of train and dev worlds come from the same data. Those of test worlds
    may be fitted on the test stores' own data.

| ID | Parameter | Label | M5 source (file: fields) | FreshRetailNet-50K equivalent |
|---|---|---|---|---|
| P10 | alpha_i, item-store demand level | DATA | `sales_train_evaluation.csv`: `d_1`..`d_1941` for the row (`item_id`, `store_id`) | Partial: `sale_amount` gives shape, but it is normalised "Multiplied by a specific coefficient", so the absolute level is unknown |
| P11 | b_hat_i for SKUs whose source is `data` (section 5.2): the magnitude of the chain-wide raw estimate beta_tilde_i, negative and inside its class band. Department pooling and item shrinkage allowed. SKUs outside the band or of the wrong sign take P27 instead | DATA | `sell_prices.csv`: `sell_price` by (`store_id`, `item_id`, `wm_yr_wk`), joined to days by `calendar.csv` `wm_yr_wk`; pooled by `dept_id`. The guide says the weekly price is an "average across seven days" | Partial: `discount` ("1.0 means no discount") gives relative price only; `activity_flag` marks promotions |
| P12 | p_ref_i, regular (list) price | DATA | `sell_prices.csv` `sell_price`: section 5.1's reference price on the window's first day: the modal weekly price of the item at the store over the R_ref price weeks before that day's price week (P08). Past only | No: no absolute price |
| P13 | w_{g,weekday}, weekday effects | DATA | `calendar.csv` `wday` (or `weekday`), with the daily sales | Yes: from `dt` |
| P14 | e_{g,e}, event effects | DATA | `calendar.csv` `event_name_1`, `event_type_1`, `event_name_2`, `event_type_2` | Partial: `holiday_flag` (unnamed holidays) |
| P15 | sigma_g, SNAP-day effect | DATA | `calendar.csv` `snap_CA`, `snap_TX`, `snap_WI`, matched to the store by `state_id` | No |
| P16 | tau_i, trend | DATA | Daily sales over `d_1`..`d_1941`, dated from 2011-01-29 (guide), with `calendar.csv` `date` | No: series are 90 days, shorter than one episode |
| P17 | k_i, negative-binomial size (dispersion) | DATA | Daily sales | No: normalised, non-integer sales do not identify count dispersion |
| P18 | pi_i, zero share, only if section 5.3 selects the zero-inflated form (D-0099) | DATA | Daily sales | Partial, and better than M5 at the hard part: `stock_hour6_22_cnt` and `hours_stock_status` tell stockout zeros from demand zeros |
| P19 | m_lo,g, lowest allowed price multiplier | DATA | `sell_price` over the reference price of the day (P12, by section 5.1's rule), in the hundredths of section 6, pooled by `dept_id`: the smallest value that at least a share q_lo (P21) of the item-store-days lie at or below. Days, stores and items as defined above the table | Yes: `discount` |
| P20 | m_hi,g, highest allowed price multiplier | DATA | As P19: the largest value that at least a share 1 - q_hi of the item-store-days lie at or above | Partial: `discount` never exceeds 1.0, so m_hi would be 1.00 |
| P22 | mu_bar_i, chain-wide mean daily sales of the item per store: its total sales over the train stores' listed item-store-days (section 5.3: days it has a price record at that store), divided by the number of those days. A mean over stores, not a chain total (D-0121). Input to the case-pack and shelf-life rules | DATA | Daily sales of the item, train stores and train years; listed days from `sell_prices.csv` | No: normalised |
| P26 | a_{g,k}, b_{g,k}, seasonal coefficients, k = 1..K_s; K_s chosen by section 5.3 (D-0051, D-0093) | DATA | `calendar.csv` `date` with the daily sales | No: 90-day series cannot fit an annual cycle |
| P28 | Uncertainty behind the world draws (section 5.2, steps 4 and 5): s_i of ln abs(beta_tilde_i) for each SKU; s_d of each department's pooled log elasticity; the correlation of each item's estimate with its department's (the loading w_i); and the standard error of each item-store's level at the middle of its world's window (section 5.2, step 5) | DATA | The same holdout-selected fits as P11 and P10. Marginal standard errors and correlations from the model's own covariance: the delta method, or posterior draws for a Bayesian fit. The method is fixed in section 5.2, step 1, and a bootstrap is a diagnostic only | Partial: as P11 and P10 |

**Censoring.** It is not a parameter, but it touches P10, P11, P17 and P18. M5 holds sales, not
demand, and no stock levels. Section 5.3 defines a suspect stockout run before any data are read.
The primary fit drops suspect days, and a second fit keeps them, for protocol 8.2's envelope.
FreshRetailNet-50K's stock-status fields would help here, but not with levels or price.

**Under the FreshRetailNet-50K fallback:**

- P12, P15, P16, P17, P22 and P26 have no equivalent, and P10 loses its level;
- the 180-day episode has no 180-day series behind it;
- the Lerner rule (section 5.2) would need absolute prices that the data do not have.

Switching is a decision for Hari (data licence memo, section 6; protocol section 14), not something
this spec or T2.4 does quietly.

### 15.2 Design values: ASSUMPTION

These shape the problem rather than describe the store. No registered run varies them (protocol
13.1).

| ID | Parameter | Label | Default | Range | Why the default |
|---|---|---|---|---|---|
| P01 | N, SKUs per store | ASSUMPTION | 50 | 20 to 100 | Protocol 3.4 uses 50 |
| P02 | T, episode days | ASSUMPTION | 180 | 90 to 365 | Protocol section 2 uses 180 |
| P03 | W, prehistory days | ASSUMPTION | 28 | 14 to 56 | Four weeks fill every history and cover the pipeline shape's design bound of 11 days (section 4) |
| P04 | H, history days in the observation | ASSUMPTION | 28 | 14 to 56, at most W | Four weekly cycles |
| P05 | F, calendar lookahead days | ASSUMPTION | 14 | 11 to 28, and at least E | At least the pipeline shape's design bound of 11 days (section 4) |
| P06 | Price grid M | ASSUMPTION | 0.50, 0.60, ..., 1.00, 1.10, 1.20 (8 levels) | 5 to 12 levels within 0.40 to 1.30 | Ten-point steps. The data bounds P19 and P20 decide which levels are allowed. The loader refuses any other grid, so varying it needs a decision first (section 6, D-0139) |
| P07 | Q_max, largest order in the action space, cases | ASSUMPTION | 64 | 32 to 128 | At least what capacity allows on any day, by section 8, step 6 (D-0361). T2.6b counts, for train and dev worlds, unshifted and at `s_D` = +1, the share of (world, seed, SKU) whose capacity this bound sets, their share of expected sales value at list, the smallest cover in days, and how many SKUs have their opening stock cut, at L = 1 and at the outermost lead time. If either share is above 5% unshifted, or any SKU's cover is under 10 days unshifted, the value is revisited by decision before G2 |
| P08 | R_ref, weeks used for the regular price | ASSUMPTION | 26 | 8 to 52 | Long enough to see through a promotion, short enough to follow price changes |
| P21 | Quantiles q_lo, q_hi for the price bounds | ASSUMPTION | 0.01, 0.99 | 0.005 to 0.05; 0.95 to 0.995 | Drops data errors, keeps real promotions |
| P25 | Lambda_max, cap on the demand lift from price | ASSUMPTION | 8 | 4 to 20 | Constant elasticity is local; keeps demand finite at every shift level (section 5.2). T2.4 reports the largest lift seen in the data at deep discounts for comparison |

Round 1's P23 and P24 are removed. Section 5.2 derives the elasticity interval from P30.

### 15.3 Operating parameters: ASSUMPTION unless T2.5 cites them

M5 contains none of these (lab-calibration, "What the data cannot give"). One is cited, P38
(D-0124). T2.5 replaces a default with a cited value only by decision (D-0036). The other defaults
are round numbers chosen to be plausible for a grocery store, not measurements.

| ID | Parameter | Label | Default | Range | Notes |
|---|---|---|---|---|---|
| P30 | Gross-margin band [g_lo, g_hi] by shelf-life class | ASSUMPTION | Perishable 0.25 to 0.45; non-perishable 0.15 to 0.35 | Perishable: g_lo 0.15 to 0.30, g_hi 0.40 to 0.55. Non-perishable: g_lo 0.10 to 0.20, g_hi 0.30 to 0.45 | Each SKU's margin is 1/b_hat_i, inside its band (section 5.2, D-0093). By class, not `cat_id`: the protocol uses Foods only, and fresh items usually carry higher margins (prof-or m1; T2.5 to source). **The band is fixed before T2.4 reads any M5 sales** (section 5.2, step 0; D-0093). After that, any change is a deviation (protocol 12), reported against the pre-registered source counts |
| P27 | b_hat_i for every SKU whose source is not `data` (section 5.2). For `edge_inelastic`, `edge_elastic` and `wrong_sign` it is the band edge, with r = 1 in every world. For `weak` it is the imprecise in-band point estimate, drawn like `data`. In every case the elasticity and the margin are set by assumption | ASSUMPTION | Edges: 1/g_hi (inelastic edge and wrong sign), 2.22 perishable and 2.86 non-perishable; 1/g_lo (elastic edge), 4.00 perishable and 6.67 non-perishable. `weak`: the point estimate | Edges follow P30's range: 1/g_hi is 1.82 to 2.50 (perishable) and 2.22 to 3.33 (non-perishable); 1/g_lo is 3.33 to 6.67 and 5.00 to 10.0. `weak`: the class band's interval | D-0093. The paper's table gives the count under P27 by class and by source, with section 5.2's fixed sentences; above 50% of SKUs, a question for Hari under D-0036 |
| P31 | r, annual holding cost rate on unit cost | ASSUMPTION | 0.25 | 0.10 to 0.40 | Section 7.1: small beside spoilage at these values |
| P32 | K, order fee per SKU order line, USD | ASSUMPTION | 0.25 | 0.00 to 1.00 | Per line, not per delivery (D-0035) |
| P33 | Case-pack grid | ASSUMPTION | 1, 2, 3, 4, 6, 8, 12, 16, 24 | Largest pack 12 to 48 | |
| P34 | kappa_pack, days of mean item-store sales (P22) per case | ASSUMPTION | 2.0 | 0.5 to 14 | pack_i = max(pack_min of the SKU's class (P42), n_i), where n_i is the largest grid value not above kappa_pack x mu_bar_i, or 1 if none is (prof-or T2.5 m3; D-0114). It uses a chain-wide statistic from train data, so a pack reveals nothing about a test window. Arithmetic at the sources' medians: a dry item at mu_bar 1.5 gets 12 units, 8 days of sales (vandonselaar2007ordering Table 3: 12 units, 1.28 weeks); fresh items at 0.71, 1.04, 2.18 and 1.07 get 4 each (broekmeulen2019quantifying Table 1: 4, 4, 6, 4) |
| P35 | Short shelf-life class, days | ASSUMPTION | 3 to 7 | Lower end 2 to 4; upper end 5 to 10 | |
| P36 | Medium shelf-life class, days | ASSUMPTION | 8 to 21 | Lower end 6 to 10; upper end 14 to 30 | The upper end of the range (30) sets the age shape (section 4) |
| P37 | Shares of shelf-life classes among the selected Foods items | ASSUMPTION | Short 0.3, medium 0.3, non-perishable 0.4 | Each share 0.1 to 0.6, summing to 1 | Each item's class comes from a hash of `item_id`: the store's N items are ranked by `h(shelf, item_id)`, ascending (protocol 3.1). The first floor(0.3 N + 0.5) are short, those after them up to place floor(0.6 N + 0.5) are medium, and the rest are non-perishable. At N = 50 that is 15, 15 and 20. T2.4, T2.5a and T2.6 use this one rule, and the parameter file records each SKU's class. Within a perishable class, shelf life falls with the item's chain-wide sales rate mu_bar_i (P22): S_i = S_hi - floor(m (k_i - 1) / n_c), where S_lo..S_hi are the class's days (P35, P36), m = S_hi - S_lo + 1, n_c is the class's SKU count among the store's items and k_i the item's place in ascending mu_bar within its class, ties by SKU position (D-0115). The slowest item gets S_hi. broekmeulen2019quantifying Table 2: top-half sellers have 0.60 times the shelf life of bottom-half sellers; with 15 SKUs in a class the rule gives 0.59 (short) and 0.58 (medium), slowest seven against fastest seven (arithmetic). The same item has the same shelf life in every world |
| P38 | Book lead time by class, days | CITED (D-0124) | Short 1; medium 1; non-perishable 1 | Short 1 to 2; medium 1 to 4; non-perishable 1 to 7, kept as the lead-time envelope (protocol 8.2) | The upper end of the range (7) sets the pipeline shape (section 4). 1 day is the least the simulator allows (section 12) and the lead time both verified sources report for DC-supplied items: broekmeulen2019quantifying Section 3, p. 266 (fresh; cited for short and medium) and vandonselaar2007ordering Section 3.1, printed p. 7 (dry grocery; cited for non-perishable). Both are European chains; no US source was found (D-0124). With daily review the protection interval is 2 days; the dry source's review periods of 1 to 2 sales days give 2 to 3 (D-0116; L20) |
| P39 | D_cap, capacity in days of prehistory mean sales | ASSUMPTION | 21 | 7 to 42 | Section 8, step 6; T2.8's check in section 7.1 |
| P40 | n_min, smallest capacity in cases | ASSUMPTION | 2 | 1 to 4 | |
| P41 | J_init, days of cohorts on hand at day 0 | ASSUMPTION | 3 | 1 to 7 | Matters only for the first few days |
| P42 | pack_min, smallest case by shelf-life class, units (a grid value) | ASSUMPTION | Perishables 4; non-perishables 12 | Perishables 1 to 12; non-perishables 1 to 24 | D-0048, D-0114. Each is its source's median case pack: fresh 4 (broekmeulen2019quantifying Table 1), dry grocery 12 (vandonselaar2007ordering Table 3), so each sits on the demanding side for slow movers. T2.5a reports the share of perishable SKUs that cannot be stocked at a profit at list (section 7.1); above 20%, the perishable value is revisited before G2 |
| P43 | phi, share of each day's sales taken newest-first | ASSUMPTION | 0 (FIFO) | 0 to 1 | D-0049. A robustness option; whether it is run is the protocol's |
| P44 | pi_L, lost-sale penalty per lost unit, as a share of list price | ASSUMPTION | 0 | 0 to 0.5 | D-0046. Not cash. If positive, the training reward reveals each day's aggregate lost units, so the censoring of section 14.5 holds only at 0 (prof-or m9). It also raises the underage in section 7.1 |
| P45 | d, disposal cost per written-off unit, as a share of unit cost | ASSUMPTION | 0 | 0 to 0.10 | D-0046. Cash. Observed as the book value `disposal_rate` (section 10) |
| P46 | v_T, value of leftover stock as a share of unit cost | ASSUMPTION | 1.0 | 0.5 to 1.0 | D-0046. Below 1 brings back the end-game that D-0031 rejected; for sensitivity only |
| P47 | Pricing regime | ASSUMPTION | free | free or constrained | D-0049, section 6 |

### 15.4 Transfer-study factors: ASSUMPTION; mechanics here, levels in the protocol

How each factor acts is section 12. Its levels, its grid and their extension are protocol sections
8.1 and 8.2 (D-0063, which superseded D-0055 and D-0039; D-0043). They are not restated here.

| ID | Factor | Label | Base value | Range |
|---|---|---|---|---|
| P50 | Elasticity scale s_b | ASSUMPTION | 1 | Protocol 8.1, 8.2 |
| P51 | Demand-level shift s_D | ASSUMPTION | 0 | Protocol 8.1, 8.2 |
| P52 | Lead-time shift d_L, days | ASSUMPTION | 0 | Protocol 8.1, 8.2 |
| P53 | Shelf-life divisor f_S (both directions) | ASSUMPTION | 1 | Protocol 8.1, 8.2 |
| P54 | Unit-cost shift s_c | ASSUMPTION | 0 | Protocol 8.1, 8.2 |

**Count: 48 in all.**

- DATA 14: P10 to P20, P22, P26, P28.
- CITED 1: P38 (D-0124).
- ASSUMPTION 33: P01 to P08, P21, P25, P27, P30 to P37, P39 to P47, P50 to P54.

Each SKU's elasticity is counted under P11 or under P27, never both. The split is known only after
T2.4 (section 5.2).

## 16. Invariants and properties for T2.2 to test

From this spec and `lab-sim-testing`. test-engineer writes the tests; this list says what they must
pin down.

1. **Units are conserved** per SKU and day: on-hand (t+1, before arrivals) = on-hand (t, after
   arrivals) - sales - write-offs. Over the episode, arrivals = sales + write-offs + I_T - I_0.
2. **Sales and spoilage.**
   - Sales = min(demand, sellable on-hand), split between oldest-first and newest-first by phi
     (FIFO at phi = 0).
   - Nothing is sold at age S_true or more.
   - Write-offs happen only at age S_true - 1.
   - The sold-out flag is 1 exactly when sales equal the sellable on-hand, including a day that
     opens with none (D-0100).
3. **Arrivals** on day t equal the order placed on day t - L_true, including the initial pipeline.
4. **Identities.** The cash identity and the profit link of sections 7 and 14.3 hold every day, at
   default and non-default values of P44 to P46.
5. **Bounds.**
   - Prices are grid prices inside [lo_i, hi_i], and inside the regime's rule.
   - Orders are whole cases, at most Q_max.
   - IP after ordering, and on-hand, never exceed cap.
   - cap_i is at most Q_max x pack_i in every world and for every seed (D-0361).
   - Nothing is negative.
6. **Ceilings.** Daily revenue is at most sum_i p_{i,hi_i} x cap_i, with p_{i,hi_i} section 6's
   rounded grid price at index hi_i (D-0138). Demand at any price is at
   most Lambda_max times demand at list.
7. **Lerner consistency.** At r = 1 and nominal values, the best allowed static grid price is list
   for every SKU whose b_hat is inside its band, under both count families of section 5.1 (D-0099).
   - It is read from section 14.3's `static_profit`: index 5 holds its largest entry.
   - `static_profit` matches a brute-force mean over many shock draws with unlimited stock (D-0100).
8. **Determinism.** The same world, seed and actions give the same episode-record hash.
9. **Paired shocks.** The shock array does not depend on actions. For a fixed shock, demand is
   non-increasing in price.
10. **No peeking.** Changing shocks or parameters for days after t leaves every observation up to t,
    and every baseline's actions up to t, unchanged.
11. **Field set.** The observation's field set equals section 10. `info` holds only the clip flags.
12. **Shift visibility** (section 11).
    - Cost-family observations equal the base world's for any actions.
    - Elasticity-family observations equal the base world's while every price is at list.
    - At day 0, a base world and its shift world differ only in `sales_hist`, `on_hand`, `pipeline`
      and `capacity`.
13. **Shapes.** Every sealed world fits within A and P. `check_world` (section 14.7), and so the
    loader that calls it, refuses one that does not.
14. **Access.** `episode_record()` raises before truncation; `privileged()` marks the record. The arm
    view exposes neither (section 14.5). The static check rejects arm code that names
    `episode_record`, and rejects arm code that names `privileged` except the code of `oracle`,
    `oracle-list` and `hindsight`. Only those three arms receive a `privileged` handle.
    - **The arm's own process** (section 14.5). An arm that looks through its arguments, its
      environment, its messages, the names of its files and its parent's command line finds nothing
      that section 14.5 keeps from it. Apart from its actions, nothing that an arm prints or sends
      back changes a score. Its seed follows section 14.5's rule. A test arm that uses a name which
      the static check refuses is played with the check off, so that these tests still show what the
      process keeps back.
    - A reference arm's recorded actions, played again, give the same record but for the
      `privileged` flag. If they do not, the run fails.
15. **Parameter loader.** It refuses a file in which any of these holds (D-0036, D-0093):
    - a parameter is unlabelled;
    - a DATA parameter lacks its data file and field;
    - an ASSUMPTION lacks a range;
    - a SKU lacks an elasticity source;
    - a SKU's source disagrees with the rule of section 5.2 applied to its beta_tilde_i, s_i and the
      classification band;
    - P30 differs from the classification band recorded before T2.4's first run that read M5 sales,
      unless the file cites the deviation decision that changed it (section 5.2, step 0);
    - a SKU's k_i is below k_min or above k_max (section 5.1, D-0157, D-0309). The test also checks
      that k_min and k_max themselves are accepted.
    - a SKU's book unit cost is above its list price (section 0, D-0309). One cent above list is
      refused, and a SKU with a 15% margin still loads at s_c = 3/7, where its true cost lies above
      list.
16. **Seal** (section 14.7, D-0082; G1 prof-rl B1). The loader follows section 14.7's table. In
    particular, it refuses:
    - a test world requested by an official run declared `--worlds dev`, `train`, `shift`, or
      undeclared;
    - a shift or variant world requested by an official run declared `test`, `dev`, `train`, or
      undeclared;
    - any test, shift or variant world requested by a non-official run, whatever it declares.

    Each refused case is a test. Further tests check that:
    - a shifted train or dev world loads under `train` or `dev` and records its factor;
    - the episode record's `declared_worlds` equals the run's `HARNESS_WORLDS`;
    - in every registered run but a smoke run, the loader refuses a train, dev, test, shift or
      variant world whose `data_origin` is missing or is not "fitted-M5";
    - an arm's process cannot change the variables the loader reads (protocol 4.1);
    - `check_world` refuses every world that the loader refuses for a reason other than the table,
      whatever its family, and its error gives no value of the world.
17. **Small configurations.** N = 1 and T = 5 run, so T3.3 can compare its bounds with brute force.
18. **Checkers.** Gymnasium's environment checker passes. Text-wrapper parity holds field by field.
    Book unit costs and grid prices are whole cents, in both views and in the accounting.
19. **Breaks turn tests red.** Breaking the simulator on purpose turns at least one test red: selling
    a spoiled unit, skipping holding cost, delivering a day early, valuing leftover stock at zero,
    ignoring the lift cap, drawing r for an edge SKU.
20. **World draws** (D-0093).
    - Every r and every level ratio lies strictly inside its limit, for any z_d.
    - The generator draws exactly one z_d per department and world and one e_i per SKU and world, and
      never loops.
    - Edge and wrong-sign SKUs have r = 1 in every world; `weak` and `data` SKUs are drawn.
    - Every drawn SKU of a department uses its world's z_d. Over many worlds, each SKU's ln r matches
      the truncated N(0, s_i^2) on (-a, a), checked by a goodness-of-fit test on a large synthetic
      sample of worlds.
    - For two SKUs of one department, ln r is non-decreasing in z_d with e_i fixed: no reversal.
    - s_i = 0 gives r = 1.
    - **The loading.** w_i equals the parameter file's fitted correlation, floored at 0. It is 0 when
      no correlation is given, and the draws are then independent. The levels' loading is 0, so a
      department's level score changes no level (section 5.2, step 5).
    - The same world key gives the same draw. The draw order is section 13's, so changing one SKU's
      source leaves every other SKU's draw unchanged.
    - A shift, variant or constrained-regime world's draws equal its base world's. A constrained-regime
      world equals it in everything but the regime, its ID and `base_world_id` (protocol 7.5, S8).
    - The recorded truncated mass equals 1 - (Phi(a/s_i) - Phi(-a/s_i)).
21. **Date-keyed behaviour** (an audit, not a unit test; D-0053).
    - T2.9 measures the end-game gain of scripted stock-up and run-down policies over the tail
      (protocol 4.7).
    - T3.9 compares each trained arm's actions on the calendar dates that end train windows (the
      tail of each) with its actions on the same calendar dates in dev and test-window runs, where
      they fall mid-episode, and on other dates.
    - A difference is reported as a finding.
22. **Variant worlds** (section 12.1).
    - The overridden parameter's book and true values are equal and inside its range.
    - The observation shows the book value.
    - The loader refuses an out-of-range value, two variants in one world, and a variant combined
      with a shift.
    - Outside the variant parameter, a variant world's observation at day 0 equals its base world's,
      except where P42 changes case packs, and through them capacity and stock.
23. **Assignment rules** (P34, P37, P38, P42; D-0114 to D-0116).
    - pack_i is max(pack_min of the SKU's class, n_i), with n_i the largest grid value at or below
      kappa_pack x mu_bar_i, or 1 if none is. At mu_bar 0.2, a non-perishable gets 12 and a perishable
      gets 4.
    - Within each perishable class, S_i is non-increasing in mu_bar_i, equals S_hi for the slowest
      item, and lies inside the class's days. Ties go by SKU position.
    - Every world gives each item the same pack_i and S_i.
    - At the defaults, every book lead time is 1 day.
24. **Settled in version 1.3.2** (D-0134 to D-0139, D-0141 to D-0143).
    - **The arm view's reward** (14.5). With the default `train=False`, step returns `None` as the
      reward every day, including on cost-shift worlds and at pi_L > 0. With `train=True`, it returns
      the record's `reward[t]`. `train=True` is refused at reset on dev, test, shift and variant worlds.
    - **The model channel** (14.4). Its keys are exactly 14.4's table. Each value equals the world's
      true value under every shift factor. No value changes with the seed, and changing a value
      changes nothing.
    - **The demand map** (5.1, 14.4). Record demand equals the map at `shocks[W+t]` and the record's
      price, every day and SKU. Prehistory sales equal it at row W + d and list price.
    - **Rounding** (6). Grid prices follow the integer-cent rule on ties.
    - **The grid** (6). The loader refuses any grid but P06's default.
    - **The final observation** (9). o_T is day T's morning: day T's arrivals are on hand and absent
      from the record, cash and I_T.
    - **`day_of_year`** (10). It is in the field set and is today's day of the year. The wrapper's
      date line prints it, whatever K_s is.
    - **Event names** (14.2). Given a name list, the text prints the names and parses back to the
      same columns. Given none, it prints E1 to E_cat.
    - **The static check** (14.5). Each listed name is rejected for every arm, and a longer identifier
      containing one is not.
25. **Settled in version 1.3.4** (D-0157).
    - **The dispersion floor** (5.1). The loader refuses k_i a little below k_min and accepts k_min.
      At k_i = k_min, lambda = 10^4 and the top shock cell, the draw returns a finite integer within
      the test's timeout.
    - **The zero-inflated map** (5.1). With pi_i > 0, at the top shock cell, demand is finite for
      pi_i spread over (0, 1). The guard leaves every other cell's demand unchanged.

## 17. Limitations and modelling shortcuts

Each shortcut is marked in the code as `# shortcut: <the limit>, <when it matters>` and listed here.
The paper's limitations section repeats this list.

| # | Shortcut | When it matters |
|---|---|---|
| L1 | SKUs are independent: no substitution or cross-price effects, no shared shelf, truck or budget, no fee per delivery (D-0035) | Policies whose real advantage would come from coordinating SKUs; markdowns that cannibalise neighbours; stockouts that send customers to a substitute |
| L2 | Lost sales carry no goodwill penalty by default (P44 = 0) and lose no future customers | Favours lean stock |
| L3 | Demand has no memory: no reference-price effects, no stockpiling, no post-promotion dip, no dip after an event, no menu cost. Under the free regime, price changes are free and daily | Frequent price changes are not punished. The constrained regime (P47) and the protocol's price-change metric address it, if the protocol runs them |
| L4 | Elasticity is fitted from observational, seven-day-averaged weekly prices, and is not causal. Where the estimate falls outside the band or has the wrong sign, the band edge replaces it, by assumption, even where the estimate is precise (P27, section 5.2) | Price response rests on a weakly identified parameter. At the inelastic edge it is stronger than the data say (M-L1 i), which inflates the value of active pricing and favours the arms that price most, in the direction of H1 and H2 if those are the learned policies. The elasticity-down shift levels show a response weaker than the simulated one, but not each SKU at its own estimate (protocol 8.6) |
| L5 | Calibrated from sales, not demand; M5 has no stock levels. Suspect stockout runs are flagged by a fixed Poisson run-length rule (section 5.3) | Levels and dispersion may be biased low where unflagged stockouts hid demand; the rule may flag genuine zero-demand runs of overdispersed slow sellers. The fits with and without suspect days carry both into protocol 8.2's envelope |
| L6 | Demand shocks are independent across SKUs and days given the parameters (no common store-day shock), unless T2.4 adds one | Understates the correlation of stockouts across SKUs and the variance of store profit |
| L7 | FIFO picking by default (phi = 0) and one price per SKU per day: a markdown discounts fresh units too, and no near-dated unit can be stickered | Both understate spoilage and the value of markdowns, so both bias against price-and-order policies relative to order-only ones (prof-or M3). phi > 0 is available as a robustness option (P43), which no registered run varies (protocol 13.1). Cohort pricing is not modelled. FIFO is also the picking rule under which H*'s projected outdating (protocol 4.10) is exact; newest-first picking would leave that formula misspecified, while an arm trained in the store learns whatever picking it has. So FIFO probably favours H* over the trained policy, against H2 (an argument, not a finding; D-0118) |
| L8 | Deterministic shelf life; every delivery arrives with its full shelf life | No variation in freshness at receipt |
| L9 | Deterministic lead times; every order delivered in full; no supplier failure | Safety-stock policies earn less than they would against variable supply |
| L10 | No intra-day timing: deliveries arrive before opening; one price per SKU per day. The store is open every day of the year, also on days when a real one is shut | No intra-day markdowns |
| L11 | Prehistory assumed fully in stock, at list price, with no write-offs; day-0 stock is J_init days of receipts, not a consistent stock-flow history. For a SKU whose opening position would exceed Q_max cases, the most recent orders are cut (section 8, step 5) | The first H days of history are cleaner than a real store's; a shorter shelf life is not visible at day 0 (section 11) |
| L12 | Leftover stock valued at unit cost whatever its remaining shelf life (v_T = 1). An order that arrives after the last day still pays its fee | An end-game that over-stocks perishables in the last days avoids spoilage it would otherwise incur; probed by T2.9. Leaving out the last orders saves their fees. No arm is told the last day (section 11). The reference planner and the hindsight bound know it and may use both, so protocol 5.4's gap D can include an end-game that no arm may play. The same rule credits an arm that always holds more short-dated stock than it will sell, with no end-game at all, because the spoilage after day T-1 is never booked. T2.9's probe does not measure this, since it compares a policy with itself, and protocol 7.5's S15 does not remove it. S12's re-scoring at v_T = 0.5 takes off half of it, together with half the value of good stock |
| L13 | Capacity bounds inventory position, not shelf space | Stricter than a real store; orders are clipped earlier than a backroom would require |
| L14 | Unit cost constant within an episode; no volume discounts, supplier-funded promotions or price changes | The FIFO cost-layer question never arises |
| L15 | On-hand known exactly: no shrink, theft, damage or inventory-record errors | Real records are wrong often enough to matter for replenishment |
| L16 | Margin bands, holding cost, order fee, case packs and shelf lives are assumptions (section 15.3). Lead times are cited from European chains' DC-supplied items, with no US source (P38, D-0124) | Absolute profit levels. Prof-or's "what if a cost doubles" needs sensitivity runs over the ranges, which the protocol must register |
| L17 | One store, no competitor, no weather | No competitive response to prices |
| L18 | No cash constraint (D-0033) | A policy could tie up working capital no store would finance. The protocol reports stock value instead (5.3) |
| L19 | Shelf-life class assigned by item hash within assumed shares, since M5 items are anonymised; within a perishable class, shelf life falls with the item's sales rate by rank (P37, D-0115) | Which item is perishable is not known from the data. The rank rule is deterministic where the real relation is noisy (broekmeulen2019quantifying Table 2 gives only a top-half to bottom-half ratio), so the slowest items always get the longest lives. Against a hash assignment it lowers spoilage, the share of SKUs no policy can stock at a profit at list, and the value of markdowns and of not stocking. T2.5a reports the share under both (protocol 10.10) |
| L20 | Every SKU can be ordered and delivered every day, with a lead time of 1 day by default (P38); no delivery calendar per supplier (prof-or m3) | The nominal protection interval is 2 days. A store that delivers on fewer days protects over longer intervals, which raises safety stock and spoilage: the dry-grocery stores of vandonselaar2007ordering protect over 2 to 3 sales days. Only the lead-time shift levels lengthen it (protocol 8.1; D-0116). **Which arms the 1-day default favours** (an argument, not a finding; prof-or T1.10 MB): an order placed in the morning arrives the next morning, before the observation, so at every observation the pipeline is empty and the ordering state is on-hand by age. That is where a base-stock rule probably loses least to a planner that knows the parameters. Against version 1.0's 2- and 3-day defaults, H*'s order-side gap to the oracle therefore probably shrinks, and protocol 10.1's little-headroom trigger becomes more likely to fire. The trained policy's headroom over H* then rests more on perishables, pricing and capacity (L23). `pto`'s order-side gap probably shrinks too; its rank against H* is not signed by argument. **The other side** (an argument, not a finding; prof-rl G1 r5; D-0153): H* counts stock on order by formula (protocol 4.10: IP = on-hand plus pipeline), so it handles an outstanding order at any lead time. A trained policy learns from a store in which no order is ever outstanding at an observation, so it cannot have learned to count one, and protocol 4.3 holds the `pipeline` inputs, which the design fixes at empty, at that value (D-0159). That holds unless its designer builds an inventory position from `pipeline` as a fixed feature, as H*'s formula does. The study's trained arm has one outside its network: the fixed formula that turns the network's output into an order counts stock on order (D-0258). So what follows on repeat orders describes a policy without such a formula. Where the true lead time exceeds the book's (protocol 8.1's lead-time levels), such a policy sees low on-hand and orders again, which raises overstock and spoilage at every level. **The capacity clip bounds it** (prof-or G1 r6 m14). Section 3, step 4 clips inventory position, pipeline included, to cap_i, which is D_cap days of prehistory mean sales (P39), so repeat orders cannot stack beyond that cover. For non-perishables the overstock then costs holding on at most that cover. For short-life perishables, cover of that length against their shelf lives is mostly written off. A policy that ignores the pipeline at a true lead time of 2 days or more can also oscillate, ordering in bursts as arrivals land, rather than only overstock. For a policy without such a formula, part of the lead-time decline in protocol H4 would therefore be built in by the nominal design. For the study's trained arm the sign is not known: its order target and H*'s are both set for a lead time of 1 day, and which loses more at a longer one was not measured (protocol 1, H4). H4 keeps that direction confirmatory and states this beside it (protocol 8.6). **No world has books that show a lead time above 1 day** (prof-advisor G1 r5 M1; D-0154). Every world, whether train, dev, test, shift or variant, keeps P38's 1-day defaults as its book lead time: no world varies P38 (section 4; protocol 3.5, 13.1), a lead-time shift moves only the true value (section 12), and no variant touches P38 (section 12.1). So no world tests a store whose books correctly show a multi-day lead time, where pipeline planning is most of the ordering problem, and the paper says so (protocol section 1, 13.1) |
| L21 | List prices are statically optimal at the chain's elasticity estimate, or at the band edge that replaces it (Lerner; D-0093) | Pricing gains at nominal are dynamic by construction, and a real chain's list prices may be off-optimal, which this store cannot show. Edge SKUs carry the band's top margin and a stronger price response than their data, both by assumption |
| L22 | The demand lift from a price cut is capped at Lambda_max in the simulator, not in the fit (section 5.3, item 1; D-0304) | Deep markdowns earn less than constant elasticity would say. If real lifts level off near Lambda_max between 0.50 and 0.70 of the reference price, the fit understates price response near list. That raises the SKU's margin (section 5.2, step 3) and can move it to the inelastic edge (L4). A largest observed lift near Lambda_max in that price range (section 5.3, item 6) is the warning sign; the count of days whose fitted lift exceeds Lambda_max can miss it, because the fit has then been pulled down already |
| L23 | Non-perishables have a critical ratio near 1 at the assumed costs (section 7.1) | The inventory side of the ranking rests on perishables, slow movers and capacity. With 1-day lead times it rests little on planning a pipeline, so a base-stock rule probably loses less there (L20) |
| L24 | The calendar date, and so the year, is observable (D-0053). On train worlds it reveals the window's day index and days remaining | A learner could key an end-game to train-window end dates, which would fire mid-episode on test windows. It comes from L12's gaps and is audited (section 16, item 21) |
| L25 | World draws summarise T2.4's uncertainty as a normal on log scale, truncated once per SKU at the protocol's spread limit. Dependence within a department comes from a shared normal score (a Gaussian copula, D-0093), for elasticity only; levels are drawn independently (section 5.2, step 5). Elasticity is chain-wide, so stores do not differ in price response except through the draws. Censoring bias is not drawn; it is in protocol 8.2's envelope. Only elasticities and demand levels are drawn. Trends, the reference-price term, calendar effects, dispersion and zero shares stay in every world at the estimates of the fit it comes from: the train-and-dev stores' fit or the test stores' fit (section 5.3, item 1). The uncertainty of the trend, of the reference-price term and, under the zero-inflated form, of the zero share enters only through the level's standard error at the middle of the window (section 5.1) | Understates how far real stores' price response differs. The truncated mass records how much stated uncertainty the nominal worlds leave out. **The department shift is compressed only by each SKU's truncation**, never reversed: at large s_i the truncated marginal is close to uniform on the limit, and a department's mean ln r then moves less than s_d alone would suggest. T2.4 reports its realised spread over the train worlds next to s_d. **If the fit gives no department correlation** (w = 0), the draws are independent and cancel across 50 SKUs (prof-or M-E3). Then (a) the nominal worlds carry almost none of the department-level uncertainty that moves store profit, and (b) protocol 3.5's spread label has a very narrow train range, so nearly every elasticity level would be labelled "outside". T2.4 reports which case holds. Worlds differ less than the calibration's full uncertainty would make them. The train and dev worlds share one set of weekday, event, SNAP and seasonal effects. The test and shift worlds share another, fitted on the test stores. So a policy that learned calendar effects in training meets different ones in the test, but only one other set. Each set is pooled over its stores, so differences between single stores are left out. Training on one set also gives a policy no practice with effects that vary. Which way this moves the comparison between arms is not known. Section 5.3, item 7, says that s_i is more likely too small than too large. Which way that leans is reasoned and not measured. The true elasticities of the drawn SKUs then lie closer to the books in every nominal world. `heuristic` gains from that, because it uses the book elasticity by formula and never corrects it. `pto` gains less, because it only starts from the book value and corrects it from sales. `ppo` sees list price and unit cost, from which the book elasticity follows, but trains on less variety; the test worlds vary less by the same rule. For H2 we therefore expect a lean against `ppo`, if any, and a larger one in the comparison with `heuristic` (C2.1) than in the one with `pto` (C2.2). Protocol 8.2's envelope for elasticity comes out too narrow. A level can then be labelled beyond it too early. A level that should have been added is missing only where a correct envelope would pass the outermost level, a factor of 3. The range is then too short, which makes H4b harder to support in the elasticity directions and "no break-even within the range" (protocol 8.5) easier to find there. Less variety in training may work the other way in these directions, because `ppo` may lose more when elasticities move. Too many SKUs count as `data`, so it happens less often that more than 50% of them are not `data` (section 5.2). The sentence that elasticities are calibrated is then printed more easily, and the question to Hari is filed less often. The demand levels' standard errors leave out the dependence between days too, so the levels probably vary too little between worlds as well, and their envelope is probably too narrow |
| L26 | Edge and wrong-sign SKUs are not drawn (r = 1), and their band-edge b_hat can be read off the book cost (D-0093; prof-or M-E1) | The SKUs whose estimate the band replaces carry no world-to-world uncertainty, and an arm whose designer knows the band can pick them out and know their nominal elasticity exactly. The nominal worlds therefore test no elasticity learning on them, and only the elasticity shift family meets them with a misspecified elasticity. Results by source are required (section 5.2) |
| L27 | The dispersion k_i of a SKU's demand is never below k_min = 0.01, a value chosen so that a draw finishes, before any fit (section 5.1, D-0157, D-0163) | Where the fitted value is lower, the store's demand is less erratic than the data say. That makes the store slightly easier for every arm and lowers the value of safety stock. T2.4 reports how many item-stores the floor sets (protocol 13.1), and above 5% of the train-and-dev item-stores Hari decides before G2 |
| L28 | Capacity comes from each episode's own prehistory (section 8, step 6), so two seeds of one world are stores with different shelves (prof-or T2.3a r1) | A real store sets shelf space from expected demand. The rule is kept because a capacity from true expected demand would show every arm that demand (section 11, item 3). The capacity is the same for every arm on a pair, but not its effect: the trained arm's order is a share of capacity, while the heuristic and `pto` meet it only as a limit. T2.6b reports the spread over seeds of `cap_i / (D_cap x true mean demand at list)` (D-0361) |

What the paper may say about the data: "demand calibrated to public daily sales data from a large
retailer" (lab-calibration). If more than half of the 50 SKUs are not `data` (5.2), that says too much,
because the answer to price is part of demand. The words are then: "with demand levels and calendar
patterns fitted to public daily sales data from a large retailer, and a price response that is mostly
assumed" (D-0479). Not "a simulator of Walmart", and not "validated against real store
operations". All results are simulated and are called that.

## 18. Cross-references

**What the protocol relies on here** is the protocol's own list: its section 16.1, in the protocol
version at the commit Hari signs at G1 (D-0094). The list is not restated here (D-0043). Every row there
must point to a section of this spec that resolves. The check is recorded in the ledger, and is
repeated at the freeze.

**What the protocol settles, cited and not restated:**

| Item | Protocol section |
|---|---|
| Stores, windows, SKU selection | 3.2 to 3.4 |
| Worlds, parameter draws, spread rule, no randomised operating parameters; the band fixed before T2.4 reads any M5 sales, as a G2 check | 3.5, 10.1 |
| The reference arms `oracle`, `oracle-list` and `hindsight` | 4.1, 4.5 |
| Train-world fitting budget of the classical arms | 4.3 |
| Cash floor (none) | 5.3 |
| Normaliser | 5.4 |
| Pricing share | 5.6 |
| Results by elasticity source (S10), the constrained-regime rerun (S8), the cost sensitivities as variant worlds (S9) | 7.5 |
| Shift levels, grid and extension | 8.1, 8.2 |
| What a shifted world changes | 8.3 |
| Context policy | 9.3 |
| Call-level fallbacks | 9.4 |
| The source counts and this spec's fixed sentences, always reported; which assumption ranges a registered run varies, and which none does (D-0113) | 13.1 |

**Still open elsewhere:**

| Item | Owner |
|---|---|
| Demand family, pooling, event granularity and leads, K_s, a store-day shock; the raw elasticity distribution, the source counts, s_i and the truncated masses, and the corner check (5.2) | T2.4 |
| Sources for every operating parameter | T2.5 |
| The case-pack share check (P42), split by shelf-life assignment and by pack_min (protocol 10.10) | T2.5a |
| Capacity-binding check (7.1) | T2.8 |
| The train-window end-date audit (section 16, item 21) | T2.9, T3.9; the protocol's 4.7 end-game check |
| Whether M5 may be used | Hari, Q-020 (D-0026) |
| Which runs may use shifted train or dev worlds (protocol 8.8's `ppo-ref`; any pre-seal bite check), and the audit of them (section 12, D-0082) | The protocol |

The order of T2.5's band decision before T2.4 reads any M5 sales (section 5.2, step 0; D-0093) is a
G2 check in protocol 3.5 and an ordering in protocol 10.1, with the lead's dispatch rule (ledger seq
381).

## 19. Against the closest simulators

As summarised in `docs/related_work.md` section 2 (T1.2). I did not re-read these sources for this
spec (prof-or m6).

| Simulator | What it has that storegym does not | What storegym has that it does not |
|---|---|---|
| RetailBench (`zhang2026retailbench`) | Supplier choice, shelf assortment, reviews, news, a cash flow that can end the run; 96 products | A trained arm; held-out worlds; the agent sees sales, not demand; no cash floor |
| gym-invmgmt (`barati2026gyminvmgmt`) | Multiple echelons; RL, stochastic programming and an LP oracle already wired in | Prices as decisions; perishables; prompted language-model arms acting daily |
| StoreBench (`raghuvanshi2026storebench`) | A commerce backend with 29 merchant tools; supplier repricing and failures; market shocks | Calibration to public grocery sales; a model-oracle reference and a hindsight bound |
| Q-Store Gym (`hf2026qstoregym`) | Rider capacity and a quick-commerce setting | 50 SKUs over 180 days rather than 2 or 3 products over 24 to 60 steps; calibrated demand; held-out worlds |
