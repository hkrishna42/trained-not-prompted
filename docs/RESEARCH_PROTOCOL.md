# Research protocol (pre-registration)

**Status: v1, candidate for G1.** Written by protocol-author in T1.5 from draft v0, on 23 December
2026 (UTC). Reviewed by prof-stats and prof-rl (T1.5), then by the board at G1, which Hari signs. It is
then frozen together with `docs/env_spec.md` (`./h freeze add protocol`, T1.9) and tagged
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
- Decisions filed with this version: D-0037 to D-0042, and D-0044, which supersedes D-0042 after the lead's D-0043.

## 0. Notation

| Symbol | Meaning |
|---|---|
| `a`, `w`, `s`, `k` | arm, world, evaluation seed, training seed (PPO and other trained arms only) |
| pair `(w,s)` | a world and an evaluation seed. Every arm faces the same demand shocks on a pair (env_spec sections 5 and 13) |
| `J(a,w,s)` | episode profit: field `profit` of the episode record (section 5.1). For PPO, `J(ppo,k,w,s)` |
| `D(w,s)` | `J(oracle,w,s) - J(naive,w,s)`, the normalising gap |
| `NS(a,w,s)` | `(J(a,w,s) - J(naive,w,s)) / D(w,s)`. Not clipped. Undefined when `D(w,s) <= 0` (section 5.4) |
| `P` | a set of pairs. `P_test`: the 12 test worlds with seeds 0 to 9 (120 pairs). `P_LLM`: the language-model subset (section 6, cut by 9.6). `P_shift(f,m)`: the 12 test worlds moved to level `m` of family `f`, with the shift seeds (section 8.7) |
| `IQM(a;P)` | `scipy.stats.trim_mean(x, 0.25)`, where `x` holds every `NS` value of arm `a` on `P` (for PPO, every training seed too) |
| `Δ(a,b;P)` | `IQM(a;P) - IQM(b;P)`, both on the same pairs |
| 95% interval | 2.5th to 97.5th percentile of the bootstrap distribution (section 7.2) |
| adjusted interval, `k` comparisons | `100 * 0.025/k` to `100 * (1 - 0.025/k)` percentiles (Bonferroni) |
| `δ` | 0.05 NS units, the smallest difference of interest (section 7.6) |

## 1. Research questions and hypotheses

| RQ (PLAN.md sec. 2) | Status in `docs/related_work.md` (T1.2) | Hypothesis |
|---|---|---|
| RQ1. How much of the naive-to-oracle gap do trained policies close, compared with prompted frontier language models and tuned OR heuristics? | Partly done. New only as the three-way comparison with matched, logged budgets in a joint pricing-and-ordering store | H1 (primary), H2 |
| RQ2. Does practice, or writing the policy as code, change the picture compared with prompting day by day? | **Done as worded** (shen2026vendingprograms, arXiv 2612.10154) | H3 |
| RQ3. How does each arm's advantage change as the test simulator is shifted, and where is the break-even against the tuned heuristic? | Partly done. New as a graded sweep with per-level results that locates a break-even, with LLM arms | H4 |
| RQ4 (stretch). Can a small open model, RL-fine-tuned in the simulator, beat its untrained self and larger prompted models? | Partly done | H5 |

Each hypothesis states its claim, its comparisons, the pairs it uses, when it is supported and what
counts against it. Support always means an interval that excludes zero in the stated direction.
Support for a hypothesis does not rule out explanations other than the one it names; section 11.2
lists the rivals and the check for each.

### H1 (primary; RQ1): trained beats prompted

- **Claim.** The trained policy (`ppo`) closes more of the naive-to-oracle gap than each prompted
  language-model arm, on the test worlds.
- **Comparisons.** `Δ(ppo, llm-X; P_LLM)` for every prompted arm `llm-X` that runs (two or three
  models, named at G1 under D-0006 and D-0015).
- **Supported** if every 95% interval lies above zero. This is an intersection-union rule: H1 holds
  only if it holds against each model, so no multiplicity adjustment is needed.
- **Counts against.** An interval that includes zero (not supported against that model), or lies
  below zero (that model is ahead of the trained policy, and the paper says so with the model ID and
  date).
- **Why "each" and not "the best".** Choosing the best model after seeing test scores is a forking
  path. Requiring the trained policy to beat each model is the same claim, with no choice left.
- **If the cost rule reaches its last cut** (9.6, step 6: six pairs per arm), H1 is reported as
  descriptive only, and is labelled so wherever it appears.
- Novelty: that prompted LLMs fall short of rules in store simulators is established (related_work,
  RQ1). H1 is new only as part of the three-way comparison.

### H2 (confirmatory; RQ1): trained beats tuned

- **Claim.** `ppo` closes more of the gap than each tuned classical arm.
- **Comparisons.** `Δ(ppo, heuristic; P_test)` and `Δ(ppo, pto; P_test)`. Adjusted intervals with
  `k = 2`.
- **Supported against an arm** if its adjusted interval lies above zero.
- **Counts against.** An adjusted interval that includes zero: no difference established. One that
  lies below zero: "the tuned `<arm>` beats the trained policy". That is a headline finding, reported
  as section 13.2 prescribes, and it triggers the title rule (13.4).
- **Practically equivalent** if the adjusted interval lies inside `(-δ, δ)`.
- Prior: none in favour of `ppo`. In gym-invmgmt a tuned stochastic programme beats every learned
  policy, and in StoreBench the RL-trained model stays below a rule checklist (related_work sec. 5,
  item 3). Both directions are findings.

### H3 (confirmatory; RQ2 as PLAN.md words it): practice and policy-as-code

- **Claim.** Practice and policy-as-code each improve a language model over day-by-day prompting.
- **Comparisons**, all on `P_LLM`: `Δ(llm-A-practice, llm-A)`, `Δ(pac-A, llm-A)`, and
  `Δ(pac-B, llm-B)` if pac-B runs. Adjusted intervals, `k` = the number of these that run (2 or 3).
- **Supported** for a comparison if its adjusted interval lies above zero. **Counts against**: it
  includes zero or lies below it.
- **Novelty: answered.** RQ2 as worded has been done, in a vending business, by
  shen2026vendingprograms (arXiv 2612.10154; related_work, RQ2 section). There, practice lifts a cold
  agent, and whether a written program beats the same model playing live depends on the model that
  wrote it. H3 is therefore a replication in a different business: a grocery store with joint pricing
  and ordering, scored on held-out stores and windows. The paper cites it as such.
- **Wording.** This protocol keeps RQ2 and H3 as PLAN.md words them. The lead and Hari decide RQ2's
  wording at T1.7.
