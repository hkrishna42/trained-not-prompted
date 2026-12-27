<!-- task:T4.2b | reviewer: integrity-auditor | verdict: revise | 2026-12-25T05:49:19Z | S-0445 -->
## Evidence checked

Round 1. Code on main at 735eb50. No model was called, nothing was edited, and I had not opened any other T4.2b report. My finding 1 was established by reading the code and the ledger. I did not run it, because the guard refuses board members' Python (Q-030).

**Scope of the change.** `git diff --stat 81b2bfe HEAD` over experiments, src, tests, prompts, configs, analysis, scripts, tools, pyproject.toml, uv.lock and harness/policy.json lists `experiments/evaluate.py` and `experiments/tests/test_llm_arm.py` only. From 735eb50 to HEAD the same paths are unchanged, and the worktree is clean on them. I read both diffs in full and found no assertion loosened. Tests were committed first (0bf8249), then the change (20cbf94).

**The lab's state.**
- `./h check --deep`: 16 lines, all PASS (2338 events, 244 runs, 143 reviews).
- `./h scan --all`: 84 MED, nothing higher; C13 passes.
- API and GPU spend are 0. All 1944 logged calls under `results/*/llm_calls.jsonl` have `mock` true.
- `static_profit` is null in every record of all 26 `results/*/episodes.jsonl` (D-0103).
- The ledger holds no official run, no run that declares test or shift worlds, and no `--remote` run. No freeze is in force.

**The four cited runs.** All by run-operator at 320a248, `dirty` false, code equal to 735eb50. The predictions were committed at 05:23:51Z (e42305d). The later commit c82c27f (05:30:43Z) changed only the scratch section. The first cited run began at 05:38:38Z.

| Run | What I found |
|---|---|
| R-20261225-053920-15c9b3 | stdout.log: 320 passed, exit 0 |
| R-20261225-053838-5ce8ac | equal to R-20261225-015449-d1e6f8 by my own digests: call log without ts, latency_s, run_id f5c1c3d762b3516d...; episode record without run_id 5cbf32787c9b98bf...; result.json without the wall time 1e359f03d45316e0...; 182 calls in each |
| R-20261225-053855-37b81e | one record: naive, campaign t42b-check, declared_worlds dev, family small, 180 days, static_profit null |
| R-20261225-053909-eecb3d | exit 2, folder holds stdout.log only; the message names kind dev, not official, and worlds dev, not test |

The `storegym` installed in the run environment equals `src/storegym` (`diff -rq`, bytecode excluded).

**Read as well.** D-0277, D-0272, the expected-outcome file, test-engineer's T4.2a r2 (probe R), the seal in `src/storegym/world.py`, and `c_run`, `hash_run_dir` and `run_is_citable` in `tools/harness.py`.

**The acceptance, point by point**
1. Met when `HARNESS_RUN_DIR` is the run's own folder. Each value has a refusal and a test, for `llm-A` and `naive`. My T4.2a r3 case is a test through the real `./h`, and the refusal comes before the client is made. Not met for a folder inside the run's folder (finding 1).
2. Decided and recorded in D-0277. The seal half holds: without a record, test and shift worlds are refused. The citable half does not hold (finding 1).
3. Met. The check now runs before the `--episode` branch, so the episode's process makes it too. Probe R and the left-over file are tests.
4. Met today: no test world and no freeze exists.

## Findings

- [blocking] **A folder inside a run's own folder counts as a test without a record, and what lands there is part of a citable run.** This leaves acceptance (1) and (2) unmet on that path.
  - `evaluate.py` looks the run up by the last part of the folder's path (`ledger_record`). It treats a missing record as a test unless the direct parent is named `results` (`run_dir.resolve().parent.name != "results"`). For `results/<run>/x`, the look-up asks for a run called `x` and finds none, and the parent is `<run>`. So `test` is true and nothing is compared.
  - The harness records subfolders. `hash_run_dir` walks with `rglob`, and R-20261224-225749-a261a8 already has files such as `A/adapter/README.md` in its ledger record. `run_is_citable` asks only for the run's kind, status and mock flag.
  - So an official run filed as one arm, on dev or train worlds, whose command sets `HARNESS_RUN_DIR` to a subfolder, can play another arm, campaign, kind or run ID there. The run ends ok and is citable. A tune run could obtain `static_profit` the same way by also setting the kind (D-0103).
  - D-0277 says of such a folder that "nothing in it can be cited, since no ledger run has that folder", and the package's weakness 5 says it "leaves nothing to cite". For a subfolder of a run, both are wrong. The docstring says "in a folder that is not in results/", which is the right rule but not what the code does.
  - An honest command can get here. `episodes.jsonl` is opened with "x", so a program that calls the runner twice in one run needs subfolders.
  - What limits it: test and shift worlds stay sealed, a live model is refused, the episode record names the arm that played, and the ledger's `cmd` shows a command that does this openly. No ledger run has an `episodes.jsonl` in a subfolder, so no result is affected.
  - To close it: a run whose folder lies anywhere below a `results/` folder is either compared with the record of the run that holds it or refused. It needs a test for a subfolder of a filed run, for `naive` at least, and a registered run that shows it passing. D-0277's sentence needs a correcting record.
- [minor] **Output copied into the run's folder afterwards is beyond the runner.** A command can play in a folder outside `results/` and then copy the files in. `evaluate.py` cannot see that, so I do not ask it to. Ledger note 2263 has me read the `cmd` of official runs of model arms only. The same reading should be assigned for official runs of every arm, whatever Hari answers to Q-035.
- [minor] **The seal still opens to any other program that sets both variables,** `evaluate.py --episode` included. This is disclosed and is with Hari as Q-035, which blocks T2.6. I agree with the lead's recommendation there. It is outside this task's acceptance.

## Questions

1. Which rule will hold for a folder below `results/<run>/`: refused, or compared with the enclosing run's record? Please show it with a test that fails on 735eb50.
2. Please have this made in a throwaway lab on 735eb50 and again on the fix, since I could not run it: a run filed `--kind official --worlds dev --arm basestock` whose command makes a subfolder of `$HARNESS_RUN_DIR`, points `HARNESS_RUN_DIR` at it and plays `--arm naive`. I expect it to play on 735eb50, with `x/episodes.jsonl` in the run's recorded files. If it is refused there, my blocking finding is wrong and I will withdraw it.
3. Does any planned program (T3.6, T3.7, T5) call the runner more than once in one run? If so, which folder will each call write to?

## Verdict

revise. The main path does what the task asks: every value is compared for every arm, the case I raised in T4.2a r3 is refused through the real harness, the episode's process checks `storegym`, and the four runs match their sources and their predictions. I found no fabrication and no number that disagrees with its source. But acceptance (2) asks that a run without a record cannot give a citable result. A subfolder of a filed run gets past that rule, and D-0277's reason for allowing it is wrong there. The gap is narrow and no result is affected. It should be closed now, because `evaluate.py` freezes at T4.4 and this task exists to settle exactly this.
