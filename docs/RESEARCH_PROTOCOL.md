# Research protocol (pre-registration)

**Status: v1.3.1, candidate for G1.** Written by protocol-author in T1.5 from draft v0, on 23 December
2026 (UTC).

- Revised after T1.5's review rounds 1 and 2 (`docs/review_responses/T1.5-round1.md` and
  `T1.5-round2.md`).
- Reconciled with the T1.7 decisions and env_spec round 5
  (`docs/review_responses/T1.5-reconciliation.md`).
- Reviewed by prof-stats and prof-rl (T1.5), and next by the G1 board, which Hari signs.

It is then frozen together with `docs/env_spec.md` (`./h freeze add protocol`, T1.9) and tagged
`prereg-v1`. Before the freeze a change is an ordinary edit with review. After it, every change or
departure follows section 12.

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
  - from the reconciliation: D-0077, which supersedes D-0062 and amends D-0063, D-0064, D-0066 and
    D-0068;
  - from round 2: D-0063, D-0064, D-0066 and D-0068, as amended;
  - from round 1, unchanged: D-0059 and D-0060;
  - the lead's T1.7 decisions that the protocol implements: D-0071, D-0072, D-0073, D-0074 and D-0076.

  Each later decision supersedes or amends its predecessor and carries forward what it does not
  change. The chain goes back to D-0037 to D-0044.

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
| RQ1. How much of the naive-to-oracle gap do trained policies close, compared with prompted frontier language models and tuned OR heuristics? | Partly done. New only as the three-way comparison with logged budgets in a joint pricing-and-ordering store. Budgets are matched between the trained and classical arms; the language-model arms' smaller budget is stated (4.8) | H2 (primary), H1 |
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
- in the simulator the trained policy was trained in.

The test worlds are new in store, window and the store-level demand draw, and in nothing else
(section 11.2). No sentence claims anything about the training procedure as such, beyond these
policies, because no test with a checked error rate supports it (7.2, D-0062). No sentence claims
anything about stores outside the test set: three test stores support no such interval (7.2).

### H2 (primary; RQ1): trained beats tuned

- **Primary** (D-0071). H2 is the primary hypothesis.
  - It has 120 pairs, matched attempts and store-days, and a live prior in both directions, and it
    anchors H4.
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
- **C2.1 is also H4's nominal comparison** (8.4). It is computed once, here, and H4 reads its
  classification.
- **Headroom.** The Phase 2 pilot (10.1, D-0073) shows on dev worlds, before any tuning, how much of
  the gap a lightly tuned heuristic already closes. Its result changes the framing only, never the
  design (13.5).
- Prior: none in favour of `ppo`. In gym-invmgmt a tuned stochastic programme beats every learned
  policy, and in StoreBench the RL-trained model stays below a rule checklist (related_work sec. 5,
  item 3). Both directions are findings.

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
  - H3 replicates that in a different business: a grocery store with joint pricing and ordering,
    scored on held-out stores and windows. The paper presents it as a short replication paragraph and
    cites Shen as having answered the question.
  - If practice or code does not help here, the paper contrasts the result with Shen's. It names the
    change of business as a candidate reason, labelled exploratory.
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
- D-0070, which superseded D-0045, D-0065 and D-0069 (margins tied to elasticities, the Lerner rule
  in full, the elasticity sources and the draw);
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
| shift | the 12 test worlds with one family moved | as test | as test | 12 per level, 28 levels (section 8.1) | transfer study |

- **A parameter draw** is one draw from the calibration's stated uncertainty in that store-window's
  demand parameters (env_spec section 15.1, as T2.4 defines it), seeded from the world key as env_spec
  section 13 says. For elasticity, the draw is env_spec 5.2 step 4's ratio `r` on the chain-wide
  estimate (D-0070, which superseded D-0065 and D-0052). In short, and the spec governs: `data` and
  `weak` SKUs are drawn, by one truncation per SKU through a shared department score; band-edge and
  wrong-sign SKUs have `r = 1`.
- **What the draw reads.**
  - It comes from the one specification that T2.4 selects by its holdout criterion. T2.4 fixes that
    criterion by decision before the first elasticity run (env_spec 5.2, D-0070).
  - Its standard errors and correlations are env_spec 5.2 step 1's: the selected model's own
    covariance or posterior draws.
  - The fits with and without suspect stockout days, and the own-item against pooled estimates, do
    not enter the draw. They enter the calibration envelope of 8.2.
