<!-- task:T3.3 | reviewer: prof-or | verdict: pass | 2026-12-25T23:00:47Z | S-0445 -->
## Evidence checked
Read on main (bbb6461): docs/review_packages/T3.3.md, docs/T3.3_reference_bounds.md, docs/review_responses/T3.3-pass-D0288.md, the parts of T3.3-round1.md that answer my findings and its marked corrections, D-0288, D-0295, ledger events 2427 and 2527, experiments/refdp.py from CANDIDATE_DAYS to choose (AgeAware, Choice.act, actions, simulate), the weekly long-lead test in test_choose.py and about the first 110 lines of test_age_aware.py. In round 1 I read refmip.py in full; `git diff --stat 88ac14d main` over experiments, src, tests and the lock shows only t33_report.py and its test added since the planner's merge. I did not open refmip.py again; the report says it is unchanged.

Disclosure: I asked for the age-aware family (event 2425), so I am partly judging an answer to my own request. Its form, its rule for staying in and its end were fixed by prof-advisor. I have not read prof-rl's round 2 report.

Provenance: `./h check` shows no line other than PASS. `./h run show` on all eight cited runs: dirty false, exit 0, status ok; kinds as the package states. Tests log: 189 passed. Every `_pass` flag and `complete` is true in the six check runs.

Recomputed by jq and awk from the cited runs' rows, not from the report's tables:
- lead_time R-20261225-204937-dc24ec: D 9,599, 18,609, 21,827, 21,250; fixed set of 38 SKUs, ceiling 42.5%, 25.6%, 28.8%, 35.0% of D; shares of D and ceilings by kind; no oracle row above its bound; 0 replans, 0 misses, 0 price clips. All equal to the report.
- naive_all R-20261225-214013-49bce9: 482 rows, naive ahead on 3, beyond 1.96 standard errors on 2 (SKU 17 at +4 seed 2, by 1.73; SKU 19 at +6 seed 1, by 1.25). Equal to the report.
- run 2 R-20261225-221202-532bb3: expectimax 52 cases, largest relative difference 6.5e-15; sequences 13 of 13; hindsight 39 cases, none below; route3 32 SKUs, dual never below exact, looseness 0.036% to 4.1%; branches 16 cases, negative_gaps 0, largest |z| 0.74.
- quality R-20261225-193612-d6dcdc: 43 of 54 solved, 33 distinct, largest gap 4.2e-7 of D.
- full_size R-20261225-193607-94c150: 0 violations and 0 price clips in both regimes. On the 12 SKUs that play the restricted DP at seed 0, five times the budget adds at most 1.7 of profit (SKU 5).

By reading: AgeAware's level covers days t to t+L, which is what an order landing on the morning of t+L must protect until the next one lands; the variance is the zero-inflated negative binomial's; W and the trigger use ages S-k to S-1, consistent with write-off of age S-1 at day's end.

Not done: I ran no code (Q-030). No finding below depends on a run I could not have.

## Findings
**Round 1's findings**
- My round 1 blocking finding, age-blind plans read on the wrong day: **closed**. The order is read at day t+L-1 at the projected stock and the price at day t at the shelf stock. A weekly-pattern test at L = 4 plays the branch alone against a weekday-aware rule; the author reports that it fails on the old code. No replans and no misses at any level.
- Major, no optimality evidence for the plans that carry the profit: **closed**. Every kind of plan now has exact gaps on solvable instances, including two truly starved long-lead cases, in both D* and V*. The two worst round 1 cases fell from 23.6% to 8.2% and from 28.6% to 15.6% of D*. The gaps that remain are stated, and the full-size ceiling is given as a ceiling only.
- Major, D-0232's fired wrong-if unreported: **closed** (D-0283, then D-0295). The new top of the grid, z = 3, wins 8 of 16 age-aware plans at nominal. That is disclosed. The whole extension was worth 25 at nominal and about 6 at the far levels, so I do not ask for more.
- Major, naive ahead on SKU 28: **closed**. With 2,000 paired paths on every SKU not planned exactly, at four levels and four seeds, SKU 28 never trails. The two remaining leads are under 0.01% of D.
- Major, D is largely naive's losses: **closed for T3.3**. D is reported by SKU and seed. How the paper prints and uses it belongs to T1.11, which I reviewed separately.
- Major, route 3 validated only on tiny cases: **closed** by the 32 full-size SKUs at T = 180. The margin is now rightly called empirical.
- The minors are answered. On plausibility: the median SKU changes price about 0.2 times a week, so protocol 5.5's label would not apply to the oracle's episodes on that criterion. SKUs on the restricted DP reprice 3.5 times a week, which no store would allow, but holding the oracle to the constrained regime costs only 204 of stated profit, about 2% of D.

**New findings**
- [minor] The reference note is stale in places. Its opening says it contains no result, but it now quotes many. Section 3 ("What its value is", "What it bounds") and section 8 ("Long lead times", "Fast sellers' values") list the candidates without the age-aware rules, which carry 45.5% and 51.9% of D at +4 and +6. Correct this before anyone quotes the note.
- [minor] The wrong label in `oracle_vs_naive_seeds_0_3` is assigned to T3.3c, but T3.3c's acceptance text covers only hindsight's memory. Record the label there or in another task, or it will be lost.
- [minor] The task's evidence field still cites round 1's runs and D-0251. Update it to the final runs and D-0295 when the task is closed.
- [minor] `AgeAware` stops with an assertion if two prices tie at equal distance from list. That is unlikely, but it would abort an official episode. Check the base index of every perishable on T2.6's worlds before the freeze, or settle the tie by decision.
- [minor] At +2 the restricted DP carries 83% of D, and the five-times-budget comparison exists only at nominal. The check that would support the wording: `refdp.plan` at 5 x BUDGET for the SKUs that play the restricted DP at d_L +2, +4 and +6, seed 0, stated value beside the played one. It informs wording only and does not reopen the planner.

## Questions
None that must be answered before this pass. The five minors should be answered in writing or fixed when the files are next opened.

## Verdict
pass. The acceptance text is met: a model-oracle with true parameters and no future noise, and a hindsight relaxation, each with a written argument that says where it bounds and where it does not, both checked against independent brute force on tiny instances. Protocol 10.10's row is met too: oracle-list, the quality report and the normaliser decision (D-0295) exist and rest on clean runs from main. My blocking finding and all five majors are closed. What I put my name to is limited. The oracle is a strong reference planner, not an optimum. At nominal the evidence for it is good: exact and restricted plans carry about 90% of D there, and a larger budget adds almost nothing. At long lead times about half of D rests on rules of the heuristic's own kind at true parameters, on one constructed world and, for the ceiling, one seed. The documents say this, and the paper must too. Nothing here speaks for calibrated worlds; T3.3a has to show that.
