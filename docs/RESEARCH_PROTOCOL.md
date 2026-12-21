# Research protocol (pre-registration)

**Status: DRAFT v0.** protocol-author completes it in task T1.5; the board reviews it at G1; it is then
frozen (`./h freeze add protocol`) and tagged `prereg-v1`. After the freeze, any change is a deviation
(section 10).

Items marked **[default]** are starting values proposed with the plan. They are not yet justified and
must each be confirmed or replaced, with a reason, before G1. Items marked **[open]** have no value yet.

## 1. Questions and hypotheses

Each hypothesis names its comparison, its metric and the result that would count against it.

| ID | Hypothesis | Comparison and metric | Counts against it |
|---|---|---|---|
| H1 (primary) | A policy trained in the simulator outperforms the best prompted language model on held-out worlds. | Paired difference in normalised score, PPO minus the best prompted model, on the language-model subset of test worlds. | The 95% interval of the paired difference includes zero or lies below it. |
| H2 | The trained policy differs from the tuned heuristic and from predict-then-optimise. Two-sided: we do not presume the direction. | Paired difference in normalised score on all test worlds and seeds. | Not applicable; both directions are reported as findings. |
| H3 | Practice and policy-as-code each improve a language model over day-by-day prompting. | Paired differences against the same model's prompted arm, on the subset. | Interval includes zero or lies below it. |
| H4 | The trained policy's advantage over the tuned heuristic shrinks as the test world is shifted, and there is a shift size at which it is gone. | Paired difference against shift size, per shift family. | The advantage does not decline over the pre-registered range. That would also be worth reporting. |
| H5 (stretch) | RL fine-tuning improves a small open model over its untrained self, and brings it above the larger prompted models. | Paired differences on the subset. | Interval includes zero or lies below it. |

Anything examined beyond these is exploratory and labelled so in file names, tables and prose.

## 2. Environment

Defined in `docs/env_spec.md` (task T1.6), frozen with this protocol. Summary: one store, 50 SKUs
**[default]**, 180-day episodes, one decision per day per SKU (price from a bounded discrete set, order
quantity in case packs), lead times, shelf life with first-in-first-out spoilage, lost sales (the
agent sees sales, not demand), holding cost, fixed cost per order. Whether there is a cash floor that
ends an episode is **[open]** and decided with prof-or.

## 3. Worlds

A world is (store, 180-day window, parameter draw).

| Family | Stores | Windows | Count | Used for |
|---|---|---|---|---|
| train | 6 of the 10 stores **[default]** | earlier years | 24 **[default]** | training |
| dev | same 6 stores | a later, disjoint year | 6 **[default]** | tuning, prompts, pilots |
| test | 3 held-out stores **[default]** | latest windows | 12 **[default]** | the one official evaluation |
| shift | test worlds with one family moved | same | per section 8 | transfer study |

One store is kept in reserve **[default]** and touched by nothing, for a possible reviewer-requested check.
A unit test proves that test and shift worlds share no store-window and no parameter draw with train
and dev. Test and shift configs are sealed at G2.

## 4. Arms

| Arm | Tuning budget on dev (attempts) | Notes |
|---|---|---|
| naive | 0 | fixed list price, order to replace yesterday's sales |
| heuristic | 30 **[default]** | base-stock or (s,S) with newsvendor ratios, markdown rule |
| pto | 30 **[default]** | predict-then-optimise with online estimation |
| ppo | 30 **[default]** | single-file PPO, shared per-SKU policy |
| llm-A, llm-B, llm-C | 8 each **[default]** | prompted, models chosen by Hari (H2), exact IDs frozen at T4.4 |
| llm-A-practice | 0 extra; K = 5 dev episodes **[default]** | reflection notes carried forward |
| pac-A (and pac-B if budget allows) | 30 iterations **[default]** | model writes the policy file; who edits and how is **[open]** |
| sft-small (stretch) | set in the T5.1 design memo | LoRA with GRPO on one 24 GB GPU |
| oracle, hindsight | none | reference bounds, not competitors |

A tuning attempt is one registered `tune` run in a `lab-autoresearch` loop. Budgets are reported in the
paper. A change counts as an improvement only if it exceeds the noise band measured from three
evaluations of the untouched baseline **[default]**.