- **Candidate narrower question** (from related_work, RQ2 section), for T1.7:

  > On held-out stores and windows, and in shifted worlds, rather than on new seeds of the business
  > it practised in, does a practised or policy-as-code language-model arm close more or less of the
  > naive-to-oracle gap than a PPO policy and a tuned heuristic given equal, logged tuning budgets?

  The comparisons that would answer it are pre-registered now as secondary set S2 (section 7.5), so
  adopting it needs no new runs. If T1.7 adopts it before the freeze, S2 becomes confirmatory with
  adjusted intervals (`k` = the number of S2 comparisons) and this section is edited accordingly. If
  not, S2 stays secondary.

### H4 (confirmatory; RQ3): the break-even under shift

- **Unit.** A family-direction `(f,d)`: one shift family moved in one direction. There are nine in
  H4 (section 8.1).
- **Curve.** `A_j = Δ(ppo, heuristic; P_shift(f, m_j))` for `j = 0` (no shift) to the outermost level.
  The reference arm is `heuristic`, as RQ3 words it. The same analysis against `pto` is secondary (S4).
- **Supported for `(f,d)`** if all three hold:
  1. the advantage exists without shift: the 95% interval of `A_0` lies above zero;
  2. it declines: the slope of `A_j` on shift size (8.4) has an adjusted interval (`k = 9`) below
     zero;
  3. it reaches zero inside the range: the curve falls in category B (8.5).
- **Counts against.**
  - The slope interval includes zero or lies above it: the advantage did not decline.
  - No crossing inside the range: category N, reported with the sentence fixed in 8.6.
  - No advantage at zero shift: categories R or U. The break-even is then undefined, and the curve
    and any reverse crossing are reported (8.5, 8.6).
- **Summary.** The paper reports how many of the nine family-directions fall in each category. It
  makes no claim that "H4 holds overall" beyond those counts.
- **Prior.** In pricing and inventory, a policy built on a moderately wrong model often loses little.
  The nearest retail precedent tested two levels per family and found no break-even (related_work,
  RQ3 section and sec. 5, item 4). "No break-even within the pre-registered range" is therefore a
  likely and acceptable outcome. Its wording is fixed in 8.6.

### H5 (stretch; RQ4): the fine-tuned small model

- Runs only if G4 keeps the tier (D-0011). If the tier is dropped, the paper says "not run" and gives
  the decision ID.
- **Claim.** RL fine-tuning improves the small open model over its untrained self, and brings it above
  each prompted model.
- **Comparisons**, on `P_LLM`: `Δ(sft-small, sft-base)`, and `Δ(sft-small, llm-X)` for each prompted
  model (an intersection-union block, counted once). Adjusted intervals, `k = 2`.
- **Supported** if both hold. **Counts against**: either interval includes zero or lies below it.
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

- D-0031 (reward, truncation at day 180, no day index or episode length observed);
- D-0032 option (c) (shifts change true values from the first prehistory day; section 8.3 explains why
  option (b) is not needed);
- D-0033 (**no cash floor**; section 5.3);
- D-0034 (the per-SKU fallback, which section 9.4 completes with call-level rules);
- D-0035 (independent SKUs);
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
  prices before it, for the list price, and a 28-day prehistory, which `R_ref` covers (env_spec
  section 18). The M5 window 86-265 fails this, so M5 has six train windows.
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
   for the list price (section 18). For test stores only the presence of a price record is read, never
   sales.
3. **Sold often enough:** on the train windows of the six train-and-dev stores, pooled, at least 10% of
   item-store-days have non-zero sales.
4. **Strata:** rank the eligible items by total unit sales over those train windows and stores, and
   split the ranked list into five groups of equal size (`numpy.array_split`, highest volume first).
5. **Pick:** from each group take the 10 items with the smallest `h(sku, item_id)`.

The strata keep slow and intermittent sellers in the store, as a real grocery assortment has them; the
top 50 sellers alone would be an easier store for every arm. If fewer than 50 items are eligible, all
are used and the shortfall is a deviation (section 12).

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
  section 13 says.
- **Nominal operating parameters.** Costs, lead times, shelf lives and case packs (env_spec section
  15.3, T2.5) sit at their nominal values in every world outside the shift family. No world
  randomises them.
- **The spread rule.** Train, dev and test worlds must vary each shift family less widely than the
  innermost shift level. Otherwise the transfer study would measure interpolation, not transfer
  (env_spec section 12). For each SKU, a draw's elasticity relative to its point estimate must lie
  strictly inside `(3^(-1/3), 3^(1/3))`, and its demand level strictly inside `(2^(-1/3), 2^(1/3))`.
  A draw outside these is redrawn, the number of redraws is recorded, and the paper says the nominal
  worlds understate the calibration's uncertainty in that family by that much. The other three
  families do not vary outside shift worlds.
- **The spread label.** Stores and windows also differ in level, and that heterogeneity is real.
  T2.6 therefore labels each shift level "inside" or "outside" the train-world spread. For elasticity
  and demand level, it compares the shifted test world's mean over SKUs of `log|β_i|` (or of
  `α_i`) with the range of the same statistic over the 36 train worlds. Lead time, shelf life and
  unit cost are always outside. The paper reports every RQ3 result with this label.
- **Leakage rules:**
  - L1. Parameters of train and dev worlds are estimated only from train-and-dev stores' data up to
    the last day of the dev window.
  - L2. Parameters of test worlds may be estimated from test stores' data up to day `T`. They are used
    only to generate test and shift worlds.
  - L3. No training run, tuning loop, prompt, practice episode or policy file reads test-store data,
    test-window data, or a test-world or shift-world configuration.
  - L4. The reserve store is not used at all (3.6).
- T2.6's unit test proves that test and shift worlds share no store-window and no parameter draw
  with train and dev worlds. Test and shift configurations are sealed at G2.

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
| `heuristic` | per-SKU base-stock or (s,S) with newsvendor critical ratios that include spoilage, plus a markdown and price rule (T3.1) | 30 attempts | at most `E` store-days per attempt, train worlds only | `tier1-v1`, `P_test` | 120 |
| `pto` | online demand estimate feeding a certainty-equivalent rolling plan (T3.2) | 30 attempts | at most `E` store-days per attempt, train worlds only | `tier1-v1`, `P_test` | 120 |
| `ppo` | single-file PPO, shared per-SKU policy (T3.4) | 30 attempts | `E` store-days per training run, train worlds only | `tier1-v1`, `P_test`, `K` seeds | 120 `K` |
| `pac-A` (`pac-B`) | model A (B) writes `agents/pac/policy.py` in a scripted loop (9.8); no model calls at test | 30 iterations | none | `tier1-v1`, `P_test` | 120 each |
| `llm-A`, `llm-B` (`llm-C`) | prompted model, one call per simulated day (9.3) | baseline plus 8 attempts | none | `llm-v1`, `P_LLM` | `|P_LLM|` each |
| `llm-A-practice` | `llm-A`'s frozen prompt plus a playbook written over 6 practice episodes (9.7) | 0 | 6 dev practice episodes | `llm-v1`, `P_LLM` | `|P_LLM|` |
| `sft-small`, `sft-base` (stretch) | an open model of 8B parameters or fewer, LoRA with GRPO (T5.1), and its untrained base | at most 8 dev configurations (4.6) | GPU spend within the cap | `sft-v1`, `P_LLM` | `|P_LLM|` each |
| `oracle` | model-oracle (T3.3): knows the world's true parameters, not the future noise | none | none | `tier1-v1`, `P_test` | 120 |
| `hindsight` | hindsight relaxation (T3.3): knows the episode's demand noise | none | none | `tier1-v1`, `P_test` | 120 |
| `ppo-ref` | the frozen PPO configuration retrained inside a shifted family (8.8) | 0 | `E` store-days per run | `shift-v1` | section 8.8 |

