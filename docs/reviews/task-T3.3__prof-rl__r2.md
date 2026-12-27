<!-- task:T3.3 | reviewer: prof-rl | verdict: pass | 2026-12-25T23:01:48Z | S-0445 -->
## Evidence checked
All read-only. The guard refuses my own Python and test runs (Q-030), so I recomputed with jq from the run rows and reran nothing.

**Provenance.**
- `./h run show` on the eight cited runs: all exit 0, dirty false.
- `git rev-parse` gives experiments tree e9366fb at 88ac14d, 021ddc0, 4ac5cae and d5670fe, the commits of the seven check and test runs. `git diff --stat d5670fe main -- experiments src tests uv.lock` shows only `t33_report.py` and its test added since. The cited checks ran on the final planner.
- `./h check`: no FAIL, C14 intact. `./h run list --kind official`: none. No test world has been touched.

**Runs opened, with what I read or recomputed.**
- R-20261225-193618-f27fde: 189 passed (stdout.log).
- R-20261225-221202-532bb3:
  - expectimax 52 cases, largest relative difference 6.5e-15; sequences 13 of 13; hindsight 39 cases, none below.
  - monte_carlo: 3 instances by 200 seeds, 0 violations, every |z| at most 0.53.
  - branches: from the 16 rows, `chosen` equals the candidate with the smallest exact gap in 16 of 16. Chosen gaps are 3.4% to 15.6% of D* (age-aware, 6), 0.2% to 3.7% (restricted, 6) and 2.6% to 5.5% (age-blind, 4). No negative gap; largest |z| 0.74.
  - route3: 32 SKUs, none below the exact optimum, looseness 0.036% to 4.1%.
- R-20261225-193612-d6dcdc: 54 rows, 43 solved, 33 distinct, no negative gap, largest oracle gap 4.2e-7 of D.
- R-20261225-193607-94c150: 200 SKU rows over seeds 0 to 3. No J above its hindsight bound; 0 misses, replans and clips. Recomputed shares of D: restricted 77.1%, exact 12.8%, age-aware 8.9%, age-blind 1.3%.
- R-20261225-204937-dc24ec: recomputed from the rows, D = 9599, 18609, 21827, 21250 at d_L 0, +2, +4, +6. The fixed-set ceiling is 42.5, 25.6, 28.8 and 35.0% of D on 38 SKUs. No J above its bound; 0 misses, replans and clips; hindsight ran at all four levels.
- R-20261225-214013-49bce9: 482 rows. Naive is ahead beyond 1.96 se on 2 (SKU 17 at +4 seed 2; SKU 19 at +6 seed 1) and ahead at all on 3.
- R-20261225-214018-1b780b: the points below 2 days gained 0 at every level; no age-blind or base-stock winner sits at a grid edge.
- R-20261225-225623-264319: the tables agree with my recomputation. 0 differences from the four references, and 0 hindsight rows changed by the planner. I read the comparison code in `t33_report.py`; it counts length mismatches and leaves out only CPU keys.

**Code and documents.** The final `refdp.AgeAware`, `age_aware_candidates` and `choose` against ledger event 2427 section 1(A); `test_age_aware.py` (the rule written out by hand, separately from refdp); the `refmip.bound` change (only a switch that forces route 3). Also `T3.3_reference_bounds.md`, `T3.3-pass-D0288.md`, `T3.3-expected.md`, the marked corrections in `T3.3-round1.md`, D-0279, D-0288, D-0295 and event 2527.

**One artefact I looked for and did not find.** At nominal, stated D exceeds realised D on all four seeds (10456, 8552, 11371, 10135 against 9599, 7838, 10518, 9439), which could mean naive's expected profit is understated. I joined naive_all's rows with full_size's by SKU and seed. Realised naive is above its stated value in 44 of 85 SKU-mornings. Of 22 SKUs, one is above on every seed and two are below on every seed. The excess is concentrated in SKUs 41 and 30. That looks like episode noise in a few volatile SKUs, not a bias.

**Not checked.** I did not rerun the tests or any section. I did not read the other reviewer's round 2 report.

