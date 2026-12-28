<!-- task:T2.4a | reviewer: integrity-auditor | verdict: pass | 2026-12-28T12:58:35Z | S-0445 -->
## Evidence checked
Round 4: does my pass of event 3906 hold for code.tree e34f6164...? Read at main 19990fe. All sales are simulated; data/raw was not opened. The count R-20261228-121759-274aa8 was not opened, and prof-stats' report of this round was not read. `./h check` shows no line but PASS.

**The difference.** I read all of the change in fit.py and worldcheck.py since df5f4f5 (this morning's state), the new test_cal_days.py, the changed tests, the new rows of the breaks, D-0409, D-0411, the author's answers and section 3 of T2.4's brief. configs/calibration, check_param_file.py, src/storegym and uv.lock have the IDs of this morning. No line of the fit, s_i, the labels, the rules or the scores is touched.

**The runs.** 13 of the 14 have ended, all with exit 0, a clean tree and run-operator's signature.
- Their commits are 35b515b, 2b09187, 71433d3 and 19990fe; the breaks run stands at c098441. The eight IDs that I compared at each of the five are the same: the two calibration folders, the configuration, check_param_file.py, src/storegym, uv.lock and T2.4c's two files. The last two have the hashes of my third report.
- The seven records that name their code give e34f6164..., no stale file and no uncommitted change.
- Every command carries D-0407's three variables. Neither run environment holds a package named analysis, scripts, experiments or tests; the storegym installed in run-env-t23e equals src/storegym.
- The page of what each run must show (8028fee) is an ancestor of the first run's commit.
- 333 tests passed, by stdout.log.

**The comparison with this morning's runs,** by the page's commands, run by me: 64 comparisons over the four recovery sets, both studies and the full size. Each ended with 0. So no estimate, label, score or parameter file has changed, and every number of days that both forms have is the same. The four files of the full size have the same hashes too.

**My own trial of event 3917, played again** with the new code (one run, scratch, not registered): 20 items, one of which has all 70 days set aside. This morning's file printed 70. Now outside_span gives items 1 and the reason, in total and in every class. Listed and fitted days are gone, the shares have three decimals, and the levels at which one or four items have a day are closed. The number 70 stands nowhere but as another department's price bound.

**Every way of event 3917**

| Place | State |
|---|---|
| 1, days in lift_above_8 | closed: gone for good |
| 2a, outside_span, with fitted | closed; listed is gone too |
| 2a, the mean in price_variation | closed: gone |
| 2b, suspect and suspect_share | closed by the same table, with the reason in the record |
| 3, days in dispersion_limits.holdout | closed: gone |
| 4, lasting_share_at_level | closed, also if only the lasting or only the other days are those of few items |
| 5, a department of exactly five | closed: the median alone |
| the look before the commit | share_off_reference closes by itself; the other two rest on items_with_an_unscored_holdout_day, which the brief asks us to read |
| worldcheck.py | asked the same question, and changed |

**The author's five further ways** are real, and I had missed them: the listed days, a share with all its digits, zeros beside few items that moved, few lasting or few other days at a level, and the number of items that moved beside a small department. Each is closed in the code that I read, and each has a test and a break.

**The test** goes through one item and four items, takes the open file alone, gets the two numbers back from a share with all its digits, combines two at a time, and compares with the days as the files were written. That is what I asked for.

**The break kit.** R-20261228-123219-5463fd was still running and had no result. R-20261228-114816-f5dba8 was made on the branch at 63f49b8, where both calibration folders have the same tree IDs as main. It shows 56 breaks, all 21 new ones among them: 56 caught, 0 red without a break.

**Not checked:** I made no breaks of my own and did not run the test suite, because the machine is overloaded. I did not open the 200 sets one by one. That no M5 value was read rests on the author's statement and on the code, as before.

## Findings
- [minor] **truncated_mass may stand** (known weakness 3). The fixed sentence of env_spec 5.2, which Hari signed, prints the mean with the smallest and the largest, and event 2914 allows these two ends over five items or more. One thing to know: a SKU's mass is a function of its s_i alone, so with all digits the two ends give the s_i of two unnamed SKUs exactly. The paper and the report print them in per cent, as the text says. No change is needed.
- [minor] **The result of the whole break kit is missing.** See the condition below.
- [minor] **If a class or a level is closed in T2.4's run,** the report needs the row among the deviations (T7.1) that D-0411 and the author's page name. T2.4's brief should name it too, so that it is not forgotten. In my small trial it did occur for the suspect days; in the full-size set it did not.
- [minor] **What stays open is told openly** and I accept it for this file: weight (event 3533), the median of an odd number of items (event 2914), and three numbers at a time. Together with another open file, such as T2.10a's report, it has to be asked where that file is reviewed.

## Questions
1. For run-operator or the lead: what does R-20261228-123219-5463fd show? Expected are 235 breaks, 235 caught and 0 red without a break.

## Verdict
pass, on one condition: **R-20261228-123219-5463fd ends with 235 breaks, 235 caught and 0 red without a break.** I do not wait for it, because all breaks of this round were caught on identical trees and the change is closed by reading, by the test and by my own trial. The freeze has to wait for it. If it shows anything else, this pass does not hold and the task comes back to me. The pass is for code.tree e34f6164fee4523e5ab3db45a8ef9c9c29642f728b39403330080cae62a267f5, analysis/calibration 6061e2ed..., tests/calibration b76a1e86... and src/storegym efdd946d..., and takes the place of the one in event 3906, which must not be used for a freeze.