Arms in parentheses run only if the cost rule (9.6) keeps them and, for `llm-C` and `pac-B`, if Hari
names enough models at G1. The PPO training seeds `K` follow the rule in section 6.

### 4.2 Tuning attempts

A tuning attempt is one registered `tune` run in a `lab-autoresearch` loop.

- **Attempt 0** is the arm as first written, before any dev evaluation of it. Attempts 1 to `N` make
  one change each, to the arm's one editable file only.
- **The evaluator** for every arm without model calls is `experiments/evaluate.py`. It is read-only
  during the loops. It plays the 6 dev worlds with dev seeds 1000 to 1004, full length (30 episodes).
  Its metric is the mean NS over those episodes, using naive and oracle runs on the same dev pairs.
  Language-model arms use the evaluator in 9.5.
- **The noise band** `b` is measured before attempt 1. Attempt 0 is scored three times, with dev
  seeds 1000-1004, 1005-1009 and 1010-1014, and `b` is the largest minus the smallest of the three
  scores. For `ppo` the three scores are training seeds 0, 1 and 2 (the pilot, T3.5), each evaluated
  on seeds 1000-1004.
- **Keep rule.** Attempt `i` is kept if and only if its score exceeds the kept version's score by more
  than `b`. Otherwise it is reverted. The first kept version is attempt 0, scored on seeds 1000-1004.
- **The full budget is used.** An arm stops before `N` only if:
  1. three attempts in a row crash for the same reason; or
  2. a dev score is above 1, or one attempt improves on the kept score by more than 0.25.

  The second case triggers a red-team audit, not a discard. The loop resumes with the remaining
  attempts once the audit closes; a simulator bug found by the audit is handled under 10.6.
- A crash counts as an attempt. Unused attempts are reported.
- A tuning attempt may change only the arm's editable file. It never changes the evaluator, the world
  sets, `E` or the noise band.

### 4.3 Equal simulator budgets, and PPO specifics

- **Store-day:** one simulated day of one store, all SKUs. It is the unit of simulator budget for
  every arm.
- **`E`, the per-attempt training budget,** is fixed at T3.5, before the pilot, from measured
  throughput only. It is the largest budget for which one training run of PPO's attempt-0
  configuration finishes within 8 hours on the machine recorded in the T3.5 decision, rounded down to
  a multiple of 10,000 store-days. Thirty sequential attempts then fit in 10 days.
- **Flatness.** During training, dev NS is evaluated at 20 evenly spaced checkpoints on seeds
  1000-1004. A seed's curve is flat if the mean of its last 5 checkpoints minus the mean of the 5
  before them is smaller than PPO's noise band. If any of the three pilot seeds is not flat at `E`,
  `E` is doubled once, without a further check. The paper calls PPO "converged" only if every final
  seed is flat.
- **Parity.** `heuristic` and `pto` may use up to `E` store-days per attempt on train worlds for their
  own parameter fitting, and record the count in `result.json` as `store_days_used`. Dev worlds reach
  any arm only through the evaluator.
- **PPO training:**
  - train worlds only, with no extra parameter draws and no shifted parameters. A policy trained with
    domain randomisation would be a different study;
  - tuning attempts use training seed 0;
  - the final policy is the frozen configuration trained with seeds 100 to `100+K-1` at budget `E`.
    These seeds are new, so the final policy carries no selection on the tuning seed's luck;
  - the frozen arm is all `K` final checkpoints, as they stand at the end of training. There is no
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
- **`oracle`** and **`hindsight`** are built in T3.3, each with a written argument for what it bounds
  and a brute-force check on tiny instances. They reach the true parameters, and for `hindsight` the
  shocks, only through env_spec's privileged channel (section 14.4). `hindsight` is a valid upper
  bound for any policy that does not see the future. An arm above it on any pair is a bug (10.6).

### 4.6 The stretch tier's budget

The T5.1 design memo fixes, before any GPU run: the base model; the number of training seeds (at least
1, reported); and the dev configurations to try (at most 8, each a registered run, the final one chosen
by dev score only). Spend stays within the GPU cap (D-0005). The memo is frozen with
`arm:sft-small`. Evaluation uses `P_LLM`, the context policy in 9.3 and the fallbacks in 9.4, through
the same harness as the prompted arms.

## 5. What a run writes, and the metrics

### 5.1 The episode record

Every run that plays episodes writes `episodes.jsonl` in `$HARNESS_RUN_DIR`: one JSON object per
episode. The field names below are binding. Each value is an aggregate of env_spec's episode record
(section 14.3), which the runner reads after truncation. Arms never read it.

