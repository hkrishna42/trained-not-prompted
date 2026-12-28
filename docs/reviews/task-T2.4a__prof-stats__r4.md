<!-- task:T2.4a | reviewer: prof-stats | verdict: pass | 2026-12-28T12:59:22Z | S-0445 -->
Round 4: does the pass of event 3901 hold for code.tree e34f6164fee4523e5ab3db45a8ef9c9c29642f728b39403330080cae62a267f5? Yes, on one condition about the breaks run, given under Verdict.

## Evidence checked
- **The difference.** I read `git diff a6b30f64..35b515b0 -- analysis/calibration` (fit.py, worldcheck.py) in full, `tests/calibration/test_cal_days.py` in full, and the trace's changes. Of the changes to test_cal_pipeline.py I read a part. No later commit touches analysis/calibration, tests/calibration, configs/calibration, src/storegym or uv.lock. At HEAD the trees are 6061e2ed, b76a1e86, 6ab9bc1d, efdd946d and 1cd25ae8, as on the page of expected results.
- **The rules.** D-0409, D-0411, event 3917, docs/review_responses/T2.4a-round4.md and T2.4a-expected.md, env_spec 5.1 to 5.3 and 6, docs/ops/merge_day/brief_T2.4.md sections 3 to 5.
- **New runs against this morning's, my own comparisons** (`diff -q`, or `diff` of two `jq -S` outputs). No difference in any of these:
  - estimates.json, skus.json and parameters.json of the four recovery sets (R-20261228-121930-0868f9, -122040-1b68bc, -122224-b03d12, -122345-c76fe4 against -093850-5446c5, -093944-f1df09, -094049-b55d2a, -094134-a50f1c);
  - result.json without `code` of the same four, so every check and error;
  - result.json without `code` of both studies (-122516-547622 and -122536-557ff5 against -094227-a181ae and -094242-e9facf);
  - the full size (-124619-500c8e against -100648-4feb08): estimates, weak_estimates, skus, parameters (without the data path), and test_store_parameters.json (without the path, its hash and report.days). For that last file the command prints differences only, and it printed none;
  - the fields not changed on purpose: the closed record of the full size and of recovery-changes, and the open record of recovery-zinb.
- **The fields changed on purpose.** I set old and new side by side in the closed records. In recovery-changes the suspect days (4,924), the days set aside (4,581), their class counts, both shares off the reference price and all nine lasting shares are the old numbers. In recovery-zinb the suspect days (14,088) and their class counts are.
- **The other runs.** R-20261228-121829-6c8162: 333 passed. The four checks of the parameter files (-125042-cdf80d, -125048-613e07, -125053-f80c71, -125058-f30a0d): 0 problems each.
- **Runs counted.** The ledger has 14 runs of this task from main since event 4006, and the package's table names 14. The six runs before them are the author's, from the branch, and T2.4a-round4.md lists all six.

## The three questions
1. **Does the difference touch an estimate, a choice, a limit or a verdict? No.** Every changed line builds a report or closes a part of one. The likelihood, the fits, `s_i`, the labels, the candidates, the choice between them, the price bounds and the 10% test on corners are not touched. `too_many_corners` is worked out before anything is closed.
2. **Do the runs show it? Yes.** The files that carry the estimates, labels and parameters are the same, for four sets and the full size. The study fails its criterion as before: 82.5% where 87% was asked, and 2.59 where at most 1.7 was.
3. **Can a reader still judge the fit? Yes.** The scores, the holdout checks with their number of days, the source counts, `s_d`, omega, the reference effect and the price bounds all stand in the open record as before. Three decimals are enough for a share of days. A closed share still says how many items are behind each kind of day, which is the warning a reader needs about a price level. Findings 1 to 3 say what the text around these numbers has to add.

## Findings
- [minor] 1. **`price_variation` now describes other items than before.** It leaves out the items whose price never moved on a fitted day. That is right for the small groups, but it makes a department look better identified than it is. In recovery-seldom the median number of fitted days off the reference price goes from 21, 14 and 21 to 24.5, 21 and 28 in the three departments, on the same data, because 4 of 18, 6 of 17 and 2 of 15 items never moved. The record's own words do not say so; only a comment in the code does. T2.4's report has to say with every such figure: "of the items whose price moved on a fitted day, <n> of <items in the department>". Where <n> is left out because of a small department, it gives `items_with_no_own_estimate` over all items instead. No change of code is needed.
- [minor] 2. **The brief names two numbers that may be closed and need a row among the deviations; there are more.** env_spec 5.2 also asks for the corners by source and for the distribution of the static gain over list, and worldcheck.py now closes either if one to four SKUs of a source have one, or if one to four have a SKU-world that is no corner. Add both to section 4 of brief_T2.4.md. If the corners of the `data` SKUs are closed, the report for G2 still gives the answer of the 10% test and the number of SKUs with a corner.
- [minor] 3. **A share printed as 0.0 beside five or more items means less than 0.0005, not none.** None is `items` 0. The report says it that way.
- My five minor findings of round 3 are answered: the command now says `smoke`, the trace has the figures of R-20261228-094242-e9facf with 18 departments and a standard error of 4.1 points, the cause is told apart for `data` and `weak`, and the direction of the error has its sentence. For T2.4c's two files the page gives the IDs; the freeze decision still has to give them.

## Questions
None that has to be answered before this pass.

## Not checked
- I did not wait for the breaks run R-20261228-123219-5463fd. Its log had no result when I looked.
- I ran no Python and no test.
- I did not read the 21 new breaks, the changes to test_cal_worldcheck.py and test_cal_recovery.py, or all of those to test_cal_pipeline.py.
- I did not compare weak_estimates.json and true_values.json of the four recovery sets, nor the old and new form of the changed fields in recovery-nb and on the full size.
- worldcheck.py's new form rests on its tests. No registered run has played it on written worlds, because none exist.
- Whether a small group's number can still be worked out is the integrity-auditor's question. I have not read that report, or whether it exists.
- I did not open the count R-20261228-121759-274aa8.

## Verdict
pass, for code.tree e34f6164... with src/storegym efdd946d... and uv.lock 1cd25ae8..., and for no other tree. I do not wait for the breaks run. The pass holds on the condition that R-20261228-123219-5463fd shows 235 breaks, 235 caught and 0 tests red without a break, and that a ledger note under T2.4a says so before the freeze decision cites this pass. If it shows anything else, the pass is suspended and the point comes back to me. The change moves no estimate, and the runs show that on the files that carry the estimates. What the open record no longer says can be made good by three sentences in T2.4's report and one line in its brief, so none of it holds up the code.
