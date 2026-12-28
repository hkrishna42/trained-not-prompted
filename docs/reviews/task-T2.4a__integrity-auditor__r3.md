<!-- task:T2.4a | reviewer: integrity-auditor | verdict: pass | 2026-12-28T10:39:06Z | S-0445 -->
## Evidence checked
Round 3, second part. Read at main df5f4f5. My own runs were made in a throwaway clone, one process at a time, on simulated sales only. data/raw was not opened.

**Lab checks.** `./h check` shows PASS on every line (C4: 568 runs unchanged; C5: 22 data files). `./h scan --all` has no hit in this task's files.

**What changed since my pass.**
- I read the additions of 56b94f6..e19fe29 for event 3606. Since then nothing changed in analysis/calibration, configs/calibration or check_param_file.py. In tests/calibration only seldom_t24a.py, its tests and the list of breaks changed, and I read that difference: the two figures of D-0375 set nothing, and the criterion is judged as before.
- In src/storegym I read the difference of env.py since 1951e45: only StoreEnv.reset differs. world.py, params.py and assign.py are the same as at 1951e45. analysis/calibration imports nothing from access.py or text.py.

**The runs.** All 15 have a ledger record with exit 0 and a clean tree, signed by run-operator.
- Their commits are 2ca03a0, d9b17e7 and fc383de. All three are on main, and the six tree IDs that the page names are the same in each and at df5f4f5.
- The records of the seven runs that name their code have code.tree b0d7b9c5..., no stale file, no uncommitted change and the same hashes of the simulator's four files and uv.lock.
- The page of what each run must show (2d14add) is an ancestor of the first run's commit. The page of expectations for the new figures is ac90de7, 06:45 UTC; the run started at 09:42.
- The eight commands that I opened carry PYTHONPYCACHEPREFIX. Seven of the folders were looked at and hold no file.
- 313 tests passed, by stdout.log. The four files of the full size have the page's hashes.

**The page's comparisons, run again by me, with the exit code of each command.** Both blocks: 4 recovery sets, the study's two parts and the full size, against main's runs before round 2 and against the worktree's. Every one ended with 0 and printed no difference, the closed files included.

**The breaks.** In R-20261228-095414-8e8b5d 17 breaks name one of the nine red tests, and for 12 of them all named tests were red without the break, as event 3877 says. That note was filed at 10:17:18, before the repeat began. In R-20261228-101742-88d2dd no test is red without a break, and for all 214 breaks exactly the named tests are red. So the repeat proves all 214 by itself.

**The study.** The criterion fails: 82.5% (standard error 0.85 points, 600 departments) and 2.59, against 87% and 1.7. Drawn SKUs: 86.8% (0.72 points, 588 departments) and 2.19; with omega held 92.2% and 1.33. At the floor of omega: 41.6% (4.1 points, 18 departments); with omega held 92.1%. These are the figures of R-20261228-094242-e9facf, and the package tells the failure openly.

**Reproduced.** Seed 240430 drew recovery-seldom. I ran it in my clone at df5f4f5 **with T2.4c's two files (d5fbe04) added**, with the Python of the runs' own environment and the three settings of D-0407. estimates, weak_estimates and skus equal those of R-20261228-094134-a50f1c byte for byte. Both parameter files are equal but for the data's path and the hash that follows from it, and result.json is equal but for the code block.

**The environment of the runs** (run-env-t23e-2). Its site-packages holds no package named analysis, scripts, experiments or tests. The installed storegym equals src/storegym. The two .pth files hold the usual lines of virtualenv and setuptools.

**The acceptance.** Each part was checked in rounds 1 and 2, and nothing since then undoes one. The last part, the freeze, is still to come and is T2.4's condition.

**Not checked.** I did not repeat the 200 sets, the full size, the breaks or the whole test suite. That no M5 value was read rests, as in rounds 1 and 2, on the author's statement, on the code, which takes its folder as an argument, and on a search by name in round 1; I did not search again.

## Findings
- [minor] **D-0406 gives a wrong reason for leaving tests/ as it is.** It says that no freeze, choice or claim rests on a program started as python -m tests. The study is started as python -m tests.calibration.seldom_t24a, and its figures go into T2.4's report and the paper. Tried: with a foreign package named tests later on the path, that package's seldom_t24a.py played in place of ours. The runs on file are not touched, because their environment has no such package. Asked for: a correction on record, and "tests" among the names looked for in the environment if the study is ever run again for a claim.
- [minor] **The freeze row of docs/ops/merge_day/brief_T2.4.md does not name T2.4c's two files,** though the package says that the freezing decision will. The sha256 at d5fbe04: analysis/__init__.py dc333475c2b9ce1a27d1c73bb22b59c440f974e552d257a5bffe44c7fef37751, scripts/__init__.py 6239dd897732eaf8694868f91fb6de549eafa7557a4ab769b414289189a259cb. Name git's tree ID of src/storegym too (efdd946d...): importing storegym also loads __init__.py, access.py and text.py, which the row leaves out.
- [minor] **The parameter file will declare the old texts.** configs/params/operating_t25.json names env_spec 1.3.1 and protocol v1.5.8, and T2.4's file carries that on under operating_parameters_from. I compared the 48 rows of env_spec's parameter table: the amendment changed wording and definitions (P06, P07, P12, P19, P20, P28, P37) and no value. T2.4's report should say that the operating values were written under the old texts and the fit was made under the amended ones.
- [minor] **The trace quotes the study from a worktree run** (R-20261228-053835-183406), as it says itself. T2.4's report and the paper have to cite R-20261228-094242-e9facf, with the standard errors and the numbers of departments.
- [minor] **The breaks kit** counts a break as caught without asking whether its tests were green before. The author and the lead say so. It does no harm while red_without_a_break is 0, so that number has to stand wherever the kit is cited.

## Questions
1. The lead's question: may the runs stand although analysis/__init__.py and scripts/__init__.py came after them? **Yes, no run has to be repeated for them.** Each file is one comment line. They only decide which folder Python takes, and the runs' environment had no other folder of these names. A recovery set fitted with both files in place gave the same files. This holds if the two files reach main as they are in d5fbe04, if T2.4c brings no change to analysis/calibration or tests/calibration, and if the freezing decision names both. If one of these is not so, ask me again.
2. For the lead, not a condition of this pass: where will the correction to D-0406 stand?

## Verdict
pass. The acceptance is met but for the freeze itself, which comes next. The runs were made from main at the hashes to be frozen, they show what was written down beforehand, and the page's comparisons, which I ran myself, find no difference. The one run that did not meet the page is on record with its cause, and its repeat stands by itself. The failed criterion for s_i is reported as a failure. This pass holds for code.tree b0d7b9c5..., analysis/calibration bf9ac5f0..., tests/calibration 04687f1a... and src/storegym efdd946d..., and for no other state. It is no permission to read M5: the conditions in section 1 of T2.4's brief come first, among them the freeze and my look at the checkout and the new environment.
