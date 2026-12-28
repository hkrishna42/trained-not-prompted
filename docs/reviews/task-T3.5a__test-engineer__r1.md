<!-- task:T3.5a | reviewer: test-engineer | verdict: revise | 2026-12-28T09:22:18Z | S-0445 -->
Round 1. Code: `experiments/evaluate.py` as merged in 5b248b7 (sha256 4e5be568a8f5050698cea93118659ad52d0959ae776e2ac02ca268d82c29d6f8). No code file has changed since: `git diff --stat 5b248b7 HEAD -- experiments src tests/runner tests/sim configs` prints nothing at b22890a. I wrote none of this task's code or tests. Another instance of my role found the problem behind D-0371 and wrote `tests/runner/test_bytecode.py` (event 3658); I judged that file like the rest. Before I filed, the session brief showed me that the other reviewer's verdict is revise, and a commit's subject showed me the title of D-0395. I opened neither text.

My own runs are scratch: in a shared clone, on the test kit's made-up stores, with no run ID and not to be cited. No model was called, no official run was made and no test world was read. "Official" below means the test kit's stand-ins: a shell that says so outside `results/`, or a throwaway lab with a ledger of its own.

## Evidence checked

**The acceptance, clause by clause**

| Clause | What I found |
|---|---|
| The seed is an argument and stands in the recorded command | `--train-seed`. `analysis/records.py` reads the same seed from `--train-seed 100` and `--train-seed=100` (but see finding 5). |
| Required for `ppo` and `ppo-ref`, refused for every other arm | Tests for both arms and for the 11 others, red on the old runner. |
| The arm plays the checkpoint of that seed | The record equals the evaluator's with seed 7's weights and differs from seed 8's. For `ppo-ref` the level of the world picks the folder. I tried all 28 levels of protocol 8.1: each has a folder of its own. |
| The run stops before its first episode if the stored seed differs | Held for the first world's checkpoint and for the second's. The run's folder stays empty. |
| Each condition has a test that fails without it | The new tests with the runner of 82775f8 in place: `57 failed, 4 passed in 153.64s`. The 4 are the ones that have to pass on both. The others fail for the right reasons: no refusal, no `checkpoint.pt` in the arm's folder, no check of compiled files, one variable missing. |
| No other arm's record or command changes | R-20261228-082729-0eb3dd: 9 arms, 17 episodes, 0 differences. I checked for one arm (`random`) that this comparison can fail: its own functions report nothing for the unchanged runner and report each of four deliberate changes (another arm seed, one more variable, a record field, a trajectory field). Of the existing test files only `test_arm_process.py` changed: the two named places, a docstring and one new test. |
| Merged in time | T3.5, T3.6 and T4.4 are todo. There is no `checkpoints/` folder, and the only freeze is the protocol's. |

**The four runs.** All have exit 0 and `dirty: false`, and the files on disk hash to the ledger's values. R-20261228-080741-43df01: 666 passed. R-20261228-083150-32354b: 38 breaks, 38 caught, 29 selections pass unchanged. R-20261228-082729-0eb3dd: as above. R-20261228-083015-1f2e16: 10 of 10 the same, `check_cpu_s` 0.108. `./h check`: every line PASS.

**What I tried that no test tries**

| Probe | Result |
|---|---|
| A planted compiled file beside each source that any of the three processes loads, one at a time, for all 11 arms | 166 of 167 runs refused, each naming the file. The other is `llm_smoke.py`, which the page concedes. |
| `episode()` called directly, as T3.5 will, with a file planted beside `evaluate.py`, `src/storegym/access.py`, `ppo.py` or `train.py` | 4 of 4 refused. |
| A file added to `checkpoints/ppo` after the freeze; a checkpoint that is a link out of the lab | Both refused. |
| Runs of `ppo-ref` on two levels: one file missing (dev), one not in the freeze (official), both frozen at s_b = 1/3 and s_c = 3/7 | Refused, refused, played with the right two files. |
| An arm that loads another file than `checkpoint.pt` (weakness 1, played) | As conceded: the record has seed 7 and the sha256 of seed 7's file, and seed 8's weights played. T3.5's review has to hold this. |
| A compiled file with one forged instruction | **The run stands: finding 1.** |
| Compiled files without a source | **The run stands: finding 2.** |
| Eight breaks of my own | **The task's tests let all eight through: finding 3.** |
| CPU time on other threads, under a shell that says 8 | A stand-in arm: 0.0 % for numpy's product and solve and torch's product and net. `pto`, 50 SKUs, 60 days: 0.00 % of 25.2 CPU s. `hindsight`, 12 SKUs, 60 days: 2.19 % of 30.6 CPU s (finding 4). |
| D-0382's cost | Importing the runner takes 0.63 to 0.67 CPU s, and 1.81 to 2.01 with `/var/empty`; with torch 1.42 to 1.46, and 4.13 to 4.23. That is inside D-0382's bound. |