- **The margin band is fixed before any elasticity estimate exists** (env_spec 5.2, step 0; D-0070).
  - The band P30 that classifies elasticity sources, and that the 50% test of env_spec 5.2 uses, is
    the band recorded when the first registered run that computes any elasticity estimate starts.
  - Before that run, T2.5 may replace the G1 default only by a decision whose inputs are verified
    sources, never an elasticity output. Otherwise the run records "G1 default".
  - Any later change to P30 is a deviation under section 12. The source counts and the 50% result at
    the pre-registered band are then reported next to the new ones. P30 is never on section 12's
    list of values that are not deviations.
  - The integrity-auditor checks the order at G2: the band's record precedes the first elasticity run
    in the ledger. The lead enforces it at dispatch, by making T2.4's elasticity fit depend on T2.5's
    band decision or the "G1 default" record.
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
- **The limits are tied to the innermost shift levels** (env_spec 5.2, D-0070).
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
- **What the elasticity label means depends on env_spec 5.2's two cases** (D-0070). The paper says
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
| `heuristic` | per-SKU base-stock or (s,S) with newsvendor critical ratios that include spoilage, plus a price rule. The price rule can hold any allowed grid level as a static per-SKU price, as well as markdowns (T3.1; env_spec 5.2) | 30 attempts | at most `E` store-days per attempt, train worlds only | `tier1-v1`, `P_test` | 120 |
| `pto` | online demand estimate feeding a certainty-equivalent rolling plan (T3.2) | 30 attempts | at most `E` store-days per attempt, train worlds only | `tier1-v1`, `P_test` | 120 |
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

**The seal on shift and variant worlds is not enforced by the harness** (prof-rl r2).

- C14 flags non-official runs only when they declare `--worlds test`. No check or policy entry covers
  `--worlds shift`.
- Storing the shift configurations under the frozen test-worlds paths would not change that. C14
  reads the world family a run declares, not the files it loads.
- So a `tune`, `dev` or `smoke` run on a shift world would pass `./h check`. Closing that inside
  the harness needs a change to `tools/harness.py`, so that C14 treats `shift` like `test`. That is
  Hari's to make. The lead puts the question to him before G2.

Until then, three controls hold the seal, and the paper reports the third:

1. **The loader refuses.** Shift and S9 variant worlds load only when `HARNESS_RUN_KIND` is
   `official` (env_spec 16, item 16). T2.2 tests it, and also tests the guard itself (prof-rl r3):
   - an arm's own process cannot set or change the variable the loader reads. The arm runs as a
     separate process (4.7), and the runner sets the loader's view before the arm starts;
   - a scratch run outside `./h run exec` cannot load a shift or variant world.
2. **The files are frozen.** Shift and variant configurations are under the `test-worlds` freeze
   (T2.12), so check C6 fails if any of them changes.
3. **A named audit.** The integrity-auditor lists two things from the ledger:
   - every run with `worlds = shift` whose kind is not `official`;
   - every non-official run whose configuration hash matches a sealed shift or variant configuration.

   The audit runs at each `./h freeze add arm:*`, before T6.1 starts, and again before G6 (prof-rl
   r3). A leak into tuning would happen before an arm freezes, so the freeze-time audit catches it
   before any test result exists. Each list must be empty. The paper reports both counts. A non-empty
   list is a deviation (section 12), and the affected arm's tuning is examined for leakage.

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
  It then also adds `2 σ̂²_fit`, from three fits of attempt 0 with fitting seeds 0, 1 and 2, exactly as
  PPO adds its training term.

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
- **Development before attempt 0.** Every run an arm's author makes on train or dev worlds before
  attempt 0 (kinds `smoke` and `dev`) is a registered run. The budgets table (13.1) reports their
  count and store-days by kind, next to the tuning attempts.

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

### 4.4 Language-model arms

Sections 9.1 to 9.8 give the rules: models, information parity, context policy, fallbacks, prompt
tuning, the cost rule, practice and policy-as-code.

### 4.5 Anchors and bounds

- **`naive`.** The price is the list price (grid index 5, env_spec section 6) every day. Ordering is
  one-for-one replenishment in whole cases:
  - each SKU keeps a count `u`, which starts at 0;
  - on each day `t >= 1`, before ordering, `u` grows by day `t-1`'s sales in units. On day 0 it does
    not grow, because env_spec's initial pipeline already replaces the prehistory's demand (section 8);
  - the order is `n = floor(u / case_pack)` cases, and then `u` falls by `n * case_pack`;
  - capacity clipping applies as for every arm.

  The arm is deterministic and has no tuning.
- **`oracle`** is a reference policy, not a bound. It knows the world's true parameters, the day and
  the horizon, but not the shocks (env_spec 14.4). On full-size worlds its dynamic programme cannot be
  solved exactly, so it is a strong planner with privileged knowledge. It is an upper bound in
  expectation only on T3.3's small instances, where it is solved exactly. The paper never calls its
  value a bound.
- **`hindsight`** is an upper bound on every arm's profit on the same pair. Its reported value must be
  the solver's proven bound (env_spec 14.4): the proven optimum, or a dual bound. An incumbent
  solution without a proven bound is not reported as `hindsight`. An arm above it on any pair is a bug
  (10.6).
- **`oracle-list`** is the model-oracle with every price held at list (grid index 5), so only its
  orders are planned (D-0073). Like `oracle`, it is a reference policy, not a bound. T3.3 builds it from
  the same planner, with the same privileged knowledge, so that the two differ only in whether prices
  may move.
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
    also re-estimates `σ²_train` from the 10 final seeds' dev scores and reports both values.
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

## 5. What a run writes, and the metrics

### 5.1 The episode record

