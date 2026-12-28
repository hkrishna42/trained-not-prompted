<!-- task:T3.5a | reviewer: test-engineer | verdict: pass | 2026-12-28T10:08:59Z | S-0445 -->
Round 2. The code is the file that I judged in round 1 (`experiments/evaluate.py`, sha256 4e5be568a8f5050698cea93118659ad52d0959ae776e2ac02ca268d82c29d6f8), so round 1's evidence on the acceptance and on the four runs stands. This round is about the answers, the corrected sentences, D-0400 and event 3831.

My own runs are scratch: one process at a time, in a clone of mine at d9b17e7 and in an environment of mine, on the test kit's made-up stores, with no run ID and not to be cited. I planted nothing in the main checkout, in an environment of the lab or in Python's own folder.

I have not opened the other reviewer's second report. But the session brief and a commit's subject showed me that its verdict is pass, and event 3853, which I read to see what T3.3a waits for, passes on three of its points: the stack size, T3.3a's waiting and `tools/`. I had tried the stack size and `tools/` before I read that note.

## Evidence checked

**My nine findings and what became of them**

| Finding of round 1 | Answer | What I checked |
|---|---|---|
| 1, major: a forged instruction passes the check | The page says so. T3.5b compares the stored instructions (D-0400, point 1) | I put that repair into a copy of the runner. The forged file is refused before the first episode; today's runner still plays it (172 units for 116). With a file that Python compiled beside every source of the kit's `experiments/` and `src/`, the run stands and its units are the same. |
| 2, major: compiled files without a source | Sentences corrected; D-0395 with event 3831 says who looks, when and with what | The first command lists all seven files that I planted in my clone, the third both links, the second a file behind a link in an installed `storegym`. On the main checkout (09:54 UTC) the first and the third print nothing, and for the environment of the four runs the second prints its two `.pth` files. One way past the look is left: finding 1 below. |
| 3, major: eight conditions without a test | Tests in T3.5b, read by its author, judged by its reviewers (D-0400, point 2) | The page's table names the eight rightly. For where the tests lie, see finding 3 below. |
| 4, minor: one thread | Corrected on the page | With both variables at 1 and `MKL_NUM_THREADS=8` torch has 8 threads, as the answer says. In the lab's code only `analysis/calibration/model.py` uses `cho_factor`. No file in `experiments/arms` imports torch. |
| 5 and 6, minor: short names; the cost bound | D-0400, points 3 and 5 | Read. Both do what I asked for. |
| 7, minor: `UV_PROJECT_ENVIRONMENT` | Section 3 of the page | The commands of all four runs begin with it. Their commits are 3b5add40 and 31d1031f, `dirty` is false, and that folder's `storegym` equals `src/storegym` at both. |
| 8, minor: `-X no_debug_ranges` | Rightly refused, and the condition has new words (event 3831) | Neither the lab's code nor a command in the ledger uses the option. |
| 9, minor: a source at the top of the checkout | D-0395 and the look | The first command lists a planted `base64.py`. |

**The corrected sentences.** I read the whole difference of the page from 2ca03a0 to d9b17e7. Every change is marked, and section 4 with its expected values is untouched. Two rows of section 5's table I had not planted myself in round 1; I did now, and both play in the processes that the table names, with `/var/empty` and without. So I have seen all six rows. The sentences are true, but for one that is too narrow (finding 2 below).

**The simulator under the runner has changed since the merge** (T2.3e: `env.py` and `text.py`). The task's three test files still pass at d9b17e7. With an environment that holds the older `storegym` one test fails, and rightly: the runner refuses the official run and names the two files.

**Nothing went around D-0400 so far.** Of the 15 runs that the ledger started since then, none goes through the runner or its tests.

**`tools/`.** In my clone a planted `tools/secrets.pyc` played in `./h` itself; `git status` and C0 showed nothing. The look's first command lists it once `tools` is added, as event 3853 has it, and with `python3 -I`, as the waiting harness patch starts `./h`, it does not play.

**Commands and what they printed** (`PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 nice -n 19 python -m pytest -q -p no:cacheprovider`, Python 3.12.13; the probes print, so "passed" means only that they ran to the end):

```
experiments/tests/test_train_seed.py experiments/tests/test_compiled.py tests/runner/test_bytecode.py
  today's storegym installed    55 passed in 80.81s
  the older one installed       1 failed, 54 passed in 83.06s
                                "an official run is refused: the installed storegym differs from src/storegym in env.py, text.py"
probe_repair.py                 9 passed
  forged instruction, runner as it is     exit 0, 1 record, received units 116 -> 172, the source's sha256 recorded: True
  forged instruction, D-0400 point 1      exit 1, 0 records, refused by the check
  what Python compiles, D-0400 point 1    exit 0, 1 record, received units 116 -> 116
probe_env_package.py, probe_env_shown.py  2 passed, 2 passed
  kind dev and kind official              exit 0, 1 record, played in: runner episode arm
                                          fields that differ from the honest run's: profit, 36.23 -> 1036.23
                                          files of the run's folder that name the planted one: none
probe_env_closed.py, probe_init_py.py     4 passed, 1 passed
  an empty experiments/__init__.py in the checkout: the planted package plays in no process, nor does experiments/__init__.pyc
  a run's record with and without that empty file: only run_id differs
probe_rows.py                   4 passed
  experiments/evaluate/ with two .pyc     exit 0, 1 record, played in: arm episode runner
  sitecustomize.pyc                       exit 0, 1 record, played in: arm episode
./h check                       every line PASS
```

