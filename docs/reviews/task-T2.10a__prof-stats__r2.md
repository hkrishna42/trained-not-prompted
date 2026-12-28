<!-- task:T2.10a | reviewer: prof-stats | verdict: pass | 2026-12-28T09:13:47Z | S-0445 -->
Round 2. Commit read: 36a154d58a70b521568c0304a7a9564a9ef7b1a9, on main by merge 62738ec72c956a30c1ce604b8b98d516126560fe, folder analysis/realism tree 9f9e0e84bad0169294b0d50220021ef46252d151.

**What this pass covers.** The definitions (ninth version) and the code, as far as the acceptance can be met before the count. The clause on planted misfits is not met yet, because the count has not been made. This verdict does not stand for that clause.

## Evidence checked
- Read: the package's section "Round 2" (as it lies in the main checkout, not yet committed), docs/review_responses/T2.10a-round1.md, the change of the definitions 91b9908..36a154d, T2.10a-expected.md sections 7 to 16, decisions D-0374 and D-0388, events 3752 and 3753.
- Read: the change 1cc950d..36a154d of compare.py, sides.py, rates.py and rates.json (rates.json has none), and report.py. Of the tests I read those that hold my own points: the link between weeks, the direction of the leans, high days by the second implementation, the set's list price in the count, each simulator's own threshold in the count, the two new counts, the fitted simulator's own error, the days left out, the sentence on a hidden fault.
- `git diff --stat c2df1c8 HEAD -- analysis src/storegym uv.lock`: the tested commit and main differ only in src/storegym/env.py and text.py (T2.3e). The realism code takes `quantile` from env.py, and the change does not touch that function.
- Logs of the registered runs. R-20261228-081057-8e925d: 286 passed, at c2df1c8, same tree 9f9e0e84. R-20261228-081348-3de587: 167 of 167 breaks caught, none red without a break. R-20261228-080911-edadc1: 0 of 7,410 verdicts and 0 of 1,580 sizes changed, no departure from section 16.
- Worked out by me from tables/rates.csv of R-20261228-080253-0ef57d (development sets, not results). They agree with the author's figures:
  - The fitted right simulator shows a difference in 43 of 150 zero-day rows, against 4 of 150 with true values.
  - With true values and without the edge rows it shows one in 17 of 570 rows.
  - The link between weeks is above 0.4 in 5 of 540 fitted rows.
  - In volume group 5, a surplus of zero days of exactly the limit, fitted, is within the limit in 30 of 30 sets. One of twice the limit is unlike in 30 of 30.
- The report on simulated files (R-20261228-080948-819d4a, result.json): the opening sentences, the sentences beside the comparisons and what is said of the count. Its count is the test kit's stand-in.
- `./h check`: 16 PASS, no FAIL.

Not checked: I ran no test and no program of this task, and made no clone, because the guard refuses me the clone and my Python command. For tests and breaks I rest on the registered logs. I did not read every new test or every break, and of figure.py only the first 80 lines. I did not look at the drawn figure. That the tests were red on the old code rests on the author's word. The lead's 3,531 passed on the merged tree is not registered, and I found no registered run of these tests from main in the ledger. Whether the open files give a single item away is the integrity-auditor's question; I did not try to attack them. I have not read the auditor's report of this round.

## Findings
Round 1's three blocking findings, the major one and the minors on the program are closed, in the text and in the code:
- The rate for a fault of exactly the limit names its values, and the fitted one stands beside it.
- "Not settled is no sign of a fault" is gone, and nothing takes its place as a conclusion.
- How often a right simulator shows a difference is counted, fitted and with true values, and stands wherever a row claims one.
- Each held-out row that resamples weeks has its own number for the link between them, with a line fixed beforehand, and the rates say which way they lean on recorded sales.

The two changes in the comparisons are sound. One set of days for both sides is in the simulator's favour; the report says so and measures what it does to the verdicts. One threshold and one limit for high days touches the in-sample side only.

I have no blocking and no major finding.

- [minor] Definitions, section 4: the fitted right simulator's own error is recorded "in the fault's direction". For "k too small" and "weekdays late" the code takes the absolute difference (rates.py, `worth`), so there it has no direction and is never negative. The sentence that the calibration's own error can hide a fault can therefore never appear for daily sales or weekdays. The first sentence, with the row and its count, still does. One line in the definitions or in the report should say that a missing second sentence means nothing in these rows.
- [minor] The second sentence stands from any negative median on, however small. At an own error of 0.02 limits, "so the calibration's own error can hide a fault as large as the limit" would claim a cause that the number beside it does not carry. The number is printed, so a reader can see it.
- [minor] "`<x>` percent of all days" (1.4): the program divides by the listed days inside the reference price's span, not by all days. "Of the days that would otherwise count" is what it computes.
- [minor] The brief that sent me here says that after a pass only "a two-line confirmation, nothing more" will be asked. I judged from the evidence. The confirmation cannot be a formality, for the reason in the next section.

A repair of the first three in rates.py has to come before the count, since the count is tied to that file's hash. None of them needs one: words in the definitions, or in report.py, which the count is not tied to, are enough.

**What has to hold before I confirm this verdict for the closing of the task**
1. The count is made from main and its record is there. I will read its marks, above all the missed and the untested ones. A missed mark is a finding to be explained and is not repaired by moving a limit.
2. The registered run of analysis/tests from main, with the group figures so that the figure's tests are not skipped, passes.

**The package's question 3, whether anything speaks against the count now.** Nothing in the definitions or the code. One matter of order: the report refuses a count if the tree of analysis/calibration has changed since, and T2.4a is still open in the ledger, though both its reviewers have passed it. Make the count when that tree is final. If the tree changes afterwards, the count has to be made again with new seeds, after the first one has been seen.

**For T2.10 and L5, not a fault of this task.** In the slow groups the fit leaves too few zero days, always in the same direction. On M5 a claimed difference in the zero days of groups 4 and 5 may be the calibration's own bias, and "within the limit" there does not exclude a surplus as large as the limit. The report prints both. The paper has to carry it beside those rows.

## Questions
None that has to be answered before this verdict.

## Verdict
pass, for the definitions and the code at 36a154d. The report can call the simulator unlike the data where it is, each printed rate names what it was counted on, and the faults that I called blocking are gone from the text, the code and the tests that I read. What is missing is the count and the registered run from main, and I confirm the task only on these two.