| Group | Fields |
|---|---|
| identity | `arm`, `run_id`, `campaign`, `world_id`, `world_family` (train, dev, test or shift), `shift_family` and `shift_level` (null if not shifted), `eval_seed`, `train_seed` (null unless the arm is trained), `privileged` (true only for `oracle` and `hindsight`) |
| outcome | `days_run` (always 180), `profit` (`J`, the sum of env_spec's daily reward), `revenue`, `cogs` (unit cost of units sold), `spoilage_cost`, `holding_cost`, `order_cost`. The code asserts that `profit` = `revenue` - `cogs` - `spoilage_cost` - `holding_cost` - `order_cost`, and that the cash identity of env_spec section 7 holds |
| operations | `demand_units` (true demand), `sales_units`, `lost_units`, `sku_days`, `stockout_sku_days` (SKU-days with `lost_units > 0`), `received_units` (day-0 on-hand plus arrivals), `spoiled_units`, `price_change_sku_days` (SKU-days whose price index differs from the day before; day 0 is compared with the prehistory's list price), `peak_stock_value` and `mean_stock_value` (end-of-day on-hand at true unit cost, summed over SKUs; the maximum and the mean over days) |
| validity | `price_clips`, `order_clips` (SKU-days clipped, env_spec section 6), `fallback_days_parse`, `fallback_days_refusal`, `fallback_days_transport`, `fallback_days_exception`, `fallback_sku_fields` (section 9.4), `notes_truncations` |
| model calls | `api_calls`, `input_tokens`, `output_tokens`, `cost_usd`, `served_model_mismatches` (arms that call a model) |

- Each official run also writes one trajectory per episode under `trajectories/` (or `blobs/` if
  large), with the action, price, order, sales, lost sales, spoilage and stock per SKU-day. These
  serve the audits (T3.9) and the failure taxonomy (T4.8), not the confirmatory analysis.
- `result.json` holds run-level summaries computed from `episodes.jsonl`. The analysis reads
  `episodes.jsonl`.

### 5.2 The primary metric

The primary metric is `NS` (section 0), normalised by `oracle` (5.4), aggregated as the IQM. Every
other metric is secondary and is labelled so.

### 5.3 No cash floor; episodes do not end early

- There is no cash floor (D-0033, adopted by D-0038). Every episode runs 180 days and is truncated,
  never terminated. There is no survival rate.
- **Why.** A floor would make the primary metric partly a survival score. It would couple days
  through cash, which the base-stock and planning arms do not model. And it would put cash in the
  observation, from which the true unit cost can be inferred, which removes the cost family's
  invisibility (env_spec sections 9 and 11).
- **The working-capital concern** that a floor would address (env_spec section 17, L18) is reported instead,
  through `peak_stock_value` and `mean_stock_value` per arm.
- Adopting a floor after the freeze is an amendment (section 12).
- Stock left at day 180 is worth its unit cost, as env_spec's reward defines it (D-0031), for every
  arm alike.

### 5.4 The normaliser

- **Primary:** the model-oracle.
- **Fallback:** if T3.3 cannot deliver a model-oracle that passes its brute-force checks and runs on
  full-size worlds, the hindsight bound becomes the primary normaliser. If neither can be delivered,
  T3.3 is blocked, and the choice becomes an amendment (section 12) before any official run.
- This rule reads only T3.3's validity checks, never an arm's score. T3.3 records the outcome as a
  decision.
- The other bound is reported in every table as a secondary metric:
  `NS_h = (J - J_naive) / (J_hindsight - J_naive)`.
- **`D(w,s) <= 0`:** NS is undefined on that pair for every arm. The pair leaves every NS analysis; it
  stays in the raw-profit analyses; it is listed and counted.
- **NS above 1 or below 0** is kept as it is. NS above 1 against the model-oracle is reported and
  examined in T3.9. `NS_h` above 1, which means an arm beat the hindsight bound, is a bug (10.6).

### 5.5 Secondary metrics

Each is computed per episode, then summarised per arm by IQM and mean with the bootstrap of 7.2:

- raw profit `J`; `NS_h`; mean and median NS;
- fill rate `sales_units / demand_units`; stockout share `stockout_sku_days / sku_days`; spoilage share
  `spoiled_units / received_units`; price changes per SKU-week `price_change_sku_days / (sku_days / 7)`;
- `peak_stock_value` and `mean_stock_value`;
- clip counts `price_clips` and `order_clips`, for every arm;
- for arms that call a model: fallback counts by type, served-model mismatches, `api_calls`, tokens and
  `cost_usd` per episode;
- for every arm, from the ledger: tuning attempts used, store-days used, and, for language-model arms,
  total tuning tokens and cost.

## 6. Seeds and sample sizes

| What | Seeds | Why |
|---|---|---|
| Test evaluation, arms without model calls | 0 to 9 on each test world (120 pairs) | CPU cost is small, but between-world variation over 12 worlds dominates the two-level interval, so more seeds buy little. Ten keeps the oracle and hindsight runs over 28 shift levels feasible |
| PPO final training seeds `K` | 100 to `100+K-1` | rule below |
| PPO tuning; pilot | 0; 0, 1, 2 | tuning uses one fixed seed so that attempts differ only in their change; the pilot gives the noise band and `K` |
| `ppo-ref` | 200, 201, 202 | secondary (8.8) |
| Dev evaluator; noise band | 1000-1004; 1005-1009 and 1010-1014 | section 4.2 |
| LLM dev evaluator; its noise band | 1000; 1005, 1010 | section 9.5 |
| Practice episodes | 1020 | section 9.7 |
| `P_LLM` | seeds {0, 1} on 12 or 6 worlds, or {0} on 6 worlds | cost rule, 9.6 |
| Shift study | 0 to 9, or 0 to 4 under the compute rule | section 8.7 |

**The rule for `K`.** Let `σ` be the sample standard deviation (ddof 1) of the three pilot seeds' dev
scores (mean NS on seeds 1000-1004 at budget `E`). Then `K = 5` if `σ <= 0.05`, and `K = 10`
otherwise.

- The rule is applied once, at T3.5, recorded as a decision before any test run, and never revised.
- The threshold is `δ`. At `σ = δ`, the training-seed part of a 95% half-width is about
  `1.96σ/√5 ≈ 0.88δ` with five seeds, and `≈ 0.62δ` with ten.
- A standard deviation from three seeds is imprecise, and may well understate `σ`. The rule is crude.
  It is fixed so that it cannot be tuned. Every seed is resampled in the bootstrap (7.2), so a larger
  true spread widens the intervals rather than hiding.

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
  the training seeds that do have the pair are used.

### 7.2 The bootstrap

`B` = 20,000 resamples, drawn with `numpy.random.default_rng(20261223)` in the environment pinned by
`uv.lock`. Percentile intervals use `numpy.quantile` with its default (linear) method.

- **Stratified (the main one; inference conditional on the test worlds).** In each resample:
  1. for each world, draw as many seeds as it has, with replacement, from that world's seeds;
  2. draw `K` training seeds with replacement from the `K` (one draw per resample, applied to every
     world and level);
  3. apply the same draws to every arm, and in the transfer study to every shift level, since levels
     share base worlds and seeds;
  4. recompute the statistic.
- **Two-level.** As the stratified bootstrap, but first draw worlds with replacement from the world
  set in use (12, or the worlds of `P_LLM`).
- **Which one decides.** Confirmatory decisions use the stratified bootstrap: the claims are about
  these test worlds. A sentence that generalises beyond them ("on worlds like these") is allowed only
  if the two-level interval gives the same classification.
- With two seeds per world, as in `P_LLM`, within-world resampling is coarse. The two-level interval
  is always printed next to it, and the paper says so.

### 7.3 Per arm

- IQM of NS with 95% intervals from both bootstraps; mean and median.
- A performance profile: the share of runs with NS at or above `τ`, for `τ` on a 0.01 grid across the
  observed range, with 95% bands from the stratified bootstrap.
- A per-world table: every arm on every test world, with IQM NS, mean NS, mean raw profit and the
  number of episodes.

### 7.4 Per comparison

- `Δ(a,b;P)` with 95% intervals from both bootstraps, plus the adjusted interval for a confirmatory
  comparison.
- The mean of the paired differences.
- `P(a > b)`: the mean over pairs of the mean over training seeds of `1{NS_a > NS_b} + 0.5 * 1{NS_a =
  NS_b}`, with an interval.

### 7.5 The list of comparisons

**Confirmatory.**

| Family | Comparisons | Pairs | Interval for "established" |
|---|---|---|---|
| H1 | C1.A, C1.B (C1.C): `ppo` against each `llm-X` | `P_LLM` | 95%, intersection-union |
| H2 | C2.1 `ppo` against `heuristic`; C2.2 `ppo` against `pto` | `P_test` | adjusted, `k = 2` |
| H3 | C3.1 `llm-A-practice` against `llm-A`; C3.2 `pac-A` against `llm-A`; (C3.3 `pac-B` against `llm-B`) | `P_LLM` | adjusted, `k` = 2 or 3 |
| H4 | slope and category for each of the 9 family-directions | `P_shift` | adjusted, `k = 9` |
| H5 | C5.1 `sft-small` against `sft-base`; C5.2 `sft-small` against each `llm-X` | `P_LLM` | adjusted, `k = 2` |

- The number of confirmatory comparisons is (2 or 3) + 2 + (2 or 3) + 9, plus (1 + the number of
  prompted models) if the stretch tier runs. The paper states the number that ran.
- No adjustment is made across families. Each family answers a different research question and is
  reported as such, and the paper says so.

**Secondary.** These use 95% unadjusted intervals and are labelled "secondary" wherever they appear.

- **S1:** every remaining pair among `ppo`, `heuristic`, `pto`, `pac-A` and `pac-B`, on `P_test`.
- **S2** (the candidate narrower RQ2):
  - `llm-A-practice` against `ppo` and against `heuristic`, on `P_LLM`;
  - `pac-A` against `ppo` and against `heuristic`, on `P_test`;
  - `pac-A`'s shift curves against `heuristic` and against `ppo` (section 8).
- **S3:** every arm that calls a model, against every arm that does not, on `P_LLM`.
- **S4** (transfer):
  - every arm's robustness curve (IQM NS against shift level);
  - the break-even of `ppo` against `pto`, by the rules of 8.5;
  - the transfer gap (8.8);
  - the LLM transfer set (8.10).
- **S5** (robustness of the analysis): every confirmatory comparison recomputed with `NS_h`; with the
  mean instead of the IQM; and with per-world normalisation (anchors averaged over the world's seeds).
- **S6:** the secondary metrics of 5.5, per arm.
- **S7:** each arm's final dev score (the evaluator's, from its last kept attempt) next to its test IQM
  and mean.

### 7.6 Wording rules for the paper

- "`a` is ahead of `b`" only if the interval named for that comparison lies above zero: adjusted for
  confirmatory comparisons, 95% for secondary ones.
- "No difference was established" if the interval includes zero. Never "no difference".
- "Practically equivalent" only if the interval lies inside `(-δ, δ)`.
- Every number appears with its interval, the number of pairs and, for PPO, `K`.

**Why `δ` = 0.05.** It is 5% of the profit improvement a perfect-knowledge planner gets over the naive
rule. That is a judgement, made before any data, of the smallest gain for which a retailer would
change systems. It is not derived from data. prof-or may revise it before the freeze. It is used only
in the equivalence wording and in the rule for `K`.

### 7.7 The analysis code

- The stats-analyst writes and tests the analysis code on dev-world runs before the first official
  test run.
- The lead freezes it (`./h freeze add analysis --paths analysis/...`) before T3.7 starts.
- The confirmatory numbers come from that frozen code. A later change to it is an amendment
  (section 12).
- The final analysis run (T7.2) recomputes every confirmatory number from all official inputs. An
  earlier analysis run (T3.8, T4.8, T6.3) must give identical numbers for identical inputs.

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
| unit-cost shift `s_c` (P54) | `s_c` = (10/7)^(-1/3) - 1, (10/7)^(-2/3) - 1, -0.3 ≈ -0.112, -0.212, -0.3 | `s_c` = (10/7)^(1/3) - 1, (10/7)^(2/3) - 1, 3/7 ≈ +0.126, +0.268, +0.429 | `|ln(1 + s_c)|` |

- The exact expressions govern; the decimals are for reading.
- That makes 28 shift levels.
- H4's nine family-directions are elasticity, demand level, shelf life and unit cost, each down and
  up, plus lead time up.
- Lead time has no down direction. The shortest lead time in env_spec's default classes (P38) cannot
  be shortened.
- **Naming.** Draft v0 called the fourth family "spoilage rate". Spoilage in env_spec is deterministic
  (section 3), so the family is the spec's shelf-life divisor. A divisor above 1 means a shorter shelf
  life and more spoilage.
- Because shelf lives are whole days (env_spec section 12), neighbouring levels can coincide for short
  shelf lives. The levels are kept as defined, and T2.6 reports the effective shelf lives at each
  level.

**Why these ranges.**

- The levels are log-symmetric and graded, three per side (lead time up: four), so a crossing can be
  located between levels.
- They are wider than the only retail precedent, which tested elasticity at x0.5 and x1.5 and demand
  at ±20% and found no break-even (related_work, RQ3 section).
- They are wide enough to change what the best policy does. These are arguments, not findings:
  - **Elasticity:** for every SKU whose clipped elasticity magnitude lies between 1/3 and 3, the range
    contains `|β| = 1`. There, for constant-elasticity demand, raising the price stops costing revenue,
    and the profit-maximising price moves to the top of the allowed range.
  - **Unit cost:** `s_c = 3/7` puts the true unit cost above the list price for any gross margin below
    30% (env_spec P30 sets the margins).
  - **Demand level:** halving mean demand makes slow sellers sparse enough that case packs and the
    order fee dominate.
  - **Lead time:** +4 days takes the short shelf-life class's lead time past its shortest shelf lives
    (env_spec P35, P38).
- Whether each family actually bites is checked, not assumed (8.9).

### 8.2 The extension rule

The grid may widen but never narrow.

- At T2.6, for each family and direction, the rule checks whether the calibration report (T2.4) or the
  parameter table (T2.5) states an interval or range whose end lies beyond the grid's outermost level.
  The check is made in the family's shift size `x` (8.1).
- If it does, the levels in that direction are replaced by three levels equally spaced in `x` between
  nominal and that end. For lead time, integer days are added up to the end.
- The result is recorded as a decision and sealed with the shift worlds at G2.
- Each level is labelled "inside" or "beyond" the calibration's stated uncertainty. The paper reports
  every break-even with that label.

### 8.3 What changes in a shifted world

- **What changes** is env_spec section 12's, from the first prehistory day on (D-0032 option (c)).
  The demand shocks of each pair are unchanged (env_spec section 13).
- **The anchors are rerun** in each shifted world: `naive`, and `oracle`, which knows the shifted
  parameters through the privileged channel.
- **What the arms know.** Every arm keeps its frozen knowledge: tuned constants, PPO weights, prompts,
  the practice playbook and the policy files. What a shifted world shows an arm is exactly what
  env_spec sections 10 and 11 say it shows. This protocol adds nothing.
- **Two reporting groups.** env_spec section 11 tabulates when each shift can become visible. Under it:
  - demand level, lead time and shelf life can show in the store's history at day 0 (five
    family-directions);
  - elasticity and unit cost cannot (four family-directions).

  The paper reports every RQ3 outcome in these two groups. This is a reporting structure, not a test.
- **Why option (c), not D-0032's option (b).** RQ3 asks how wrong a simulator can be before a policy
  trained in it stops paying in a store that differs from it. A real store's own history reflects its
  real demand level, lead time and shelf life, and a deployed policy would see that history, so (c)
  is the honest model. The parameters that no history reveals at day 0 are price response and cost.
  These are exactly the errors that trace replay cannot supply (related_work sec. 5, item 6), and (c)
  already leaves them invisible. Option (b), with every shift invisible at day 0, would add a
  start-of-episode transient that is not the misspecification RQ3 is about.

### 8.4 Curves and slope

- For each family-direction, `A_j` is computed with its intervals for `j = 0` to `J`. `A_0` is the
  no-shift comparison, the same as C2.1.
- The shift size `x_j` is the one given for each family in 8.1.
- The slope `γ` is the least-squares slope, with intercept, of `A_j` on `x_j` over `j = 0..J`. It is
  recomputed in every bootstrap resample, and its interval is adjusted with `k = 9`.

### 8.5 Outcome categories

Each family-direction falls into exactly one category. Locations use point estimates. Status at
nominal uses the 95% interval of `A_0`. "Established" beyond nominal uses adjusted intervals, `k = 9`.

| Category | Condition | What is reported |
|---|---|---|
| **B** break-even within range | `A_0`'s interval lies above zero, and some `A_j` with `j >= 1` is at or below zero | `s`: the zero of the straight line between the last positive level and the first level at or below zero, on the `x` scale, reported in the family's factor of 8.1. "Reversal established" is added if a later level's adjusted interval lies below zero |
| **N** no break-even within the range | `A_0`'s interval lies above zero, and every `A_j` is above zero | the curve; "advantage established throughout" is added if every adjusted interval lies above zero |
| **R** reverse crossing | `A_0`'s interval does not lie above zero, and some `A_j`'s adjusted interval lies above zero | `s`: the first point-estimate crossing from at or below zero to above zero, interpolated in the same way. The trained policy was not ahead without shift, and was established ahead under shift |
| **U** no advantage at zero shift; break-even undefined | `A_0`'s interval does not lie above zero, and no `A_j`'s adjusted interval lies above zero | the curve. Any point-estimate crossing is noted as "not established" |
| **M** non-monotone | the point-estimate curve over `j = 0..J` changes sign more than once (overrides the categories above) | every crossing, and no single break-even |

**Uncertainty in `s`.** In each bootstrap resample, `s*` is computed by the same rule:

- 0 if the advantage is already at or below zero at nominal in that resample;
- "beyond the range" if the curve does not cross within it.

The 95% interval of `s*` treats "beyond the range" as larger than any level. The share of resamples
that are beyond the range is reported.

### 8.6 The sentences the paper uses

The angle-bracketed fields are filled from claims.

- **B:** "Under `<family>` moved `<direction>`, the trained policy's advantage over the tuned heuristic
  reached zero at an estimated `<s>` (95% interval `<lo>` to `<hi>`; in `<q>` of bootstrap resamples it
  did not reach zero within the range)."
- **N:** "Within the pre-registered range of `<family>` (`<nominal>` to `<extreme>`), the trained
  policy's advantage over the tuned heuristic did not disappear. This bounds the simulator error the
  finding tolerates only within that range. It says nothing about larger errors or about real stores."
- **R:** "Without shift, the trained policy was not ahead of the tuned heuristic (`<A_0>`, 95% interval
  `<lo>` to `<hi>`). Under `<family>` moved `<direction>` it moved ahead from an estimated `<s>`, and was
  established ahead at `<levels>`."
