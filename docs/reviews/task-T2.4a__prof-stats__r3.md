<!-- task:T2.4a | reviewer: prof-stats | verdict: pass | 2026-12-28T10:35:52Z | S-0445 -->
## Evidence checked
Round 3, by the context of rounds 1 and 2 and of events 3188 and 3587. Leaving s_i alone has its independent opinion in event 3349, so that finding of round 2 is settled. I ran no Python (Q-030), opened nothing in the raw data folder and read no M5 sale or price. Every number below comes from simulated sales.

- **Code identity:** `git rev-parse` gives bf9ac5f0... for analysis/calibration, the same as at e19fe29, whose additions I read for event 3587. tests/calibration is 04687f1a..., src/storegym efdd946d..., and configs/calibration, check_param_file.py and uv.lock are as in round 2. The five fits and the two study runs record code.tree b0d7b9c5..., no uncommitted change and no stale file.
- **Changes read since then:** the whole diff of seldom_t24a.py, its tests and the breaks; world.py, env.py and params.py of the simulator, but not access.py and text.py, from which this code takes nothing. The rule for a SKU's source, the grid, `quantile`, `season_of` and `static_profit` are not touched. env.py changes only the opening stock and the capacity of an episode.
- **Runs from main:** I opened ten results and the log of the tests (313 passed). Of the four checks of a parameter file I opened two. All of the task's runs from main ended with exit 0 and are not marked dirty.
- **Compared by diff:** the four recovery results equal those of round 2 but for the code block, and so do the estimates of all four sets and of the full size, and the parameter files of recovery-nb and recovery-seldom. The 200-set repeat equals R-20261228-053835-183406 in every field that both have.
- **Count of runs:** since event 3588 the ledger has 29 runs of this task: 5 of the author's for round 3, 8 trials of check_param_file.py on older fits, and 16 from main. The package lists all 16, the breaks run that did not meet its page among them.
- **`./h check`:** no FAIL.

**Event 3587, point by point**
1. *Standard error with the department as the unit:* done. `pooled` has the formula I gave, and the test's case is right by hand (3/8). The new figures were declared as added after the old ones were known, and they set nothing.
2. *No comparison of the drawn SKUs with 87% and 1.7:* done in the trace's words for the report.
3. *Counterpart with omega held:* done. It takes the same SKUs at the same places in the table, by the label and the omega of the fit, and tests and breaks cover that.
4. *Two sentences on the split envelope:* done.

**What R-20261228-094242-e9facf shows**

| Items | omega | Coverage | Standard error | Departments | Root mean square z |
|---|---|---|---|---|---|
| rest on their department (the criterion) | estimated | 82.5% | 0.8 points | 600 | 2.59 |
| drawn | estimated | 86.8% | 0.7 points | 588 | 2.19 |
| drawn | held | 92.2% | 0.4 points | 588 | 1.33 |
| drawn, omega at its floor | estimated | 41.6% | 4.1 points | 18 | 7.12 |
| the same | held | 92.1% | 2.4 points | 18 | 1.38 |

The criterion of 87% fails by more than five standard errors, so chance does not explain it. For the drawn SKUs about two thirds of the shortfall from 95% goes away when omega is held. At the floor nearly all of it does.

**The nine tests that were red without a break.** The cause in event 3877 is right by the code: check_world refuses a world without the mark of fitted data in every registered run but a smoke run. What the repeat had to show was filed first (event 3877, the repeat is 3878). It shows 214 of 214 caught and none red without a break, so the kit's looser way of counting does not matter there.

**Acceptance.** Every clause that this task's code, runs and pages can meet is met. One is still open: the freeze.

## Findings
- [minor] **The page would repeat the mistake.** The breaks command in T2.4a-expected.md still says `--kind dev`. If the runs are ever made again it gives nine red tests again. Put smoke there, with a pointer to event 3877.
- [minor] **Figures to replace in the words for the report.** The trace quotes the scratch run and says "at most 21 departments". It is 18, with a standard error of 4.1 points. T2.4's report takes R-20261228-094242-e9facf, and so should events 3361 and 3362 be read, which name the older run.
- [minor] **The cause differs by label.** With omega held the coverage rises for the data SKUs (85.6% to 92.5%) but not for the weak ones (92.5% to 91.2%, standard error about 1 point each). The sentence that the shortfall comes largely from having to estimate omega holds for the drawn SKUs as a whole and for data, not for weak.
- [minor] **The drawn SKUs' estimates are too steep on average in this set.** The mean error of the log of the elasticity is +0.096 with omega estimated and +0.093 with it held. The worlds draw around the estimate, so they do not mend this. It is one hard simulated set and a few SKUs with a true elasticity near zero may carry the mean, so it says nothing about M5. One sentence in T2.4's report is enough.
- [minor] **The two files of T2.4c are not on main yet.** I agree that no run has to be repeated for them if each holds one comment line and nothing else. The decision that freezes the code should give their hashes and say that this was looked at.

**On the brief.** It did not hint at a verdict, and it names the failed criterion, the first breaks run and the open points.

## Questions
None that has to be answered before this pass.

## Verdict
pass. I would put my name to this code being frozen before the first M5 sale is read. It does what the text in force says at every point I traced, the estimates have not moved since round 1, the runs exist at the hashes to be frozen, and the one result against us is reported as a failure with its uncertainty. The pass is for code.tree b0d7b9c5... with src/storegym efdd946d... and the uv.lock of these runs. T2.4 starts only after the decision that freezes them. If one of them changes first, other than by the two comment files of T2.4c, the change comes back to me. The privacy rules and the repeat of the comparisons are the integrity-auditor's.
