<!-- task:T2.4a | reviewer: integrity-auditor | verdict: pass | 2026-12-28T04:46:12Z | S-0445 -->
## Evidence checked
Round 2, at main 95cdfe6. No M5 sales or price value was read and I did not open the raw-data folder. `./h task show` told me that prof-stats has passed round 2; I did not open that report.

- **Read:** the package's round 2 section, T2.4a-round1.md, the expected-runs page, the changed parts of the trace, D-0329, D-0335, D-0336, event 3188; the whole diff of analysis/calibration and scripts/check_param_file.py from 13a5428 to 43de6d6; the diff of the sets' file; seldom_t24a.py; the tests of the small-group rule and of the dispersion question.
- **Trees.** analysis/calibration, tests/calibration, configs/calibration, scripts/check_param_file.py, src/storegym and uv.lock are the same at HEAD as at 43de6d6. The script's sha256 is the one that the package gives. The two frozen documents, src and uv.lock have not changed since 13a5428.
- **The 15 runs of the package:** all by run-operator, status ok, exit 0, not dirty. The seven that record the code (four recovery runs, both studies, the full-size fit) have tree edad26e5..., no stale file and no uncommitted change. The expected-runs page was committed at 03:50:54Z, before the first of them (03:59:45Z). The one failed run under the arm calibration since round 1 is T2.10a's.
- **Compared with the author's runs:** the checks, errors and metrics of the four recovery runs are equal, and estimates, skus and weak_estimates are equal byte for byte, for the full size too. Both studies are equal but for the code block. The estimates of the three old sets equal those that I checked in round 1. The hashes of the 8 new simulated files are those on the page.
- **Order for the new set.** Its limits and the criterion (da8bb41, 02:22:38Z) come before its first fit (R-20261228-022251-bb2960) and before the repeat (R-20261228-022355-b90a78). Both record da8bb41, without uncommitted changes. No older limit has changed. The run without a fit came first, and it foretold that the criterion would fail.
- **Reproduced in a scratch clone** (sampling seed 240428, which drew recovery-seldom): simulated files, closed files, checks and errors identical. The study without a fit: identical. The suite: 299 passed. I did not repeat the 200 fits.
- **The failed criterion** is reported as failed in the answers, the trace, the page and the package: 82.5% and 2.59 against 87% and 1.7. The run's result has these figures. Its label counts confirm the estimates left out for their sign: 11 of 5,815 and 69 of 4,185.
- **Attack on the open record.** I ran the program on six mixes of chosen items by department (7/6/1, 6/5/3, 8/2/2, 9/1/0, 5/5/4, 3/3/3) and looked for each hidden number among the open ones, and as an open total less open parts of the same name. Nothing of a group of one to four items can be read or worked out. What agrees does so by chance: a shared bound of 100, omega at its fixed floor, small counts. Single items' numbers appear only as a median, quantile or end of a group of five or more, which event 2914 allows.
- **Eleven breaks of my own,** one of them the survivor of round 1: ten caught, that one among them; one not (first finding).
- **No-read.** I searched the author's transcript again (2,305 calls now) for the raw folder's and the competition's names: no hit beyond those of round 1. A search by name is not proof.
- **`./h check`:** all PASS. **`./h scan --all`:** no hit in a file of this task.

**My findings of round 1**
1. Blocking, small groups: **answered.** The rule is one function over the finished record, for both programs, and it holds under the attack above.
2. Major, the 5% question: **answered.** The new test catches my break.
3. Minor, D-0145's check: **answered, and reviewed here.** A DATA row fails if its file is not registered, is gone or has changed. A break of it is caught, and the four fitted files pass.
4. Minor, 23c9203: **answered** in the trace, with both pairs of figures.
5. Minor, the runs' state: **answered.** The runs are made at the present hash, and are made again if the code changes.

**The question of event 3188 to me.** The second count, of drawn SKUs in a department with omega at its floor, over departments with five items or more, is right under D-0329. One corner is in the second finding.

## Findings
- [minor] **No test sees it if estimates of the wrong sign enter the errors of `s_i`.** Place: recovery.py, `log_elasticities`, `if beta < 0`. Case: I took such estimates in, as if their sign were right, and all 299 tests passed. The code is right and the published counts add up. What settles it: a test with one estimate of the wrong sign, whenever the folder is next changed. It is no reason to change it now.
- [minor] **In one corner the two open records together tell a single item's label.** Case, on made-up numbers: department A (9 items) is at the floor of omega, B (6 items) has no drawn SKU, C has one item. The world check then prints null for B's spread, which says that B has none. The fit's count "elsewhere" is 1, so C's item is drawn, and the counts by source say which label it has. No estimate, price or sale is told. What settles it: a sentence in the list "What stays open for a small group", and a look at it if T2.4 has a small department.
- [minor] **"0 failed" for recovery-seldom must not stand alone.** Its limits are wide on purpose, and the repeat of the same form fails. Wherever R-20261228-040327-be214f is cited, R-20261228-040449-9f193b belongs beside it.

## Questions
None that has to be answered before this pass.

**What I will check at the freeze and at G2:** that the freeze decision names the hashes of event 2888, point 7, and that of scripts/check_param_file.py; that it cites runs made at those hashes; that code and text are compared once more after Hari's ruling on the reserved items, X9 included; and that T2.4's first run that reads M5 comes after the freeze.

## Verdict
pass. My blocking finding is repaired at its root and held when I attacked it. The major one has a test that catches the very break. Every run traces to a clean commit, the limits are older than the fits that they judge, and the drawn set came back byte for byte. The one result that goes against the lab is reported as a failure, with its criterion left as it was. The acceptance is met as far as it can be before the freeze, which is still to come. This pass is for the code at tree edad26e5... and for no later version.
