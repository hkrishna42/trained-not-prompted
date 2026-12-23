# Response to the G1 review, round 1: the protocol's findings

Author: protocol-author. The protocol is now v1.4 (`docs/RESEARCH_PROTOCOL.md`). It is uncommitted
until the lead commits it.

- **Reviews answered:** `docs/reviews/gate-G1__{prof-or,prof-rl,prof-stats,prof-advisor,integrity-auditor}__r1.md`.
- **Inputs folded in:**
  - the lead's D-0079, D-0080 and D-0081;
  - sim-engineer's D-0082 and D-0083, and the eight protocol changes P1 to P8 at the end of
    `G1-round1-spec.md`;
  - literature-scout's class H* and corrected prior (`G1-round1-related-work.md`, `related_work.md`
    RQ1).
- **My decisions:** D-0084 to D-0092.
  - D-0091 supersedes D-0084 only on the bite check's timing.
- **No result numbers.** The figures in the H2 prior are a published paper's, with their tables
  cited. Every other number is a design constant.

Findings owned by others are listed at the end, with their owners.

## prof-or

| Finding | What changed | Where | Decision |
|---|---|---|---|
| **B1** `pto` is certainty-equivalent | `pto` is a stochastic rolling-horizon planner: expected profit under the forecast distribution, by sample-average or quantile plan, re-solved daily, with prices (markdowns included) planned jointly with orders and a censoring-aware forecast. A certainty-equivalent plan does not qualify, even with a safety-stock term. Its paper name is "a stochastic predict-then-optimise planner" | 4.1 row, new 4.9, 13.2 | D-0086 |
| **M1** naive never replaces write-offs | naive's counter grows by the previous day's sales plus write-offs (`spoiled_hist`) | 4.5 | D-0085 |
| **M2** pilot before the simulator freeze | The pilot runs only after T2.12 and T2.9's probe, and before T3.5 and T3.6 | 10.1 | D-0081, D-0088 |
| **M3** nothing bounds the oracle's quality | T3.3 reports `oracle` and `oracle-list` against exact DP on the largest exactly solvable single-SKU instances (short shelf life, short lead time, `T` = 180), with prices free and at list, and the exact pricing share there. The pilot reports the oracle's and heuristic's `NS_h`. The headroom and pricing sentences say "the reference planner". The quality report never changes the normaliser rule | 4.5, 5.4, 5.6, 10.1, 13.5 | D-0085 |
| **M4** P44 and P46 declined for nothing | S12: exact re-scoring of every `tier1-v1` episode at `π_L` = 0.5 and `v_T` = 0.5, using env_spec 14.3's formula, with no new runs. Both are off 13.1's declined list | 7.5 S12, 13.1 | D-0087 |
| m1 practitioner heuristic | Taken, through class H* (below): censoring-aware estimates, age-tied markdowns, and simulation-chosen levels on train worlds within `E`, applied to the shared parameters. Age-aware withdrawal is not possible: env_spec 6 has no such action | 4.10 | D-0092 |
| m2 "list is the static optimum" | Taken: "ignoring inventory costs" | 5.6 | D-0085 |
| m3 `δ` | `δ` is unchanged. Taken: the pilot and `tier1-v1` report `D / J_oracle` | 5.6, 10.1 | D-0085 |
| m4 spec cosmetics | Spec-side; requested in 16.5 | 16.5 | none |

**Answers to the questions.**

1. **What `pto` is at attempt 0.** See 4.9's table.
   - Objective: expected profit with env_spec 7's accounting.
   - Horizon: at least book lead time plus book shelf life (lead time plus 14 days for
     non-perishables).
   - Uncertainty: sample-average approximation over forecast scenarios, or an equivalent quantile
     plan.
   - Censoring: sold-out days are censored observations.
   - Prices: planned jointly with the orders.
   - The protocol now governs T3.2's text, which should change as 4.9 states.
2. **naive and write-offs.** Yes, it replaces them now. The arithmetic, with no assumed values
   needed:
   - Under sales-only replacement, the inventory position is its day-0 value minus cumulative
     write-offs, apart from case rounding. It falls while any unit expires. It settles near the level
     at which units sell within their shelf life, about mean demand times shelf life.
   - Where shelf life is shorter than lead time plus one day, that level is below lead-time demand,
     so stockouts become chronic.
   - Under the new rule the position stays at its day-0 value, so the decay is gone. `D` on
     perishables is therefore smaller than under v1.3, never larger.
   - The size is measured, not assumed: `D / J_oracle` by pair, in the pilot.