Every run that plays episodes writes `episodes.jsonl` in `$HARNESS_RUN_DIR`: one JSON object per
episode. The field names below are binding. Each value is an aggregate of env_spec's episode record
(section 14.3), which the runner reads after truncation. Arms never read it.

| Group | Fields |
|---|---|
| identity | `arm`, `run_id`, `campaign`, `world_id`, `world_family` (train, dev, test or shift), `shift_family` and `shift_level` (null if not shifted), `variant` (the S9 parameter ID and value under env_spec 12.1; null if none), `eval_seed`, `train_seed` (null unless the arm is trained), `privileged` (true only for `oracle`, `oracle-list` and `hindsight`) |
| outcome | `days_run` (always 180), `pricing_regime` (free or constrained, env_spec P47), `profit` (`J`), `revenue`, `cogs`, `spoilage_cost`, `disposal_cost`, `holding_cost`, `order_cost`, `lost_sales_penalty`, `terminal_adjustment`, `purchase_cost`, each as env_spec 14.3 defines it. The code asserts env_spec 14.3's profit identity, cash identity and the link between them |
| operations | `demand_units` (true demand, capped as env_spec 5.2 says), `sales_units`, `lost_units`, `sku_days`, `stockout_sku_days` (SKU-days with `lost_units > 0`), `received_units`, `spoiled_units`, `price_change_sku_days` (SKU-days whose price index differs from the day before; day 0 is compared with the prehistory's list price), `above_list_sku_days` (SKU-days priced above list), `median_sku_price_changes_per_week` (each SKU's price-change days divided by its weeks, then the median over SKUs), `peak_stock_value` and `mean_stock_value` (end-of-day on-hand at true unit cost, summed over SKUs; the maximum and the mean over days) |
| validity | `price_clips`, `order_clips` (SKU-days clipped, env_spec section 6), `fallback_days_parse`, `fallback_days_refusal`, `fallback_days_timeout`, `fallback_days_transport`, `fallback_days_exception`, `fallback_sku_fields` (section 9.4), `notes_truncations` |
| model calls | `api_calls`, `input_tokens`, `output_tokens`, `cost_usd`, `served_model_mismatches` (arms that call a model) |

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
- This rule reads only T3.3's validity checks, never an arm's score. T3.3 records the outcome as a
  decision.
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
- for arms that call a model: fallback counts by type, served-model mismatches, `api_calls`, tokens and
  `cost_usd` per episode;
- for every arm, from the ledger: tuning attempts used, store-days used, and, for language-model arms,
  total tuning tokens and cost.

### 5.6 The pricing share (secondary, D-0073)

Under env_spec 5.2, list price is every SKU's static optimum at nominal, so whatever pricing is worth
here is dynamic: markdowns against spoilage and overstock, and draws away from the point estimate. The
pricing share measures how much of the gap that is.

- **Per pair:** `PS(w,s) = (J(oracle,w,s) - J(oracle-list,w,s)) / D(w,s)`. Equivalently,
  `PS = 1 - NS(oracle-list)`.
- **Summary:** the mean and the IQM over pairs, with the descriptive bootstrap of 7.3.
- **Where it is measured:**
  - on the dev evaluator's 30 dev pairs, in the Phase 2 pilot (10.1);
  - on `P_test`, in `tier1-v1`.
- **The rules of 5.4 apply:** `D(w,s) <= 0` makes the pair undefined, and small gaps are listed.
- **It can be negative.** The model-oracle is a reference, not an optimum, so the list-price oracle can
  beat it on some pairs. Such values are reported as they are.
- **It is a pricing claim,** so S10's three-way split by elasticity source goes beside it.
- It is secondary. It decides nothing about any hypothesis. The only rules that read it are the
  framing rules of 13.5, and they read only its dev pilot value.

## 6. Seeds and sample sizes

| What | Seeds | Why |
|---|---|---|
| Test evaluation, arms without model calls | 0 to 9 on each test world (120 pairs) | CPU cost is small, and the confirmatory test (7.2) treats pairs as its units, so 120 pairs give H2 and H4 their precision. Ten keeps the oracle and hindsight runs over 28 shift levels feasible |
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

**The scope: these trained policies** (prof-stats N-B1, D-0062).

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
    factor of about 0.8, so `s*` intervals are too narrow.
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

**Confirmatory.** Each family's `α` is 0.025 divided by its `k`.

| Family | Comparisons | Pairs | `k`; one-sided `α` |
|---|---|---|---|
| H2 (primary) | C2.1 `ppo` against `heuristic`; C2.2 `ppo` against `pto` | `P_test` | 2; 0.0125 |
| H1 (secondary family) | C1.A, C1.B (C1.C): `ppo` against each `llm-X` | `P_LLM` | intersection-union; 0.025 |
| H3 | C3.1 `llm-A-practice` against `llm-A`; C3.2 `pac-A` against `llm-A`; (C3.3 `pac-B` against `llm-B`) | `P_LLM` | 2 or 3; 0.0125 or 0.0083 |
| H4 | for each of the 9 family-directions, the slope test and the outermost-level test (8.4); condition 1 is C2.1 | `P_shift` | 9; 0.0028 |
| H5 | C5.1 `sft-small` against `sft-base`; C5.2 `sft-small` against each `llm-X` (intersection-union) | `P_LLM` | 2; 0.0125 |