Commands: `python -m pytest -q -p no:cacheprovider -rfP <probe>` with `PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1`, Python 3.12.13, all packages as in `uv.lock`. The breaks go through the kit's own `breaks_t42d.judge()`. The probes and logs lie in `/private/tmp/claude-501/s/266707906230/scratchpad/te-t35a-probe/`: `probe_sweep.py`, `probe_direct.py`, `probe_seed.py`, `probe_te.py`, `probe_init.py`, `probe_folder.py`, `probe_top.py`, `probe_more.py`, `breaks_te.py` to `breaks_te4.py`, `compare_can_fail.py`.

## Findings

- [major] **1. A compiled file that plays other code than its source passes the check.** `other_code()` compares two code objects with `!=`. CPython 3.12 maps a specialised instruction back to its general form before it compares, so it does not see one that was put into the file by hand.
  - In a compiled file with its source's date and length I replaced the subtraction in `two - one` by the instruction that adds whole numbers. The code objects compare equal, and `7 - 2` gives 9.
  - In a whole run: exit 0, one record, 172 units received where the honest run has 116, and the recorded sha256 of the arm's file is the source's. With `PYTHONPYCACHEPREFIX=/var/empty` the result is the same, because the arm's process does not get that variable.
  - This happens only by intent. But D-0371 decided to refuse a compiled file that "differs from what that source compiles to", and this one does. The docstring (lines 102 to 108) promises the same with one exception, which is not this one. The author names the comparison first among the doubts (weakness 6); this settles the doubt.
  - What would resolve it, any one of: the forged file's run is refused, with a test that is red on 4e5be568; or no process of a run takes a compiled file of ours from beside its source; or the docstring and the page say that such a file is not caught. The stored instructions (`_co_code_adaptive`) do differ for the forged file, and they are the same for all 87 of our sources when Python compiles them honestly.

- [major] **2. A compiled file without a source plays, also with D-0382's variable, and git does not show it.** Python takes a `.pyc` that lies where a source could lie, and `PYTHONPYCACHEPREFIX` does not touch those. Each row was run with and without `/var/empty`, with the same result:

  | Planted | Played in | The run |
  |---|---|---|
  | `experiments/__init__.pyc` (the folder has no `__init__.py`) | all three processes, before the first line of `evaluate.py` | exit 0, one record |
  | the same, made to add 1000 to the profit; kinds dev and official | the runner's process | exit 0, and the recorded profit is 1000 above the honest run's |
  | `src/storegym/access/__init__.pyc`, alone in its folder | the arm's process | exit 0, one record |
  | the same in the installed `storegym` | the runner's and the episode's process | exit 0, one record |
  | `base64.pyc` at the top of the checkout | all three processes | exit 0, one record |
  | `experiments/arms/__init__.pyc`; `experiments/arms/later/__init__.pyc` | the arm's process | refused: exit 1, no record |

  - `.gitignore` has `*.pyc`, so `git status` shows none of them, and the harness, which asks git, would record the run as clean. Without that line git shows those under `experiments/` and `src/`, and Python's own files stay hidden by `__pycache__/`. The other two places stay unseen even then: the harness does not ask about the top of the checkout, and the installed `storegym` is not in it.
  - D-0371 names this as the sign that it was wrong: "a planted file still plays through a route that the check does not look at".
  - So three sentences do not hold: D-0382's title (such runs "read no compiled Python file of ours"), weakness 4 of the package (every such run "reads no compiled file"), and the page's section 5, by which git shows a package folder that wins over a source.
  - No such file lies in the main checkout today: `find . -path ./.git -prune -o -path ./.claude/worktrees -prune -o -name "*.pyc" -not -path "*/__pycache__/*" -print` prints nothing.
  - What would resolve it: the sentences corrected, this kind of file named under "Not caught", and one stated place where it shows before a run that counts, the installed `storegym` included. The runner cannot do it alone, since `experiments/__init__.pyc` plays before it. For `storegym` it could: the `__file__` of a module without a source ends in `.pyc`.

