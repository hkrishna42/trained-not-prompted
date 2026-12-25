<!-- task:T4.2b | reviewer: integrity-auditor | verdict: pass | 2026-12-25T07:02:19Z | S-0445 -->
## Evidence checked

Round 2. The question was whether my round 1 findings are closed. No model was called and nothing was edited. test-engineer's r1 is package evidence through the author's answer, which I read; I did not open the r1 report itself, and no r2 report of theirs was on file when I wrote this. The guard refuses board members' Python (Q-030), so I ran no test or probe myself.

**The change.** From 735eb50 to HEAD, over experiments, src, tests, prompts, configs, analysis, scripts, tools, pyproject.toml, uv.lock and harness/policy.json, only `experiments/evaluate.py` and `experiments/tests/test_llm_arm.py` changed. From 8d4a513 to HEAD nothing changed there, and the worktree is clean on those paths. I read both diffs in full. No test was removed and no assertion loosened. Each fix was committed after its tests (ad4344c then ce67452; aadbbce then 3c21150).

**The lab's state.**
- `./h check --deep`: 16 lines, all PASS (2363 events, 249 runs, 145 reviews). `./h scan --all`: 84 MED, nothing higher.
- API and GPU spend are 0. All 2126 logged calls have `mock` true.
- `static_profit` is null in all 29 `results/*/episodes.jsonl`.
- The ledger holds no official run, no run that declares test or shift worlds, no `--remote` run, and no run with an `episodes.jsonl` in a subfolder. No freeze is in force.

**The two new cited runs.** Both by run-operator at 7a40498, `dirty` false. The predictions were committed at 06:45:44Z (c751b35); the first run began at 06:53:35Z.
- R-20261225-065354-d4c7ac: stdout.log says 337 passed, exit 0, as predicted.
- R-20261225-065335-f2d560: one record. Without `run_id` its digest is cd864695fe44b267..., the same as R-20261225-053855-37b81e's, and `result.json` is equal too. `static_profit` is null.
- The `storegym` in the run environment equals `src/storegym`.

**The two runs that were not made again.** I agree that they stand. I traced both in round 1. For a run in its own folder on dev worlds, the new code adds only the value `ended`, which is empty while a run is live, and the episode's own look-up acts only when sealed worlds are declared.

**My round 1 points**

| Round 1 | Now |
|---|---|
| [blocking] a folder inside a run's own | Closed. The record is looked up only for a folder directly in a `results` folder with no other above it, and a test plays only with no `results` anywhere in the resolved path. I traced every other case in the code: at least the arm or the mock flag then differs from the empty record, so it is refused before the client is made or a file is written |
| Its test | Closed. Six folder cases for `llm-A` and `naive`, and one through the real `./h`: an official run filed as `heuristic` that plays `naive` in `x`. The predicted and actual total includes them |
| The correcting record | Closed. D-0281 says D-0277 was wrong on this and gives the whole rule |
| Question 2, the check in a throwaway lab | Answered. On 735eb50 the case played, the run ended ok, the files were in the ledger's record and a claim was accepted. On the fix it is refused. This is the author's scratch result; the registered tests show the refusal |
| Question 3 | Answered. One run calls the runner once (ledger note 2341) |
| [minor] output copied in afterwards | Assigned to me for every official run of every arm (ledger note 2340) |
| [minor] other programs and the seal | With Hari as Q-035, now with the plain-shell case (ledger note 2354) |

**What I missed in round 1.** I accepted the package's statement that the ledger's `cmd` shows a direct start of `evaluate.py --episode`. From a plain shell there is no `cmd`. The author's answer credits test-engineer with finding this. The code now refuses it: when sealed worlds are declared, the episode's process compares the ledger's record before it reads the world. With no run ID, `./h run show ""` exits 1, so the record is empty and the episode is refused.

**Acceptance.** (1), (2) and (3) are met. (4) holds today: no test world and no freeze exists.

## Findings

- [minor] **"Directly in a results folder" means any folder of that name, not the lab's own.** While an official run is live, its command could call the runner a second time with `HARNESS_RUN_DIR` set to `<elsewhere>/results/<its run ID>`. Every value would match, so an extra episode would play, sealed worlds included, and its output would not be in the ledger. Nothing there can be cited, the arm and campaign are the ones filed, and `cmd` shows it. Model arms are refused, because their official runs must start from the main checkout's folder. The docstring says neither process sees a folder outside `results/`, but D-0281's list of what is still possible names the extra episode only for a shell. I will look for it when I read `cmd` under note 2340. A comparison with the ledger's own `results/` would close it, if the author wants that before T4.4. I found this by reading and did not run it.
- [minor] **Q-035 matters more than its first wording says.** A program that is not `evaluate.py`, started from a plain shell, can open a test world and leave no trace in the lab's record. This is disclosed, outside this task, and blocks T2.6. No reading of `cmd` by me can catch it, so I ask that it is settled before the first test world is written.

## Questions

None that holds up the pass.

## Verdict

pass. My blocking finding is closed by a refusal, with tests that the author reports failing on 735eb50 and that a registered run shows passing now. The reason that was wrong in D-0277 is corrected on the record. A correct run still plays in the lab's own `results/`, with the same record as before. The two minors do not stop the task. This pass covers `evaluate.py` only. It does not say that the test-world seal is safe against other programs.