3. **Pilot timing.** It runs only after the `sim-v1` freeze, so no pre-G2 decision is open when its
   results exist.
4. **The oracle's quality.** See M3 above. PS is cross-checked exactly in both price modes on the
   solvable instances.
5. **P44 and P46.** Yes, re-scoring is registered as S12.

## prof-rl

| Finding | What changed | Where | Decision |
|---|---|---|---|
| **B1** the seal keys on run kind only | The loader part is env_spec 14.7 (D-0082), which the protocol cites. The protocol's part: the audit lists every run, of any kind, whose `declared_worlds` does not match its loaded `world_family`, plus every run with a shift factor on a train or dev base other than `ppo-ref`'s training and the bite check. It runs at each arm freeze, before T3.7, before T6.1 and before G6. The analysis asserts the match for every official run. 5.1 records `declared_worlds` and `base_world_id`. T2.2 tests an official run declared `dev`, or undeclared, that tries to load a sealed world | 4.1, 5.1, 7.1, 8.8 | D-0082, D-0089 |
| **B2** uncapped dev scoring before attempt 0 | Option (a). Before its attempt 0, no arm is scored on dev worlds. Development uses train worlds and 14.6's small configurations. A dev-world run before attempt 0 is plumbing only and writes no score. The cost pilot and the sanity ladder move to train worlds. The integrity-auditor lists every pre-attempt-0 dev run per arm at its freeze | 4.2, 9.5, 9.6, 13.1 | D-0088 |
| **M1** controls missing from task contracts | A duty map: each control with its task, owner and reviewer. T3.5 gains prof-rl. `experiments/evaluate.py` goes to T2.8, its order-invariance test to T2.2. T3.9 covers every arm | 10.10 | D-0088 |
| **M2** pilot before the freeze | As prof-or M2 | 10.1 | D-0081, D-0088 |
| **M3** retry versus second look | The uniqueness key: one completed official episode per (arm, world, eval seed, training seed, regime, variant, shift family and level). The only exception is a retry whose ledger note, citing the failed run and its 10.4 cause, came before the retry started. Otherwise it is a second look: reported, never used, and the first episode stands | 7.1, 10.4 | D-0090 |
| **M4** T3.4's "within noise" | Fixed now:<br>- SB3 PPO, which T3.4 adds and pins in `uv.lock` (it is not a dependency yet);<br>- a 5-SKU, 60-day small configuration on train worlds;<br>- attempt-0 hyperparameters and equal store-days;<br>- 10 seeds per implementation;<br>- the metric: final mean NS over 20 episodes, with per-seed curves;<br>- agreement: a Welch two-sided 90% interval for the difference inside `(-δ, δ)`.<br>On failure, debug and rerun with new seeds, reporting every attempt | 4.3 | D-0088 |
| minor: S8 and "one evaluation per arm" | Taken: one pre-registered campaign per arm and world family, with the runs per arm stated | 4.1 | D-0089 |
| minor: spec cosmetics | Requested | 16.5 | none |
| minor: `σ̂²_train` | Taken: the 10-seed re-estimate is printed beside the count of PPO attempts kept | 4.3 | D-0088 |

**Answers.**

1. **Loader.** Yes, through env_spec 14.7 and its 16 item 16 refusal tests. Protocol 4.1 states that
   T2.2 tests the dev-declared and undeclared cases.
2. **B2.** Option (a). A dev-world smoke run may show its author whether the code runs, how fast it
   runs, and whether it crashes. It computes no NS and no profit score.
3. **The pilot.** It runs after G2's freeze and after T2.9's probe.
4. **The duty map** is 10.10. `experiments/evaluate.py` is built in T2.8, with the order-invariance
   test written test-first in T2.2. The lead should confirm these two assignments (see doubts in the
   evidence note).
5. **Retries.** The ledger note made before the retry. T3.7a's code asserts the key, and the
   integrity-auditor's T3.7 review reads it.
6. **T3.4.** See M4 above.

## prof-stats