- **U:** "Without shift, the trained policy was not ahead of the tuned heuristic, and it was not
  established ahead at any level of `<family>` moved `<direction>`. No break-even is defined."
- **M:** "The advantage changed sign more than once across `<family>` moved `<direction>` (at
  `<s_1>`, `<s_2>`, ...). We report the curve and give no single break-even."
- **Summary:** "Of the nine family-directions, `<n_B>` showed a break-even within the range, `<n_N>`
  none within the range, `<n_R>` a reverse crossing, `<n_U>` no advantage at zero shift and `<n_M>` a
  non-monotone curve." The counts are then given separately for the five family-directions visible in
  the history at day 0 and the four that are not (8.3).
- **Labels.** Every location `s` carries its two labels: inside or beyond the calibration's stated
  uncertainty (8.2), and inside or outside the train-world spread (3.5).

### 8.7 Seeds for the shift study

The shift study uses seeds 0 to 9. When T6.1 starts, the run-operator projects the CPU time of
`shift-v1` from T3.3's measured oracle and hindsight costs and the arms' measured throughput. If that
projection exceeds 14 days on the recorded machine, seeds 0 to 4 are used for every shift run instead.
The choice is recorded as a decision before the first shift run. It depends on cost only.

### 8.8 The transfer gap (secondary)