- **Order.** H2 is the primary family and is reported first. H1 is a confirmatory secondary family,
  at its own `α`, reported after it (D-0071). The rows above are in reporting order.
- The number of confirmatory tests is 2 + (2 or 3) + (2 or 3) + 18, plus (1 + the number of prompted
  models) if the stretch tier runs. The paper states the number that ran.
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
- **The split is required for every claim about pricing.** That covers any sentence that attributes an
  arm's advantage to its prices, every result of the elasticity family, S8, and the
  price-plausibility label. Each such claim appears with S10's three-way split beside it. A pricing
  claim that holds for one source only says so.
- **S8** (pricing regime, env_spec P47): every frozen tier-1 arm (`naive`, `heuristic`, `pto`, `ppo`,
  `pac-A`, `pac-B`, `oracle`, `hindsight`) is run again on `P_test` under the constrained regime, inside
  campaign `tier1-v1`. Reported: each arm's NS under both regimes, and S1's comparisons under the
  constrained one. The arms are not retuned for it. It shows how much of each arm's score depends on
  daily or above-list prices.
- **S9** (operating costs at the top of their ranges): every frozen tier-1 arm on the 12 test worlds
  with seeds 0 to 4, with one parameter at a time at its upper range end:
  - holding rate P31 = 0.40;
  - order fee P32 = 1.00;
  - perishable minimum case P42 = 12;
  - disposal cost P45 = 0.10.

  These worlds are built and sealed with the shift worlds at G2, and run in `shift-v1`. They answer
  "what happens to the ranking if a cost doubles".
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
  sentence generalises from these policies to the training procedure (7.2, D-0062).
- Every number appears with its interval, the number of pairs and, for PPO, the 10 seed values.

**Why `δ` = 0.05.** It is 5% of the profit improvement a perfect-knowledge planner gets over the naive
rule. That is a judgement, made before any data, of the smallest gain for which a retailer would
change systems. It is not derived from data. prof-or may revise it before the freeze. It is used in
the equivalence wording, in H4's condition 3 and in the flatness rule (4.3).

### 7.7 The analysis code

- The stats-analyst writes and tests the analysis code on dev-world runs before the first official
  test run. The tests include the test of 7.2 on constructed inputs whose answer is known:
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

### 7.8 What H1 can detect (prof-stats M7)

**Recorded at the end of T4.4,** before any language-model test run, for each prompted model `X`:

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
- That makes 28 shift levels.
- H4's nine family-directions are elasticity, demand level, shelf life and unit cost, each down and
  up, plus lead time up.
- Lead time has no down direction. The shortest lead time in env_spec's default classes (P38) cannot
  be shortened.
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
  direction.
- **For elasticity**, take each SKU that the simulator draws, of source `data` or `weak` (env_spec 5.2). For each,
  in each direction, take the widest of three things:
  1. the 95% sampling interval of the fitted elasticity, as a ratio to its point estimate;
  2. the range between the fits with and without suspect stockout days;
  3. the range between the own-item and the department-pooled estimates.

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
- **For lead time, shelf life and unit cost**, the envelope is T2.5's assumption range, as a ratio to
  the nominal value, or in days for lead time.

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

**The label.** Each level is labelled "inside" or "beyond the calibration envelope".

- The label measures statistical and modelling spread only. M5's prices are not randomised, so a
  level inside the envelope can still be far from the truth.
- The paper therefore says "beyond the statistical calibration envelope", and never "plausible" or
  "implausible".
- Every break-even is reported with its label.

### 8.3 What changes in a shifted world

- **What changes** is env_spec section 12's, from the first prehistory day on (D-0032 option (c)).
  A shift world uses its base test world's key for parameter draws and shocks (env_spec 13, D-0070).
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
  mean is below zero, at `α = 0.025/9`.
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
- **Summary:** "Of the nine family-directions, H4 was supported for `<n_H4>`. By category, `<n_B>`
  showed a break-even within the range, `<n_N>` none within the range, `<n_R>` a reverse crossing,
  `<n_U>` no advantage at zero shift and `<n_M>` a non-monotone curve." The counts are then given for
  each of the three groups of 8.3:
  - the three family-directions visible at day 0;
  - the two visible during the episode;
  - the four visible only through price moves, or never.
- **Labels.** Every location `s` carries its two labels: inside or beyond the statistical calibration
  envelope (8.2), and inside or outside the train-world spread (3.5).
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
- It is evaluated on `P_shift` at that level.
- Transfer gap = `IQM(ppo-ref) - IQM(ppo)` at that level, with bootstrap intervals (7.3).

### 8.9 Does each shift bite? (T6.4)

At each family's outermost levels, the paper reports the oracle's mean price and mean order quantity
relative to nominal. A family that changes neither is reported as "did not change the oracle's
behaviour". It is never dropped.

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
| some SKU fields unusable, or some values clipped | as env_spec section 14.2 says | `fallback_sku_fields`, `price_clips`, `order_clips`, from env_spec's counts |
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
  The cost pilot's 30-day episode (T4.3) uses it and is not an attempt.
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