| Finding | What changed | Where | Decision |
|---|---|---|---|
| **B1** task order against the protocol | The task graph is the lead's. D-0081 adds T3.7a, and the lead enforces at dispatch T3.3a before T3.5 and T3.6, and T3.7 after T3.7a. Protocol 10.1 lists every ordering, and 7.7 names T3.7a and gives the texts T3.7a and T3.8 should carry. On (c): there is no seed rule, and 10.10 gives T3.5's real duties | 7.7, 10.1, 10.10 | D-0081, D-0090 |
| **M1** no sensitivity record for H2 | Recorded before T3.7 from S7's 30 dev pairs, both as a function of `σ_d` and at its estimate:<br>- C2.1's and C2.2's MDE, `≈ 3.08 σ̂_d / √120`;<br>- TOST power at `δ`, `2Φ(δ√120/σ̂_d - z_{0.9875}) - 1`.<br>It is printed next to H2 and in 13.2's not-distinguished sentence, and it is on section 12's list of values that are not deviations | 1, 7.8, 12, 13.2 | D-0090 |
| **M2** no timing rule for cuts | A cut that removes confirmatory status, a family, a seed set or an arm is decided only before the first official run of its campaign. A table gives the latest point for each, and there is a row in 11.1 | 10.9, 11.1 | D-0090 |
| **M3** calibration rules | Spec-side, fixed now in env_spec 5.3 (D-0083), before T2.4 reads M5 sales. The protocol cites 5.3 for suspect runs, the holdout, the candidates and the criterion. The specification is selected by that criterion, and T2.4 only records the result | 3.5, 8.2, 10.1, 16.1 | D-0083, D-0089 |
| m1 pilot NS is the selected maximum | Taken: the within-world bootstrap interval, S7's winner's-curse label, and "the trigger reads a point estimate" | 10.1, 13.5 | D-0090 |
| m2 PS is this planner's | Taken. 5.6 says so, PS is printed beside the oracle's `NS_h` and the exact-DP share, and prof-stats reviews T3.3a | 5.6, 10.1, 10.10 | D-0085 |
| m3 error rate per direction | Taken. `α` is per direction (up to 0.025 each way), and the count is of comparisons, not tests | 7.5 | D-0090 |
| m4 split outcome and coverage | Taken. The split-outcome sentence was added, and every interval is labelled 97.5% | 13.2 | D-0090 |
| m5 spec cosmetics | Requested | 16.5 | none |
| m6 PLAN.md says IQM | PLAN.md is outside my scope. For the lead: add "the confirmatory test is protocol 7.2" to PLAN section 4 | none | none |

**Answers.**

1. T3.7a; its text is in 7.7.
2. Yes, at dispatch under D-0081 (10.1). Edited dependencies wait for Q-024.
3. The formulas are above. They come from S7's dev runs and are recorded as a decision before T3.7.
4. No. "A cut ... may be decided only before the first official run of the campaign it affects"
   (10.9).
5. env_spec 5.3 fixes all three and the count-family choice before T2.4 first reads M5 sales.

## prof-advisor

