<!-- task:T2.10a | reviewer: prof-stats | verdict: pass | 2026-12-28T14:53:15Z | S-0445 -->
Round 3 (review requested in event 4200). Code read: merge 5602b9e336392df2f529da74429c1176c8f31434, folder analysis/realism tree 264541f3f15c881f831eae31ca3ed50b06166bed, the same on main today (b2a7899de4fa80c7889af0200d28a1fc0d703a43). Count read: R-20261228-121759-274aa8.

## Evidence checked
- Read: the package's section "Round 3"; the changes of analysis/realism, the definitions and the expected outcomes since 62738ec, which I passed (event 3804), and since 8413d1b, on which I answered in event 4113; D-0436; events 3837, 4002, 4116, 4139; docs/ops/merge_day/brief_T2.10.md.
- The count's result.json, marks_before_the_count.json, stdout.log, rates.csv, sizes.csv, verdicts.csv and its ledger entries. The recounts below are mine, with jq on these files. They are checks and not figures to cite.
- **The marks.** 220, of which 218 hold, none is missed and 2 are not tested. By kind 70, 70 and 80, as rates.json has them. 600 sets sized and 600 judged, none without a fit.
- **The record against the single sets.** I counted unlike, within the limit, not settled and "a difference is there" again from verdicts.csv for all 741 lines of single rows. All 741 agree with result.json.
- **The planted sizes.** The true difference of every planted fault lies within 0.0001 limits of 1 or of 2.
- **The two marks that are not tested** (light tail of twice the limit in the slowest group, nb and edges) were named in the file written before the first fit. 81 and 96 sets can have such a fault, fewer than the 100 asked for. It was found in each of them, and in 170 of 170 in zinb.
- **False claims of a difference,** right simulator with true values, without the edge rows of 2.4: daily sales 108 of 3,000, zero days 175 of 3,000, weekdays 54 of 1,800, prices 17 of 600, high days 155 of 3,000. That is what 1.5 and 1.6 promise, about 5 percent and up to 7.5 for zero days.
- **The link between weeks** is above 0.4 in 94 of 10,800 rows of the fitted right simulator. So D-0374's line is passed by chance in about 1 percent, and its own condition for being wrong has not come true.
- **What the count is tied to.** `git diff 35b515b main` shows no change of compare.py, sides.py, rates.py, rates.json, analysis/calibration or src/storegym. The rule for a repeat (event 3837) does not apply.
- R-20261228-141145-de24bb, all of analysis/tests at 11e88718, which has the same analysis/realism tree: exit 0, 1313 passed, the number predicted. R-20261228-140518-b13315 at 5602b9e3: exit 0, 232 breaks, 232 caught, none red without a break.
- `./h check`: 16 PASS, no FAIL.

Not checked: I ran no program and no test of this task, only commands that read. I did not read the new tests, nor the change of the breaks and the test kit. I saw no report made with this count; that report.py accepts it follows from the code, not from a trial. The guard refused me a hash command, so that the files are unchanged rests on git and on `./h check`. Whether the open files give an item away is the integrity-auditor's question (events 4082 and 4139).

## Findings
My two conditions of round 2 are met: the count is on record with no missed mark, and the tests have passed from main. My minor of event 4113 is closed: a zero-day row says where the withheld look decides its verdict. That a run which only asks for --help is no fit is right too.

I have no blocking finding. The one major finding is about T2.10's brief and not about the definitions or the code of this task.

- [major] docs/ops/merge_day/brief_T2.10.md, section 3, tells T2.10's text to say: "Not settled" is no sign of a fault and no confirmation. That is the sentence of my second blocking finding of round 1. It was taken out of the report, and a test keeps the report from drawing such a conclusion. The count now shows that it is wrong in most rows:

| Rows, fitted simulators | Right one not settled | Wrong by exactly the limit, not settled |
|---|---|---|
| daily sales, zero days, high days | 1 of 9,000 | 4,755 of 12,000 |
| prices, all three sources | 46 of 1,000 | 956 of 2,000 |
| weekdays | 823 of 1,800 | 793 of 1,800 |

  In the weekday rows the verdict tells nothing between the two. In daily sales, zero days and high days a right simulator is almost never "not settled" on independent days, and a simulator wrong by the limit is so in about four sets of ten. On recorded sales whose weeks hang together a right one will get this verdict more often, by an amount nobody knows. The brief has to drop "no sign of a fault" and let the text give the rates of the row, as the report does. I missed this line in my message before this report. It has to be changed before T2.10's text is written. It does not hold up T2.10a.
- [minor] The slowest group's light tail. The report says that the calibration's own error there is smaller than a tenth of the limit, as a median over the sets. True, but the passes follow that error from set to set. With each kind's 200 sets in quarters by own error, the quarter in which it goes most against the fault has 18, 15 and 16 passes of 50 (nb, zinb, edges), and the opposite quarter has none. The brief's section 3 takes this up, marked as added after the count, with figures from a registered analysis. That is the right way, and the line of a tenth stays where it was set.
- [minor] The same section names volume groups 4 and 5 for the fitted simulator's too few zero days. In the count group 3 of zinb belongs to them: its median own error is 0.25 limits, and a surplus of exactly the limit passed in 33 of 200 sets. The report names that row; the text should too.

**What the count does and does not show.** On independent simulated days, with the true form of the model given to the fit, a right simulator is called unlike in 0 to 3 of 200 sets in any row, and a fault of twice the limit is always found where it could be tested. It does not show the rates on recorded sales, and it has none for the in-sample side. "Within the limit" does not exclude a fault as large as the limit where the calibration errs the other way: a surplus of zero days of exactly the limit in the slowest group passed in 180 to 191 of 200 sets. The report says all of this, and the paper has to keep it beside the rows.

## Questions
None that has to be answered before this verdict. The major finding needs a written answer before T2.10 starts.

## Verdict
pass. The acceptance is met: the definitions stood before the code, the code does what they say, its tests pass from main, and planted misfits of each kind are flagged while a right simulator is not, at rates written down beforehand. The pass holds for the tree 264541f3 of analysis/realism with this count. What is left of the acceptance is the freeze under the name realism, which has to come before the first read of M5.