**The projection.** T4.3 measures, for each model, the cost per simulated day (one 30-day dev episode)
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
  with `llm-A`'s frozen prompt.
- After each episode there is one reflection call. Its prompt is fixed before the first practice
  episode and is not tuned. Its input is the wrapper's end-of-episode summary and the current
  playbook. Its output is the new playbook, at most 2,000 tokens.
- The sixth playbook is frozen with `arm:llm-A-practice`.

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

- **Before any elasticity estimate:** the margin band P30 is recorded, by T2.5's decision or as the
  "G1 default", before the first registered run that computes an elasticity estimate starts (3.5). The
  integrity-auditor checks this order at G2.
- **The Phase 2 pilot, before any tuning** (D-0073). It is the cheapest experiment that could show
  the study has little to find.
  - **When.** After T3.1 (the heuristic) and T3.3 (the oracle and `oracle-list`) deliver code that has
    passed review, and before T3.5 and any T3.6 tuning loop.
  - **What.** Registered dev runs on the dev evaluator's 30 pairs (6 dev worlds, seeds 1000 to 1004):
    - `naive`, `oracle` and `oracle-list`;
    - `heuristic` at attempt 0, then attempts 1 to 5 under 4.2's rules. These are the first five of
      its 30 attempts, not extra ones. Its loop continues from attempt 6 in T3.6, so the budgets stay
      matched.
  - **What it gives.** Two numbers, recorded with their run IDs:
    - the pricing share on dev, `PS_dev` (5.6);
    - the heuristic's dev score after attempt 5, `NS_dev(heuristic)`, the mean NS of its kept version
      on the evaluator.
  - **What each result triggers**, fixed now:
    - **always:** both numbers are reported in the paper as a dev-world pilot;
    - **if `NS_dev(heuristic) >= 0.9`:** the paper says that a lightly tuned heuristic closed most of
      the gap on dev worlds, so H2 had little headroom, and the abstract says so (13.5);
    - **if `PS_dev <= 0.1`:** the paper calls itself an ordering study with markdowns, and the
      abstract says so (13.5, D-0074).

    The thresholds 0.9 ("near 1") and 0.1 ("near zero") are judgements made before any data.
  - **What it never triggers.** No pilot result may change any of these, before G2 or after it:
    - the simulator;
    - the margin band P30;
    - the shift grid;
    - the arms, their budgets, the hypotheses or the analysis.

    Reshaping the store after seeing how much room a learner has would be a forking path at the level
    of the environment. A simulator change after the pilot needs an independent cause, such as a bug
    or an exploit found by the tests or the red team. It is recorded in a decision that states the
    pilot's results were known, and the board reviews it.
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
  any widening of the shift grid, the shift seed count, `P_LLM`, and the stretch tier's memo values.
  The paper still lists each of them in its design table.
- **The margin band P30 is not on that list.** Once the first elasticity-estimating run has started,
  any change to it is a deviation. The source counts and the 50% result at the pre-registered band
  are then reported next to the new ones (3.5, env_spec 5.2 step 0).

## 13. What is reported regardless of outcome

### 13.1 Always reported

- all arms, all seeds and all worlds;
- the tuning budgets table: attempts, store-days, tokens and cost, with pre-attempt development runs
  by kind (4.2);
- the matched-and-unmatched table of 4.8;
- the elasticity sources (env_spec 5.2, D-0070):
  - the count of SKUs from each source (`data`, `weak`, `edge_inelastic`, `edge_elastic`,
    `wrong_sign`) by shelf-life class, at the margin band recorded before any estimate existed (3.5),
    and under every specification T2.4 fitted;
  - the precision limit `s_max` that separates `data` from `weak`, as the parameter file records it;
  - env_spec 5.2's three fixed sentences: the first or the second, as the 50% threshold decides, and
    the third, which goes beside the truncated-mass figure (3.5);
  - the S10 three-way split, beside every claim about pricing (7.5);
- the two counts of the shift-seal audit (4.1), expected to be zero;
- the Phase 2 pilot's two numbers, `PS_dev` and `NS_dev(heuristic)`, with their run IDs (10.1), and
  the pricing share on `P_test` (5.6, S11);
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
  - the language-model arms have few episodes, and a smaller tuning budget than PPO (4.8);
  - the store has no cash constraint (env_spec section 17, item L18), so the paper reports stock value
    instead;
  - every other modelling shortcut listed in env_spec section 17;
  - the robustness options and cost sensitivities not run (S8 and S9 cover the rest):
    - FIFO picking share P43;
    - the lost-sale penalty P44;
    - leftover stock below cost, P46;
    - the lower ends of every cost range;
  - which arms were frozen after other test results existed.

### 13.2 The abstract's first sentence, fixed now for each of H2's outcomes

These sentences are written before any result exists (T1.7 memo, section D), so that none is chosen
after seeing the outcome. The angle-bracketed fields are filled from claims. Each arm's outcome is the
classification of 7.6: ahead, behind, or not distinguished.

