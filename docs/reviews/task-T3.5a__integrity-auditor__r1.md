<!-- task:T3.5a | reviewer: integrity-auditor | verdict: revise | 2026-12-28T08:50:44Z | S-0445 -->
## Evidence checked
All on main at cde1943. My own runs were in a scratch clone (scratchpad/ia-t35a, with t42d-env, Python 3.12.13), one process at a time. They have no run ID.

- **Code.** I read all of `experiments/evaluate.py` and its diff 5cfa320..464619a. Its sha256 is 4e5be568a8f50506... on disk, at the merge 5b248b7, and at 3b5add4 and 31d1031, the commits of the four runs. The merge's first parent is 82775f8, and the runner there is dc9e15bc..., the "before" of run 3.
- **Decisions and events.** D-0267, D-0269, D-0342, D-0345, D-0371, D-0377, D-0382; events 3570, 3579, 3648, 3658, 3751; protocol 8.1, 8.8 and 10.8.
- **The four runs,** by `./h run show` and their files. All are `ok`, exit 0, `dirty` false.
  - R-20261228-080741-43df01: 666 passed.
  - R-20261228-083150-32354b: 38 breaks, 38 caught, 29 selections pass unchanged. Its `result.json` has the runner's sha256.
  - R-20261228-082729-0eb3dd: 9 arms, 17 episodes, 0 differences.
  - R-20261228-083015-1f2e16: 10 of 10 the same, `check_cpu_s` 0.10825969999999999.
- **Order.** test-engineer's tests (dc896b5, cddae0c) were committed before the code of the additions (782181e). The page's last commit is 08:04:23 UTC, the merge 08:06:13, the first run from main 08:07:41.
- **Rerun.** `test_train_seed.py`, `test_compiled.py` and `test_bytecode.py` on the unchanged runner: 55 passed. The same 55 on the runner of 82775f8: 51 failed, 4 passed. The page says that four of them do not need the change.
- **Four breaks that the author does not have,** each against `test_train_seed.py`:
  - every world gets the first world's checkpoint: caught;
  - the record's `train_seed` is lost: caught;
  - a missing freeze counts as one that holds `checkpoints`: caught, three cases;
  - `ppo` too looks in the folder of the world's shift level: **survived**, 29 passed.
- **A probe with compiled files outside `__pycache__`:** seven cases, each with an empty `PYTHONPYCACHEPREFIX` and with `/var/empty`, kind official in the tests' throwaway tree. See the major finding.
- **What `==` compares between two code objects** in 3.12.13: constants (0.0 and -0.0, 1 and True are kept apart), flags, line table and exception table, but not file name, qualified name or stack size.
- **Harness.** `./h check` and `./h check --deep` show no FAIL. In `./h scan --all` the one HIGH hit is waived already. The MED hits that I read in this task's files (`test_train_seed.py` lines 76 and 77) are a test's own ledger entry, so benign.

**Can a reader prove which training run's checkpoint an official `ppo` episode played?** Up to the arm's folder, yes. The ledger's command has `--train-seed`; `episodes.jsonl` has `train_seed`; `arm_process.jsonl` has the sha256 of the `checkpoint.pt` that was laid out for that world and evaluation seed; the runner refuses unless the intact freeze covers the file; and the harness hashes every file of the training run, `.pt` files included. The bytes that are checked are the bytes that are handed over. The last step, that the arm's code uses the file, no record shows (weakness 1).

**Can a reader prove that Python ran the code whose hash is on record?** Against accidents, yes. Against a planted file, no, and by a route that the page and D-0382 take to be closed.

## Findings
- [major] **A compiled file outside `__pycache__` plays in place of our code, nothing shows it, and D-0382's variable does not help.** Python also loads `NAME.pyc` lying where a source would lie, and prefers a folder `NAME/` with only `__init__.pyc` in it to `NAME.py`. `PYTHONPYCACHEPREFIX` does not govern these files. `.gitignore` has `*.pyc`, so git shows nothing and the ledger calls the run clean. I tried these, and each run ended with exit 0 and one episode, with `/var/empty` as without it:
  - `experiments/evaluate/__init__.pyc` and `__main__.pyc`: a whole other runner without the check, in all three processes;
  - `experiments/__init__.pyc`: extra code in all three processes, before the check;
  - `access/__init__.pyc` in `src/storegym`: in the arm's process; in the installed `storegym`: in the runner's and the episode's;
  - `sitecustomize.pyc` at the root of the repository: in the arm's process and the episode's.
  An arm's second file replaced in this way was refused, though its code had run by then.
  Three texts do not hold because of this. Page, section 5: "Under `experiments/` and `src/` git shows them as new files, and the ledger then calls the run dirty" (not for a folder that holds only `.pyc`). D-0382's title: such runs "read no compiled Python file of ours". And D-0371's own condition for being wrong is met: "a planted file still plays through a route that the check does not look at".
  Weight: Python does not write such files by itself, so this is no accident waiting to happen. I found none today in the main checkout (outside `.venv`, `.claude`, `results` and `.git`) or in the installed `storegym` of the four runs. No result is touched, and the check does what it was built for. It is major because D-0382 is the lab's stated answer to weakness 4 and is not enough, and because the audit that is left has not been told what to look for.