## 5. Metrics

Primary: normalised score `NS = (J - J_naive) / (J_oracle - J_naive)` per (world, seed), where `J` is
episode profit and all arms share the demand draws for that (world, seed). Not clipped.

Secondary: raw profit; fill rate; share of days with a stockout; units spoiled; price changes per
week; survival rate if a cash floor exists; for language-model arms, counts of invalid actions,
refusals and timeouts, tokens and cost per episode.

Which bound normalises the score (model-oracle or hindsight) is **[open]** until T3.3 shows which is
tight enough to be informative; the other is reported alongside.

## 6. Seeds and sample sizes

- Evaluation seeds per world: 10 **[default]** for arms that run without model calls.
- PPO training seeds: 5 **[default]**, raised to 10 if the pilot (T3.5) shows the standard deviation of
  dev score across seeds above 0.05 **[default]**. The rule is applied once, recorded as a decision,
  before any test run.
- Language-model subset: 6 test worlds by 2 seeds, 12 episodes per arm **[default]**. The subset is
  drawn at random with a recorded seed at T2.12, before any language-model test run.
- Every seed that runs is reported. No seed is replaced.

## 7. Analysis plan

For each arm: interquartile mean of NS with a 95% stratified bootstrap interval (seeds resampled within
world, 10,000 resamples **[default]**); the two-level bootstrap (worlds, then seeds) alongside it;
performance profile; per-world table.

For each pre-registered comparison: paired difference on identical (world, seed) pairs with a bootstrap
interval, and the share of pairs on which the first arm wins.

Number of pre-registered comparisons: stated in the paper; no correction is applied, and the reader is
told so **[default]**.

Episodes that end early keep their profit at termination and earn nothing afterwards. Runs that crash
for infrastructure reasons may be retried with the same seed; both attempts are in the ledger. A run
that finishes is never rerun.

## 8. Transfer study

Every frozen arm is evaluated, without retraining or retuning, on the test worlds with one family
shifted at a time:

| Family | Levels **[default]** |
|---|---|
| price sensitivity (elasticity scale) | 0.5, 0.75, 1.25, 1.5, 2.0 |
| demand level | -40%, -20%, +20%, +40% |
| lead time | +1 day, +2 days |
| spoilage rate | 1.5 times, 2 times |
| unit cost | +10%, +20% |

The ranges come from the calibration report's uncertainty (T2.4, T2.5), so the shifts represent how
wrong the simulator could plausibly be. PPO retrained inside each shifted family gives the reference
for the transfer gap. Heuristics that estimate online keep doing so; statically tuned parameters stay
as tuned. Language-model arms run on a reduced grid if the budget requires it, fixed before testing.

## 9. Rules that close forking paths

- Train on train worlds, tune on dev worlds, evaluate once per arm on test worlds.
- Prompts, policies and configs are frozen (`./h freeze add arm:<name>`) before the arm's test run.
- No arm, world, seed or metric is dropped after test results exist.
- Invalid language-model actions use the fallback in `docs/env_spec.md`, fixed before testing.
- If a simulator bug is found after G2: decision record, board review, fix, new freeze, and every
  official run is redone. Old runs stay in the ledger, marked stale.

## 10. Deviations

A deviation is any difference between this frozen document and what is done. Each needs a decision
record naming the section, the reason and the effect, a review by prof-stats, and a line in the
paper's deviations table. The lead lifts the freeze only for that change.

## 11. What will be reported regardless of outcome

All arms and all seeds; tuning budgets; dev and test scores side by side; counts of failed and retried
runs; the deviations table; cost and compute; limitations, including that every result is in
simulation and that price sensitivity is weakly identified in the calibration data.

## 12. Open items to close before G1

- [ ] Every **[default]** confirmed or replaced, with a reason
- [ ] Cash floor: yes or no
- [ ] Which bound normalises the score, and the rule for deciding at T3.3
- [ ] Who edits the policy in the policy-as-code arm (scripted API loop or coding agent)
- [ ] The context policy for language-model arms (window, notes, token budget)
- [ ] The fallback action for invalid language-model output
- [ ] The reproduction tolerance for T3.10 (exact match expected on CPU)
- [ ] Store and SKU selection rule for calibration