- **H2 holds** (ahead of both classical arms): "Under equal, logged tuning budgets, these trained
  policies closed more of the naive-to-oracle gap than both a tuned base-stock heuristic and a
  predict-then-optimise planner, on held-out store-windows of a simulated grocery store (`<Δ̄_heur>`,
  interval `<lo>` to `<hi>`; `<Δ̄_pto>`, interval `<lo>` to `<hi>`)."
- **H2 fails: a classical arm is ahead** (either "classical arm ahead" test rejects at 0.0125). The
  abstract leads with it: "Under equal, logged tuning budgets, the tuned `<arm>` closed more of the
  naive-to-oracle gap than these trained policies, on held-out store-windows of a simulated grocery
  store (`<Δ̄>`, interval `<lo>` to `<hi>`)."
  - If both classical arms are ahead, both are named, the larger difference first.
  - RQ3 is then reported through categories R and U (8.5), and the transfer study is described as a
    robustness comparison of the arms.
- **H2 is not distinguished** (no classical arm ahead, and these policies not ahead of both): "Under
  equal, logged tuning budgets, these trained policies were not distinguished from `<the tuned
  heuristic | the planner | either tuned classical arm>`, on held-out store-windows of a simulated
  grocery store (`<Δ̄>`, interval `<lo>` to `<hi>`)."
  - Where the policies are ahead of one classical arm, the sentence adds "and were ahead of `<arm>`
    (`<Δ̄>`, interval)".
  - The second sentence then gives the equivalence result: either "the difference was established to
    lie within `<δ>`", or "the design could not establish whether the difference lies within `<δ>`".
    The paper says plainly what was not shown.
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

- **The scope the title rests on: these trained policies** (D-0062). Every confirmatory claim is about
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

Each rule reads only quantities fixed before any test result: the dev pilot of 10.1, and the source
counts recorded at G2. None of them changes the design, the arms, the tests or the simulator. They
change only what the paper says first.

- **Little headroom** (D-0073). If the pilot's `NS_dev(heuristic) >= 0.9`, the abstract's first
  sentence is preceded by: "On development worlds, a lightly tuned heuristic already closed most of
  the naive-to-oracle gap (`<NS_dev>`), so little headroom was left for learning."
- **Little pricing value** (D-0073, D-0074). If the pilot's `PS_dev <= 0.1`, the paper calls itself
  an ordering study with markdowns. The abstract says: "In this store, pricing accounted for
  `<PS_dev>` of the naive-to-oracle gap on development worlds, so the study is in effect one of
  ordering with markdowns."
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

## 14. What depends on the calibration data source

Whether M5 can be used is open under Q-020 (D-0026).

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