- `ppo-ref` is the frozen PPO configuration, retrained at budget `E` on the 36 train worlds shifted to
  the outermost level of each of the nine family-directions, with seeds 200 to 202.
- It is evaluated on `P_shift` at that level.
- Transfer gap = `IQM(ppo-ref) - IQM(ppo)` at that level, with intervals.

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
- Prompts, playbooks and instructions written for this experiment are held to the same limits, and
  to env_spec section 11. In particular they never state an episode length or the days remaining.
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
| transport error, or no reply within 600 s | one retry after 30 s; if that fails, whole-day fallback | `fallback_days_transport` |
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
- **The noise band** is the spread of attempt 0's scores with seeds 1000, 1005 and 1010.
- The keep rule is as in 4.2.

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
language-model work: prompt tuning including noise bands, practice and reflection, policy-as-code
iterations, test episodes and the transfer set.

**The cuts.** If the projection exceeds 90% of the API cap still unspent, the cuts below are applied
one at a time, in this order, until it fits:

1. Drop the LLM transfer set.
2. Drop `pac-B`.
3. Reduce `P_LLM` to the six hash-selected worlds with seeds {0, 1}: 12 pairs.
4. Drop `llm-C`, if Hari named it.
5. Reduce the LLM dev evaluator to 1 episode per attempt.
6. Reduce `P_LLM` to the six worlds with seed {0}: 6 pairs. H1 and H3 then become descriptive (1.1).
7. Stop. Hari decides between a cheaper model, fewer models and a higher cap before any further
   spend.