## Findings
**Round 1 findings, each judged on the cited runs**
- Closed (was blocking 1): the age-blind and base-stock branches had no comparison with an optimum. `branches` values every candidate exactly at L = 1 to 4. Base-stock was a candidate there but was never the one chosen, so its gap where chosen is unmeasured; it carries 0.2% and 1.0% of D at +4 and +6.
- Closed (was blocking 2): D-0232's wrong-if had fired unrecorded. D-0283 and then D-0295 record it, and the grid run shows no edge winner left in those two families.
- Closed (was major 3): the mix of branches at long lead times is now reported by level, with the ceiling on one fixed set of SKUs and prices read on the 12 SKUs exact at every level.
- Closed (was major 4): route 3 is checked against exact optima on 32 full-size SKUs, hindsight runs at every shifted level, and the margin is called empirical (D-0279).
- Closed (was major 5): the replans' cause was found and fixed; 0 replans and 0 misses in the cited runs.
- Closed (was major 6): D-0235's wrong-if is now judged on every SKU not planned exactly, at 4 levels by 4 seeds. The two leads are 0.009% and 0.006% of D.
- Closed (were minors): distinct cases, D's concentration, the end game, and stated against realised over seeds.
- The six statements I said I would reject are corrected or marked. NS_h's looseness is given by level (4.5, 3.2, 2.9, 2.7% of D).

**New findings**
- [minor] The argument note is stale on the age-aware family in four places. Section 3, "What it bounds", describes a restricted SKU's plan as the better of the restricted DP and the age-blind candidates. Section 3, "What its value is", and section 8, "Fast sellers' values", call only age-blind and base-stock values estimates. Section 8, "Long lead times", first sentence, omits the family. It carries 45.5% and 51.9% of D at +4 and +6. The conclusion (not an optimum, not a bound) does not change, but this is the written argument the acceptance asks for. Correct it before `./h task done`.
- [minor] The quality report's near-zero gap is a result on the instances that could be solved. The 11 unsolved rows are all restricted, at shelf lives 5 and 7, which are the hard ones. The paper must not quote 4.2e-7 of D without "43 of 54 solved, the unsolved all restricted at S = 5 and 7", and must print the `branches` gaps beside it.
- [minor] The lead-time table is one seed. Stated D over seeds 0 to 3 runs from 18554 to 19571 at +2, 19180 to 22410 at +4 and 18420 to 21474 at +6 (naive_all). These ranges overlap, so seed 0 supports "D is about twice nominal at every shifted level" and no ordering among +2, +4 and +6. Say so beside the table.
- [minor] z = 3, the top of the age-aware grid, is chosen in 8 of 16 age-aware SKU-pairs at nominal. D-0288 rightly forbids a second extension, and the author discloses it. The note's limits should say the family's top edge still binds at nominal.
- [minor] Records. The task's `evidence` field still cites round 1's runs and D-0251. The harness stores D-0283 as superseded by D-0295, but D-0286 only in text. The label in `oracle_vs_naive_seeds_0_3` puts the 16 age-aware rows under age-blind (36 = 20 + 16); it must be fixed in T3.3c before anyone quotes that metric.

**Carried forward, not held against T3.3**
- At +4 and +6 the order-up-to rules carry 45.8% and 52.8% of D, so the reference planner there is largely a rule of the heuristic's kind with true parameters. H4 must not read a rising NS at those levels as a policy closing on an optimum. T1.11 owns the scale.
- T3.3a still owes oracle, naive and hindsight on the 30 dev pairs. Everything here is on constructed worlds, not T2.6's.

The brief did not hint at a verdict. The package summarises the work but points to every run.

## Questions
None that must be answered before this verdict. For the record at T3.3a: does the planner run in time on T2.6's worlds, and does any arm exceed hindsight there? Either failure reopens it under D-0288.

## Verdict
pass. The acceptance text is met. The model-oracle and the hindsight relaxation each have a written argument, and both agree with brute force on every tiny instance tried, with hindsight never below an exact optimum. Protocol 10.10's row is met: three arms, the exact-DP quality report, and the normaliser decision on validity alone (D-0295). Both of my blocking findings are closed by cited, clean runs on the final code, and the figures I recomputed from the rows match the documents. What remains is wording and records. The pass covers validity and honest description. It does not say the oracle is near-optimal: on small solvable instances its chosen plans fall up to 15.6% of D* short, and at full size only a loose ceiling is known. The paper must keep calling it a reference planner.