| Item | v0 | Now | Status | Why | Decision |
|---|---|---|---|---|---|
| Primary hypothesis | H1, PPO against "the best prompted model" | H2, PPO against each tuned classical arm; H1 a confirmatory secondary family, against each prompted model | changed at T1.7 | the T1.7 memo (seq 410): H1's support is the expected result; H2 has 120 pairs and matched budgets | D-0071, D-0077 |
| H3's standing | confirmatory | reported as a replication of arXiv 2612.10154; S2 secondary | changed at T1.7 | the T1.7 memo, E2 | D-0072, D-0077 |
| List-price oracle and pricing share | none | `oracle-list`; PS = 1 - NS(oracle-list), secondary (5.6) | new at T1.7 | the T1.7 memo, B | D-0073, D-0077 |
| Phase 2 pilot | none | before any tuning, with triggers that change only the framing (10.1) | new at T1.7 | the T1.7 memo, B | D-0073, D-0077 |
| Framing rules | none | 13.5 | new at T1.7 | the T1.7 memo, E5 | D-0074, D-0077 |
| Abstract sentences per outcome | none | 13.2 | new at T1.7 | the T1.7 memo, D | D-0077 |
| Scope-cut order | none | 10.9 | new at T1.7 | the T1.7 memo, C | D-0076, D-0077 |
| Confirmatory statistic and test | difference of IQMs, stratified bootstrap | mean paired difference over per-pair seed means; sign-flip test on the raw mean | replaced in round 1 | exact error rate at 1-2 seeds per world (prof-stats B1, M4) | D-0077 |
| Generalisation beyond the test stores | two-level bootstrap | none claimed; per-store table | replaced in round 1 | three clustered stores support no such interval (prof-stats M2) | D-0077 |
| Training-procedure wording | not stated | none: every claim is about these trained policies; seed values shown, not tested | changed in round 2 | v1.1's two-test rule had a size of about 0.055 (prof-stats N-B1) | D-0077 |
| The test's statistic and null | studentised mean, "exact" | raw mean; the sharp null stated; skew direction stated | corrected in round 2 | prof-stats N-M1 | D-0077 |
| Title rule's scope | not stated | these trained policies (13.4) | fixed in round 2 | prof-stats N-B1 | D-0077 |
| H4's practical-size condition | none | C2.1's estimate at least `δ`; support means "fell below `δ`" | new in round 2 | prof-stats N-M3 | D-0063 |
| Envelope over SKUs; extension | maximum; replace levels | median over drawn SKUs; keep levels and add beyond | changed in round 2 | prof-stats N-M4 | D-0063 |
| Prompt guard | none | the fresh-dev guard against attempt 0; bias toward H1 stated | new in round 2 | prof-stats N-M2 | D-0064 |
| End-game across windows | train-window ends | every published window end, every arm; the T2.9 probe gates tuning | extended in round 2 | prof-rl r2 | D-0066 |
| Seal on shift and variant worlds | assumed | loader, freeze and ledger audit; harness change asked of Hari | new in round 2 | prof-rl r2 | D-0068 |
| Margin band before elasticity estimates | not stated | P30 recorded before the first elasticity run; a later change is a deviation; checked at G2 | new in round 2 | env_spec 5.2 step 0, T1.6 r3 R2 | D-0068 |
| Elasticity source split | none | three ways (data, weak, edge), beside every pricing claim | new in round 2 | env_spec T1.6 r3 R3 | D-0068 |
| H2's falsifier | "not applicable" | defined, both directions reported | replaced | every hypothesis needs a result that counts against it | D-0077 |
| Smallest difference of interest | none | `δ` = 0.05 NS | new | equivalence wording, H4's condition 3, flatness | D-0077 |
| Multiplicity | no correction | Bonferroni within families, none across; secondary count stated, no "ahead" for secondary results | replaced | each family answers one question (prof-stats M6) | D-0077 |
| Bootstrap | 10,000 resamples | 20,000, seed 20261223, descriptive only | replaced | | D-0077 |
| Monte Carlo error | not stated | second seed 20261224; unstable results flagged | new in round 1 | prof-stats m3 | D-0077 |
| H1's detectable difference | not stated | recorded at T4.4's end (7.8) | new in round 1 | prof-stats M7 | D-0077 |
| Missing episodes | complete-case | complete-case plus two imputations (S5) | extended in round 1 | prof-stats M5 | D-0077 |
| Number of comparisons | "stated in the paper" | 7.5 | closed | | D-0077 |
| Title | PLAN.md: it changes if a tuned heuristic beats every learner | 13.4 | made precise | | D-0077 |
| Normaliser | open | model-oracle, a reference policy; hindsight if the oracle fails T3.3's checks; never changed afterwards | closed by rule | the rule reads validity checks, not scores | D-0059 |
| Cash floor | open, "decided with prof-or" | none (adopts D-0033); stock value reported | closed | section 5.3 | D-0059 |
| H4's nominal comparison | not stated | C2.1 only | fixed in round 1 | prof-stats B2 | D-0063 |
| H4's conditions | point-estimate crossing | per-pair slope test; outermost level below `δ` | replaced in round 1 | prof-stats M1, M3 | D-0063 |
| Shift families and levels | five families with 2 to 5 levels, ranges from the calibration's uncertainty | 8.1 grid plus the widen-only rule of 8.2 | replaced | related_work sec. 5, item 4; prof-advisor's T1.2 r2 | D-0063 |
| Calibration envelope | "the calibration's uncertainty" | defined in 8.2 | defined in round 1 | prof-stats M10 | D-0063 |
| "Spoilage rate" family | spoilage rate x1.5 and x2 | shelf-life divisor, both directions | renamed | spoilage is deterministic in env_spec | D-0063 |
| Cost family | "unit cost" | books that misstate the unit cost | renamed in round 1 | env_spec r1 P3 | D-0063 |
| Visibility groups | two | three | changed in round 1 | env_spec r1 P1 | D-0063 |
| RQ3 outcome categories | none | B, N, R, U and M, with fixed sentences | new | the lead's brief; the reverse crossing from prof-advisor's T1.2 r2 | D-0063 |
| Train-world spread | not stated | draws truncated inside the innermost shift level; levels labelled for spread | new | RQ3 must measure transfer, not interpolation | D-0063 |
| Shift timing | not stated | D-0032 option (c) adopted | new | 8.3 | D-0063 |
| Transfer reference | "PPO retrained inside each shifted family" | outermost level of each family-direction, 3 seeds | made precise | secondary; bounded compute | D-0063 |
| LLM transfer grid | "reduced grid if the budget requires" | the LLM transfer set (8.10), the first cut | closed | | D-0063 |
| Train worlds | 24 | 36 (6 stores, 6 windows) | replaced | every window that meets env_spec's `R_ref` constraint is used | D-0068 |
| Stores | 6 train and dev, 3 test, 1 reserve | the same counts, by hash order within state | confirmed, made reproducible | a test store in each state | D-0068 |
| Dev and test worlds | 6; 12 | 6; 12 = 3 stores x 2 windows x 2 draws | confirmed | | D-0068 |
| Store and SKU rule; SKU positions | open | 3.2 to 3.4 | closed | fixed before any data are seen; meets env_spec sections 10 and 18 | D-0068 |
| Leakage and the split test | one assertion | L1 to L4 and six assertions | extended in round 1 | prof-stats M9 | D-0068 |
| SKUs per store | 50 | 50 | confirmed | PLAN.md says about 50; prompt cost grows with the SKU count; five strata of ten | D-0068 |
| Tuning attempts for heuristic, pto and ppo | 30 each | 30 each, with an equal store-day budget `E` per attempt | confirmed, made comparable | parity in attempts and in simulator use | D-0066 |
| Keep rule | a band from three evaluations | paired thresholds per arm (4.2) | replaced in round 1 | prof-stats M8 | D-0066 |
| PPO training seeds | 5, or 10 if the SD is above 0.05 | 10, fixed | replaced in round 1 | prof-stats m6, prof-rl major | D-0066 |
| Flatness | signed difference, between-seed band | absolute difference below `δ/2`, with a direction | replaced in round 1 | prof-rl B1 and major | D-0066 |
| State between episodes | not stated | a fresh arm per episode, order-invariance test | new in round 1 | prof-rl B2 | D-0066 |
| Evaluation seeds | 10 per world | 0 to 9 | confirmed | section 6 | D-0066 |
| Checkpoint, early stopping, evaluation action | not stated | final checkpoint; none; the mode | new | closes forking paths | D-0066 |
| Order of freezing | "before the arm's test run" | every arm frozen before any test run (10.1) | made stricter | stops one arm's test results reaching another's tuning | D-0066 |
| Reproduction tolerance | open | 10.8 | closed | | D-0066 |
| Retries | "may be retried" | 10.4; timeouts never count | closed | prof-stats M5 | D-0066, D-0064 |
| Fine-tuning budget | "set in the T5.1 memo" | the rule in 4.6 | closed by rule | the tier is decided at G4 (D-0011) | D-0066 |
| Prompt attempts | 8 per model | the baseline plus 8, kept on any paired improvement | confirmed; keep rule changed in round 1 | prof-rl major | D-0064 |
| Designer knowledge | not stated | every designer may know env_spec 5.1's form (4.8) | new in round 1 | prof-rl major | D-0064 |
| Practice episodes | 5 | 6 | replaced | one per dev world | D-0064 |
| Policy-as-code | 30 iterations; who edits open | 30 iterations; a scripted API loop with model A | closed | logged, reproducible, bounded cost | D-0064 |
| pac-B | "if budget allows" | the cost rule, step 2 | closed | | D-0064 |
| LLM subset | 6 worlds x 2 seeds | 24 pairs to start, cut by 9.6 | replaced | H1's precision comes first | D-0064 |
| Context policy | open | 9.3 | closed | env_spec 14.2 leaves it to the protocol | D-0064 |
| Invalid-output fallback | open | env_spec 14.2 (D-0034); call-level handling in 9.4 | closed | env_spec owns action validity (D-0043) | D-0064 |
| Price plausibility, pricing regime, cost sensitivities | not stated | S6 label, S8 and S9 registered; the rest declined (13.1) | new in round 1 | env_spec r1 P6, P7 | D-0060 |
| Heuristic's price rule | markdowns | any allowed grid level as a static price, plus markdowns | extended in round 1 | env_spec r1 P5 | D-0060 |