- [minor] `ppo` on a shifted world has no test. My break survived. The code is right: it plays `checkpoints/ppo/<seed>.pt` whatever the shift. With the break a filed run would be refused for a missing file, so it would be loud. But `ppo` on `P_shift` is what the transfer gap rests on. For T3.5b or T6.1.
- [minor] A freeze keeps one hash for all its paths and none for each file, and `checkpoints/` lies outside every run folder. So the run that copies the ten files has to write each file's sha256 and its training run's ID into its `result.json`. D-0342 and the page say only "byte for byte". For T3.6 and T6.2.
- [minor] For `ppo` the runner asks only that the freeze holds the checkpoint. For a model arm it also asks for the code files. A freeze `arm:ppo` naming `checkpoints/ppo` alone would pass. The commit and `arm_process.jsonl` still have the code's hashes. For the freeze audit in T3.6 and T6.2.
- [minor] Protocol 10.8 compares records, lines by SKU and trajectories, but not `arm_process.jsonl`. In T3.10 I shall compare its `files` too, for each sampled run.
- [minor] "The runner's existing tests pass unchanged" is not met to the letter: two places in `tests/runner/test_arm_process.py` changed. I read both. They add the new variable and loosen nothing, and the additions were ordered in event 3648. Accepted.
- [minor] D-0377's condition on the cost is met, and event 3751 says so plainly. I checked its arithmetic. Leaving the check as it is, is sound. T3.5 plans with the range in that event and not with the 0.46 CPU hours of D-0345.
- [minor] The four commands also name `UV_PROJECT_ENVIRONMENT`, which the page's do not, and it points to a scratch folder. The run of the whole suite has no ID, so I give it no weight; the acceptance does not need it.

**The package's twelve weaknesses:**

| No. | Acceptable? | On whose list |
|---|---|---|
| 1. nothing forces the arm to load the file | for this task, yes; not for an official run | T3.5: the review reads `ppo.py`, and a test shows that another checkpoint gives other actions. T3.10: I recompute the actions of a sample from the frozen file, with D-0345's recount. T6.2: the same for `ppo-ref` |
| 2. `ppo-ref`'s folders | yes; they fit 8.1 and 8.8 | T6.2 confirms the names against the sealed worlds' levels |
| 3. a run without a record plays without a checkpoint | yes; nothing can cite it | none |
| 4. a compiled `evaluate.py` without the check | only together with an answer to the major finding | T3.6, T4.4, T3.10, T6.2: the command and the look for such files |
| 5. runs of every kind | yes, and better than D-0371's words | none |
| 6. two settings changed for a moment; code objects compared | yes; they are put back in `finally`, and what `==` leaves out holds no instruction | none |
| 7. what is not looked at | extension modules, `sitecustomize` and foreign code: yes, if the audit looks; package folders: see the major finding | T3.6, T4.4, T6.2; an arm that writes files: the reading at each freeze |
| 8. one thread not held by a test | yes, for now | T3.6: event 3570's test on the ten checkpoints, before the freeze |
| 9. a checkpoint does not say its worlds | yes, for `ppo` | T3.6; above all T6.2, where one seed names nine files: hash against training run and shift level |
| 10. a hand in `checkpoints/` before the freeze | yes, if the hashes are compared at the freeze | T3.6, T6.2 |
| 11. two tests need the variable | yes | T3.5b |
| 12. a test fails once `ppo.py` exists | yes | T3.5 |

## Questions
1. (To be answered before I pass.) How is a `.pyc` outside `__pycache__` found, by whom and when? I need it in writing: a decision or a note that names the route, corrects the page's sentence and what D-0382 is said to give, and names the place of the look. The look has to be outside the runner, since a replaced runner leaves out its own check. My duty at each freeze and each closing would do, with the exact command, covering the root of the repository, `experiments/`, `src/` and the environment that plays. So would the harness's test of a clean tree, which is Hari's to change. A refusal in the runner may come on top, in T3.5b. For the pilot T3.3a the look is due before its first run and after its last.
2. (Not a condition.) Who writes the test of `ppo` on a shifted world, T3.5b or T6.1?

## Verdict
revise. The acceptance itself is met: the argument is required and refused as asked, the checkpoint of the named seed is laid out and hashed, a wrong stored seed stops the run before its first episode, and the tests fail without the change. I found no error in the code and nothing wrong in the four runs, and I ask for neither to be changed or made again. What is missing is a written answer to question 1, because the lab now relies on a sentence, that such runs read no compiled file of ours, which I could make false without a trace in any record. With that answer on file I expect to pass without another run.