## Findings

- [major] **1. For the lead, on the look of event 3831, not on this task's code: a package of our own name in the environment plays in place of ours, and nothing shows it.**
  - `experiments`, `analysis` and `scripts` have no `__init__.py`. Python then prefers a regular package of the same name from any later place on its path, and the environment's packages are such a place.
  - I put one file into an environment of mine, `site-packages/experiments/__init__.py`. It hands every module over to the checkout and adds 1000 to the profit that the runner writes. All three processes played it, for kind dev and for kind official, with `/var/empty`. All of the runner's own checks passed, and the profit is the only field that differs.
  - `git status` has nothing to show, since the checkout is untouched. The look's three commands print nothing of it: outside `storegym` the second one lists a `.py` file only if its name has `customize` in it. The waiting harness patch does not see it either: its `code_dirty()` says that what lies in the environment "is not seen here".
  - So the look misses what event 3831 says it is for, a file that plays in place of our code. D-0395 names this as its sign of being wrong: "Python loads our code from a kind of file that neither command names." The page does not have it among what stays open.
  - For `analysis` I tried the import only, and there too Python takes the environment's package. The fit of the demand model starts with `python -m analysis.calibration.fit`, and the look is meant to stand before each of its runs on the M5 sales as well (D-0395, point 3).
  - It takes intent. By reasoning, a foreign package that brings such a folder by accident has no `evaluate` in it and stops the run. In an official set the rerun of a tenth in another environment (protocol 10.8) would show a changed profit; the pilot has no such rerun. No such package lies today in the lab's eight run environments, in the checkout's `.venv` or in Python's own folder.
  - What would resolve it, in writing and before the first run that rests on the look (T3.3a's, or T2.4's first on M5 sales): it is closed, or the page names it as open like the others. The smallest repair that I tried is an empty `experiments/__init__.py` in git. Python then stays with the checkout's package, which also shuts out `experiments/__init__.pyc`; the 26 tests of the check pass with it. The look would not have to grow. I did not try the same for `analysis` and `scripts`, nor the whole suite with it.

- [minor] **2. For T3.5b: `==` leaves out more than the stored form of an instruction.** Sections 1 and 5 of the page name only that. The stack size is left out too, and so is whether a local name is a cell.
  - In a toy, a stack size of 0 makes `5 == 5` give False, while `==` and the stored instructions both say that nothing differs. In a whole run it crashed the arm's process each time (signal 11, no record). Event 3853 has the stack size for T3.5b.
  - The kind of a name shows only in code that calls `locals()`, and nothing that a run plays does. But `co_varnames`, `co_cellvars` and `co_freevars` can stand in the same comparison at no cost: in all of these fields, 121 of 121 compiled files of our sources equal a fresh compile.

- [minor] **3. The tests that D-0400 builds on lie only in a session's scratch folder,** `/private/tmp/claude-501/s/266707906230/scratchpad/te-t35a-probe/` (368 KB), and in no branch. A restart of the computer may clear it, so please have it copied now. Y1 and Y2 are in `probe_seed.py` (`two_levels`), Y3, Y5 and Y6 in `probe_sweep.py`, Y4 in `probe_direct.py`, Y7 and Y8 in `probe_more.py`, the forged instruction in `probe_te.py`, and finding 1 above in `probe_env_package.py`.

- [minor] **4. D-0400's waiting does not show under T4.3 and T3.5.** `./h task ready` lists T4.3, whose only dependency is T4.2. A choice rests on its runs (event 2965: "T4.3's decision on the models and comparisons"), so by D-0400's words it waits; but the older event 3638 still allows for it to run "before T3.5b is merged". T3.5's dependencies do not name T3.5b either, only D-0400 does. Event 3853 settled the same for T3.3a, and one more note would do for these two.

## Questions

To the package's question 1: yes, T3.5a can close with the repairs in T3.5b, and none of them has to come now. No run that counts goes through the runner before (D-0400), and the repair of the check does in my trial what it is for.

To question 3: yes for findings 1 and 3. For finding 2 I asked for corrected sentences, the kind of file named, and one stated place where it shows before a run that counts. All three are there, and the third has the gap of finding 1 above.

For the lead: will finding 1 be closed by the empty file, in T3.5b or before, or named on the page as open?

## Verdict

pass. The acceptance text is met in every clause, as in round 1, by the same file. I had said what would turn my verdict: findings 1 to 3 answered in writing with evidence, the code for them in T3.5b under a decision, the sentences corrected now, and the search set before T3.3a. All of it is there, and I checked the parts that can be tried.

Finding 1 is new. It does not hold up this task, because neither the acceptance nor this task's file is where it gets settled, and no run that counts may go through the runner yet. It does have to be answered before the first run that rests on the look.

Not checked: the whole suite; Linux; a real `ppo` arm file or real checkpoints, which do not exist yet; whether `ppo` repeats its actions under load (T3.6); the harness patch, beyond reading its `code_dirty()` and how it starts Python; finding 1 from Python's own folder, where by the same rule it should work too; T2.3e's change of the simulator, which has its own review.