## 16. Reconciliation with `docs/env_spec.md` (T1.6)

Under D-0043, `docs/env_spec.md` owns how the simulator works: the order of events, the state, the
observation's contents, action validity and clipping, costs and accounting. This protocol owns the
experiment: arms, shift families and their levels, splits, seeds, metrics, budgets and analysis. Each
cites the other and does not restate its values.

### 16.1 Points of the spec this protocol relies on

| env_spec | Used here for |
|---|---|
| section 5.1, inverse-CDF coupling, and section 13, seeds | paired comparisons on the same shocks (0, 7.2); independence of pairs (7.2) |
| section 5.2, margins tied to elasticities, elasticity sources and the Lerner rule in full (D-0070, which superseded D-0045); the draw: one truncation per SKU through a shared department score, loaded by the fitted item-department correlation (D-0070, which superseded D-0065, D-0069 and D-0052) | 3.5, 8.1, 8.2 |
| section 11, item 5: the calendar date is observable (D-0053) | 4.7 |
| section 7 and 14.3, reward, accounting and the episode totals (D-0046) | 5.1 |
| section 9, truncation, and D-0033, no cash floor | 5.3 |
| section 10, observation and fixed SKU positions (D-0047); section 11, what the agent cannot see and when shifts show | 3.4, 9.2, 8.3, 11.2 |
| sections 6 and 14.2, clipping, the per-SKU fallback (D-0034) and the pricing regime (P47) | 9.4, S8 |
| section 12, how each shift factor acts (D-0032 option (c)) | 8.1, 8.3 |
| section 14.4, the privileged channels and what each bound is | 4.5, 5.4 |
| section 14.5, the arm view | 4.3, 4.7 |
| section 12.1, variant worlds (D-0061); section 16, item 16, the loader seal | S9, 5.1; 4.1 |
| P01 `N` = 50, P02 `T` = 180, P04 `H`, P08 `R_ref`; P31, P32, P42, P45 | 3.3, 3.4, 9.3; S9 |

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