The step reached is recorded as a decision at T4.3, before any language-model run on test worlds. The
cost rule depends on measured cost only.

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
  rule of 4.2 applies, with the noise band measured on iteration 0.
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

### 10.1 Freeze before testing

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

- **What counts:** loss of the machine or process, out-of-memory, disk failure, a provider outage
  (transport fallbacks on more than 18 of 180 days), or a served-model mismatch.
- **What happens:**
  - such a run or episode may be retried once, with the same seed;
  - both attempts stay in the ledger, and the retry's result is used;
  - if it fails a second time, the episode is reported as not completed and is missing from the
    analysis, listed under 7.1.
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

## 11. Forking paths

### 11.1 Closed in advance

| Where we could choose after seeing results | Closed by |
|---|---|
| which worlds | all test worlds; `P_LLM` by a hash rule (6); stores and SKUs by hash rules (3.2, 3.4) |
| which seeds | fixed seed lists (6); every seed reported |
| which PPO checkpoint, which training seeds | final checkpoint of seeds 100 onwards, never the tuning seed (4.3) |
| which language model is "best" | intersection-union over all of them (H1) |
| which normaliser | model-oracle, with a fallback that reads only validity checks (5.4) |
| which aggregate, which interval | IQM; stratified percentile bootstrap with fixed `B` and seed (7.2) |
| how many comparisons, which adjustment | listed in 7.5; Bonferroni within families |
| invalid actions, refusals, timeouts | 9.4, for every arm alike |
| bankrupt or early-ending episodes | none can occur: no cash floor (5.3) |
| zero or negative normalising gap | 5.4 |
| missing episodes, retries | 7.1, 10.4 |
| which shift levels, how wide | the grid and the extension rule (8.1, 8.2), sealed at G2 |
| what counts as a break-even, or as none | 8.5, and the sentences in 8.6 |
| how much budget the language models get | 9.6 |
| when tuning stops | 4.2, 10.7 |
| the title | 13.4 |

### 11.2 Rival explanations of a headline result

| A result could come from | The check |
|---|---|
| a simulator exploit | T2.9 and T3.9 red-team audits; the implausible-score stop (4.2); `NS_h` above 1 is a bug |
| baselines tuned less than the learner | equal attempts and equal store-day budgets (4.2, 4.3); every tuning trace reported; prof-or reviews the heuristics |
| test information leaking | L1 to L4 (3.5); the seals; no-peek tests; 10.1 and 10.2 |
| home advantage from training in this simulator | held-out stores and windows; the transfer study; stated as a limitation |
| a loose or unsuitable normaliser | `NS_h`, per-world normalisation and raw profit (S5) |
| lucky training seeds | `K` seeds resampled in the bootstrap; a learning curve per seed |
| handicaps on the language models | the parity rules (9.2 to 9.4); fallback counts; the practice and policy-as-code arms |
| an undertrained PPO, if PPO loses | the flatness rule and the doubling of `E` (4.3); curves for every seed |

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
  `K`, the normaliser, the cost step, any widening of the shift grid, the shift seed count, `P_LLM`,
  and the stretch tier's memo values. The paper still lists each of them in its design table.

## 13. What is reported regardless of outcome

### 13.1 Always reported

- all arms, all seeds and all worlds;
- the tuning budgets table: attempts, store-days, tokens and cost;
- dev and test scores side by side;
- failed and retried runs, and fallback counts;
- the deviations table;
- cost and compute;
- the limitations:
  - every result is in simulation;
  - price sensitivity is weakly identified in the calibration data;
  - all stores come from one retailer;
  - the language-model arms have few episodes;
  - the store has no cash constraint (env_spec section 17, item L18), so the paper reports stock value
    instead;
  - every other modelling shortcut listed in env_spec section 17;
  - which arms were frozen after other test results existed.

### 13.2 If a tuned classical arm beats the trained policy

If a tuned classical arm is established ahead of `ppo` (C2.1 or C2.2, adjusted interval below zero):

- The abstract states it first, in this form: "Under equal, logged tuning budgets, the tuned `<arm>`
  closed more of the naive-to-oracle gap than the trained policy on the held-out test worlds (`<Δ>`,
  interval `<lo>` to `<hi>`)."
- RQ3 is then reported through categories R and U (8.5), and the transfer study is described as a
  robustness comparison of the arms.
- If neither direction is established, the paper says "the trained policy and the tuned `<arm>` were
  not distinguished", with the interval.

### 13.3 If H1 fails against a model

The paper states it, with the model ID and the date.

### 13.4 The title rule

- The working title, or whichever title Hari chooses under Q-021, is kept only if H1 is supported and
  no classical arm is established ahead of `ppo` under H2.
- Otherwise the title changes, and Hari chooses the new one. This document fixes the trigger, not the
  words.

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

Every value draft v0 marked as a default or as open, and every other unfinished point in v0.