| Finding | What changed | Where | Decision |
|---|---|---|---|
| **B1** heuristic class may be weak | `heuristic` is class H*: base-stock, or (s,S) where the order fee matters, on the inventory position, with markdowns triggered by expiring stock and an optional overstock trigger. This is Fadda et al. 2024's best policy, adapted to one price per SKU per day.<br>- Per-SKU values are formulas of observed fields: a censoring-aware rate, env_spec 7.1's critical ratio, the order-up-to level, the perishable cap, the reorder gap, the thresholds.<br>- The 30 attempts tune only `θ`, at most 15 shared values with ranges and attempt-0 values fixed now.<br>- The formulas are the class: changing one after attempt 0 is a deviation.<br>- The paper claims neither the class nor joint pricing and ordering as new.<br>- The two limits the scout raised (FIFO markdowns, the per-SKU budget) are stated in 4.10 | 1, 4.1, 4.10, 13.2 | D-0092 |
| **B2** gym-invmgmt prior misread | The prior is restated matched on information:<br>- blind RL about 58 to 64 against blind heuristics at 56 to 61;<br>- the blind stochastic planner at 66, the blind certainty-equivalent one at 49;<br>- informed RL at 73 to 75 against informed heuristics at 70 to 72;<br>- MSSP-I (95) as the oracle's analogue;<br>- field DRL beats incumbents;<br>- classical base-stock policies are near-optimal;<br>- "a tuned H* could tie or beat `ppo` here".<br>StoreBench is moved to H5. The rest of the protocol had no other such sentence | 1 | D-0079, D-0092 |
| **M1** no confirmatory RQ3 if H2 fails | H4a, a direction-free slope test: 9 family-directions in both directions at `0.025/9`, needing no nominal advantage. Its lower side is H4b's condition 2. 8.6 and 13.2 carry its sentences | 1, 7.5, 8.4, 8.6, 13.2 | D-0084 |
| **M2** "long-horizon" | Dropped. The paper says "50 independent single-item pricing-and-ordering problems over 180-day episodes". If Hari wants the term (Q-021), a cut-lookahead planner check would have to be registered before the freeze | 7.6 | D-0090 |
| **M3** Q-020 open | Stated as a freeze condition for Hari | 14 | none (Hari's) |
| **M4** bite check before the campaign | Adopted, on dev worlds. It runs in T3.3a on the frozen simulator, oracle only, seed 1000, outermost levels. It is report-only, with the written reason: it shows whether the optimum moves, not whether the arms are disturbed, and 6 worlds at one seed are too thin to remove a pre-registered test | 8.9, 10.1 | D-0091 |
| minors: Gioia and Dehaybe; PLAN wording; title; spec cosmetics | Gioia is now in the scout's table; Dehaybe is the scout's. PLAN and the title are the lead's and Hari's (Q-021). Spec cosmetics: 16.5 | none | none |

**Answers.**

- **Q1:** see B1.
- **Q2:** the paragraph in section 1 (H2, "Prior").
- **Q3:** "As `<family>` moved `<direction>`, the trained policies' advantage over the tuned heuristic
  declined / rose / did not change by an amount the design could establish" (8.6). It stands
  whatever H2 shows.
- **Q4:** no such evidence is offered, so the claim is dropped.
- **Q5 to Q7** (the contribution box, which reader changes which decision, RQ3's one sentence against
  Brandimarte and Gioia) are for the lead's package. The protocol facts they can draw on:
  - H4a and H4b are confirmatory per family-direction;
  - there are three visibility groups (8.3);
  - the shift range is fixed before data (8.1);
  - 13.2 fixes the H2-fails sentences.

## integrity-auditor

| Finding | What changed | Where |
|---|---|---|
| B1 (T0.7 to T0.9) and B2 (the freeze sequence) | The lead's and Hari's. The header states D-0080: the signed commit is the pre-registration, nothing changes between the passes and the signature, T1.9 freezes and tags it, and the freeze record names the commit hash | header |
| M1 pilot enforcement | Closed by D-0081: the pilot runs after T2.12, and the lead enforces it at dispatch (10.1) | 10.1 |
| M2 D-0071, D-0079 and D-0072 need Hari | Hari's signed acceptance, under T0.8's signature, is a condition of the freeze. If he overrules, sections 1, 7.5 and 13 change before it | 15 |
| minor: D-0062 citations | Taken: "D-0062, as carried by D-0077" | 1, 7.2, 7.6, 13.4 |
| minor: abstract-only label | The scout's | none |
| minor: the movable tag | Taken: the freeze record names the commit hash | header |

## Task-text changes (D-0081 until Q-024)

Under D-0081, the protocol governs where a task's text differs. When Q-024 lets tasks be amended,
these texts should become what the protocol states:

| Task | New text, or the change | Protocol |
|---|---|---|
| T3.1 | implements class H* of 4.10 from observed fields, with attempt 0's `θ` | 4.10 |
| T3.2 | a stochastic rolling-horizon planner with a censoring-aware forecast and joint pricing | 4.9 |
| T3.3 | adds the exact-DP quality report in both price modes | 4.5 |
| T3.3a | deps T2.12 and T2.9; prof-stats added as reviewer; includes the bite check | 10.1, 8.9 |
| T3.5, T3.6 | dep T3.3a. T3.5: "`E` from measured throughput, `σ̂²_train`, the flatness doubling; `K` = 10 is fixed", reviewed by prof-stats and prof-rl | 10.1, 10.10 |
| T3.4 | the agreement rule of 4.3 | 4.3 |
| T3.7a, T3.8 | the texts in 7.7 | 7.7 |
| T2.2 | adds the seal refusal tests and the runner's order-invariance test | 4.1, 4.7 |
| T2.8 | runs on train worlds; builds `experiments/evaluate.py` | 4.2, 10.10 |
| T2.9 | adds the dev-window end-game probe that gates tuning | 4.7 |
| T3.9 | covers every arm | 4.7 |
| T4.3 | the cost pilot runs on a train world and writes no score | 9.5 |

## What the protocol needs from env_spec

Two small items, both in 16.5:

1. cite protocol v1.4 and the signed commit at the freeze;
2. name T3.3's exact-DP report among 14.6's uses.

Everything else v1.4 uses is already in the spec, and 16.5 lists it.

## Owned by others, and open

- **Hari:**
  - Q-020, parts (1) and (3), before the freeze;
  - acceptance of D-0071, D-0079 and D-0072 under T0.8;
  - Q-023 (C14 extended to shift worlds and to the loaded family);
  - Q-024;
  - Q-021 (the title).
- **The lead:** the G1 package's weakness 3, PLAN.md section 4, and the dispatch-time orderings of
  D-0081.
- **prof-or:** must check that 4.10 matches the literature (prof-advisor B1 asks for that check).

## v1.4.1

Answers sim-engineer's v1.4 cross-check, ledger note seq 483 (`G1-round1-spec.md`, "v1.4 cross-check").
sim-engineer fixes X2, X3 and X7 in the spec. The protocol side changes only these, plus the version
on the status line:

| # | Where | Change |
|---|---|---|
| X1 | 4.9, Horizon row | The observation gives only F = 14 days of calendar (env_spec P05, section 10). So beyond it, `pto`'s forecast uses weekday and season only, with no events or SNAP days. P05 is not changed |
| X4 | 16.1, the section 5.2 row | The draw cites D-0083, which superseded D-0070, D-0065, D-0069 and D-0052, in place of D-0070 |
| X5 | 15, the store and SKU rule row | "meets env_spec sections 8 and 10, P12", in place of "sections 10 and 18" |
| X6 | 10.10, duty map | The duties the spec assigns are added. **T2.4:** env_spec 5.2's check before G2, and 5.3 item 6's records. **T2.5:** the P42 share check (env_spec 7.1, P42). **T2.8:** the capacity check on train worlds (env_spec 7.1). **T2.9:** the Q_max check (env_spec 6, P07) |

No hypothesis, threshold, arm or analysis changed, and no decision was needed.

## v1.4.2

Answers X8: sim-engineer's D-0093 (ledger note seq 487), which supersedes D-0083 and moves the margin
band's trigger to before T2.4 reads any M5 sales. The protocol changes these, plus the version on the
status line:

| Where | Change |
|---|---|
| 2, 3.5, 8.2, 8.3, 13.1, 15, 16.1 | Every in-force citation of D-0083 now cites D-0093, 12 lines in all. Where a citation names a supersession chain, it reads "D-0093, which superseded D-0083, and through it ...". D-0083 remains only inside those chains |
| 3.5 | The band rule is no longer restated. It now cites env_spec 5.2 step 0, which governs (D-0043), and keeps only the protocol's own two points: P30 is never on section 12's list of values that are not deviations, and the lead enforces the order at dispatch (10.1) |
| 10.1 | Checked against spec 5.2 step 0 as now written. The ordering bullet ("T2.4 reads M5 sales only after the margin band P30 is recorded") already matched. The second bullet, "Before any elasticity estimate ... before the first registered run that computes an elasticity estimate", carried the old trigger. It now reads "Before T2.4 reads any M5 sales: the margin band P30 is recorded, as env_spec 5.2 step 0 says (3.5)" |
| 12, 10.10, 15 | These carried the same old trigger, so they are aligned too (they are knock-ons of X8):<br>- section 12's P30 sentence ("once the first elasticity-estimating run has started") now reads "once it is recorded before T2.4's first run that reads M5 sales";<br>- the T2.5 duty row now has the same trigger;<br>- the register row "Margin band before elasticity estimates" has its current-rule column updated, with D-0093 added |

No hypothesis, threshold, arm or analysis changed, and no protocol decision was needed. The trigger
is the spec's (D-0093, D-0043).