- [major] **3. Eight conditions that no test holds.** The code is right in all eight today. But the page's own list of what stops T3.5a has "a break that survives: a condition that no test holds", and T3.5b and T4.6 change this file again before T4.4 freezes it. With each break the task's tests on the subject stay green in full: `test_train_seed.py` for Y1 and Y2, `test_bytecode.py` and `test_compiled.py` for the others. No other test of the runner plants a checkpoint or a compiled file. For each one a test of mine is green on the unchanged runner and red on the broken one.

  | Break | Why it matters |
  |---|---|
  | Y1: only the first world's checkpoint has to be there | a run over several levels starts without all its files |
  | Y2: only the first world's checkpoint has to be in the freeze | an official run plays weights that nobody froze |
  | Y3: of several files of an arm only the first is compared | `hindsight` loads three modules besides its own file |
  | Y4: the episode's process does not compare its own files | for T3.5's direct calls of `episode()` this is the only check of the runner and of `storegym` |
  | Y5, Y6: of the installed `storegym`, or of the one in `src`, only `access.py` is compared | the tests plant beside this one file |
  | Y7: names and constants are compared, but no instruction | every planted file in the tests has one constant more |
  | Y8: a reference arm is refused for a file in `src/storegym` that none of its processes takes | D-0377 rejects, in words only, a refusal "for a file that no process plays" |

  What would resolve it: tests for these eight, or a written reason for each one left out. Mine can be used. I corrected my first version of Y7, which still compared the instructions inside functions. A ninth break behaves as the runner does for every filed run, and I do not count it.

- [minor] **4. "Each computes with one thread, whatever the shell says" (docstring, line 13) promises more than the two variables do.** They do what event 3570 wants: numpy and torch in the arm's process stay on one thread, which answers weakness 8 by measurement. They do not govern scipy's HiGHS, which `hindsight` uses (2.19 % of its CPU time on other threads), nor scipy's `cho_factor` on large matrices (24 to 36 % at n = 1200, 0.0 % up to n = 600; the results were the same bit for bit on repeats). In the episode's process torch still takes the shell's number; no reference arm uses torch.
- [minor] **5. The runner accepts shortened names of the argument.** `--train 100` plays seed 100, but the counting code looks for `--train-seed` and finds no seed in the command. By reading, the record then matches no planned episode, so it shows, but only after the run. `allow_abbrev=False` would refuse it before.
- [minor] **6. D-0377 is wrong by its own condition.** It allows a tenth of a CPU second per episode and the run from main has 0.108. The page said beforehand what follows, and event 3751 answers it. But the new bound stands in that note only, and D-0377 still has the old one. A short decision would settle it.
- [minor] **7. All four commands set `UV_PROJECT_ENVIRONMENT` to a scratch folder,** and neither the page's section 3 nor the package says so. I compared that environment: 25 packages, all as in `uv.lock`, and its `storegym` equals `src/storegym` file for file. One sentence is enough.
- [minor] **8. A file that Python itself wrote under `-X no_debug_ranges` is refused.** By its words D-0371 counts that as wrong. It errs on the safe side, and deleting the file cures it.
- [minor] **9. For the lead and Q-012, not for this task's code.** A source at the top of the checkout does the same as `base64.pyc`: `base64.py` there played in all three processes, exit 0. `git status` shows it, but the harness asks only about `code_paths`, so the run would be recorded as clean. Q-012 asks Hari to widen that list, and does not name new files at the top.

## Questions

1. For rl-engineer: which of the three ways do you take for finding 1?
2. For the lead: who looks for compiled files without a source, and before which runs? T3.3a is the first that counts.
3. For the lead: if my tests for finding 3 are used, who judges them? It should not be me alone.

## Verdict

revise. The acceptance text is met in every clause, and I would put my name to the training seed as it stands. One thread does what its decision asks for. The refusal of compiled files does not yet do what D-0371 and D-0382 say, and this task is the place where D-0371 has it reviewed. It is strong against the ordinary case (166 of 167), but two kinds of planted file still play, and the package says that the runs that count read no compiled file.

The approach is sound. My verdict becomes pass when findings 1, 2 and 3 are answered in writing with evidence, as each one says. If the code for them is to come with T3.5b, which changes this file before T4.4 freezes it, I accept that under a decision, provided that the sentences are corrected now and the search of finding 2 is made before T3.3a. The minors do not hold it up.

Not checked: the whole suite (the lead's run; I did not repeat it); Linux; a real `ppo` arm file or real checkpoints, which do not exist yet; whether `ppo` repeats its actions under load (T3.6).