| Item | v0 | Now | Status | Why | Decision |
|---|---|---|---|---|---|
| Primary hypothesis | H1, PPO against "the best prompted model" | H1, PPO against each prompted model | confirmed, made precise | "best" chosen on test results would be a forking path | D-0037 |
| H2's falsifier | "not applicable" | defined, both directions reported | replaced | every hypothesis needs a result that counts against it | D-0037 |
| Smallest difference of interest | none | `δ` = 0.05 NS | new | equivalence wording and the rule for `K` | D-0037 |
| Multiplicity | no correction | Bonferroni within families, none across | replaced | each family answers one question | D-0037 |
| Bootstrap resamples | 10,000 | 20,000, seed 20261223 | replaced | adjusted intervals with `k = 9` need the 0.28th percentile; 20,000 puts about 56 resamples beyond it | D-0037 |
| Inference target | not stated | the stratified bootstrap decides; the two-level must agree for any generalisation | new | the claims are about these test worlds | D-0037 |
| Number of comparisons | "stated in the paper" | 7.5 | closed | | D-0037 |
| Title | PLAN.md: it changes if a tuned heuristic beats every learner | 13.4 | made precise | | D-0037 |
| Normaliser | open | model-oracle; hindsight if the oracle fails T3.3's checks | closed by rule | the rule reads validity checks, not scores | D-0038 |
| Cash floor | open, "decided with prof-or" | none (adopts D-0033); stock value reported | closed | section 5.3 | D-0038 |
| Shift families and levels | five families with 2 to 5 levels, ranges from the calibration's uncertainty | 8.1 grid plus the widen-only rule of 8.2 | replaced | related_work sec. 5, item 4; prof-advisor's T1.2 r2 | D-0039 |
| "Spoilage rate" family | spoilage rate x1.5 and x2 | shelf-life divisor, both directions | renamed | spoilage is deterministic in env_spec | D-0039 |
| RQ3 outcome categories | none | B, N, R, U and M, with fixed sentences | new | the lead's brief; the reverse crossing from prof-advisor's T1.2 r2 | D-0039 |
| Train-world spread | not stated | draws truncated inside the innermost shift level; levels labelled for spread | new | RQ3 must measure transfer, not interpolation (env_spec section 12) | D-0039 |
| Shift timing | not stated | D-0032 option (c) adopted | new | 8.3 | D-0039 |
| Transfer reference | "PPO retrained inside each shifted family" | outermost level of each family-direction, 3 seeds | made precise | secondary; bounded compute | D-0039 |
| LLM transfer grid | "reduced grid if the budget requires" | the LLM transfer set (8.10), the first cut | closed | | D-0039 |
| Train worlds | 24 | 36 (6 stores, 6 windows) | replaced | every window that meets env_spec's `R_ref` constraint is used | D-0040 |
| Stores | 6 train and dev, 3 test, 1 reserve | the same counts, by hash order within state | confirmed, made reproducible | a test store in each state | D-0040 |
| Dev worlds | 6 | 6 | confirmed | one per train-and-dev store | D-0040 |
| Test worlds | 12 | 12 = 3 stores x 2 windows x 2 draws | confirmed | | D-0040 |
| Store and SKU rule | open | 3.2 to 3.4 | closed | fixed before any data are seen; meets env_spec section 18 | D-0040 |
| SKUs per store | 50 | 50 | confirmed | PLAN.md says about 50; prompt cost grows with the SKU count; five strata of ten | D-0040 |
| Tuning attempts for heuristic, pto and ppo | 30 each | 30 each, with an equal store-day budget `E` per attempt | confirmed, made comparable | parity in attempts and in simulator use | D-0041 |
| Noise band | "three evaluations" | the spread of three, defined per arm | confirmed, made precise | | D-0041 |
| PPO training seeds | 5, or 10 if the SD is above 0.05 | the same, with the SD defined | confirmed | the `δ`-based reasoning in section 6 | D-0041 |
| Evaluation seeds | 10 per world | 0 to 9 | confirmed | section 6 | D-0041 |
| Checkpoint, early stopping, evaluation action | not stated | final checkpoint; none; the mode | new | closes forking paths | D-0041 |
| Order of freezing | "before the arm's test run" | every arm frozen before any test run (10.1) | made stricter | stops one arm's test results reaching another's tuning | D-0041 |
| Reproduction tolerance | open | 10.8 | closed | | D-0041 |
| Retries | "may be retried" | 10.4 | closed | | D-0041 |
| Fine-tuning budget | "set in the T5.1 memo" | the rule in 4.6 | closed by rule | the tier is decided at G4 (D-0011) | D-0041 |
| Prompt attempts | 8 per model | the baseline plus 8 | confirmed | cost | D-0042 |
| Practice episodes | 5 | 6 | replaced | one per dev world | D-0042 |
| Policy-as-code | 30 iterations; who edits open | 30 iterations; a scripted API loop with model A | closed | logged, reproducible, bounded cost | D-0042 |
| pac-B | "if budget allows" | the cost rule, step 2 | closed | | D-0042 |
| LLM subset | 6 worlds x 2 seeds | 24 pairs to start, cut by 9.6 | replaced | the primary hypothesis's precision comes first | D-0042 |
| Context policy | open | 9.3 | closed | env_spec 14.2 leaves it to the protocol | D-0042 |
| Invalid-output fallback | open | env_spec 14.2 (D-0034); call-level handling in 9.4 | closed | env_spec owns action validity (D-0043) | D-0044 |

## 16. Reconciliation with `docs/env_spec.md` (T1.6)

Under D-0043, `docs/env_spec.md` owns how the simulator works: the order of events, the state, the
observation's contents, action validity and clipping, costs and accounting. This protocol owns the
experiment: arms, shift families and their levels, splits, seeds, metrics, budgets and analysis. Each
cites the other and does not restate its values.

### 16.1 Points of the spec this protocol relies on

| env_spec | Used here for |
|---|---|
| section 5, inverse-CDF coupling, and section 13, seeds | paired comparisons on the same shocks (0, 7.2) |
| section 7, reward, cash identity and score `J` (D-0031) | `profit` and its checks (5.1) |
| section 9, truncation, and D-0033, no cash floor | 5.3 |
| section 10, observation; section 11, what the agent cannot see | parity (9.2), the reporting groups (8.3) |
| sections 6 and 14.2, clipping and the per-SKU fallback (D-0034) | 9.4 |
| section 12, how each shift factor acts (D-0032 option (c)) | 8.1, 8.3 |
| section 14.3, the episode record; 14.4, the privileged channels | 5.1, 4.5 |
| P01 `N` = 50, P02 `T` = 180, P04 `H`, P08 `R_ref` | 3.3, 3.4, 9.3 |

### 16.2 What env_spec must still change to match this protocol

The lead takes these to sim-engineer. They are resolved before the freeze.

| # | env_spec now | Needed because of | Change |
|---|---|---|---|
| S1 | 15.4 lists v0's shift levels | 8.1 owns the levels (D-0043) | drop the levels and cite protocol 8.1 |
| S2 | pipeline sized to 10 bins: longest lead time 7, plus a largest shift of 2, plus 1 (sections 4 and 10) | the lead-time family goes to +4 days | 12 bins (7 + 4 + 1); P05's reason ("longest true lead time 9") becomes 11, still under `F` = 14 |
| S3 | ages tracked to 21, with a last bin "21 or older" that only non-perishables reach (section 4) | the shelf-life divisor goes down to 1/2, so true shelf lives reach twice the longest book value | track ages internally up to the longest true shelf life. Whether the observation keeps 22 bins, with perishables now able to reach the last one, is the spec's call |
| S4 | 15.4 calls P53 "the protocol's spoilage rate" | 8.1 renames the family | "shelf-life divisor" |
| S5 | section 7 says the bound is open | 5.4 fixes it | cite protocol 5.4 |
| S6 | section 18: train-world randomisation, store and SKU rule, context policy, bound, fallback and cash floor all marked open | 3.2 to 3.5, 5.3, 5.4, 9.3 and 9.4 close them | cite those sections |
