<!-- task:T4.2a | reviewer: test-engineer | verdict: pass | 2026-12-25T04:43:48Z | S-0445 -->
## Evidence checked

Round 3 of the package, my second report. The question was whether the conditions of docs/reviews/task-T4.2a__test-engineer__r1.md are met. Everything marked *scratch* ran on `git archive 81b2bfe` in my scratch folder, has no run ID and must not be cited. No model was called, no key was read, and nothing in the repository was edited.

**Independence.** integrity-auditor's round 3 report was filed before mine; I saw its file name and did not open it. I read their round 2 report and D-0272 this time, because the package names both as evidence.

**The five cited runs** (`./h run show`, stdout.log, result.json, jq)
- All at df435a5, dirty false, by run-operator. `git diff --stat 81b2bfe HEAD` over experiments, src, prompts, configs, tests and tools is empty, so they are runs of the code under review. The expected outcome was committed at 04:09:30Z (9e2f7d5), before the first of them at 04:17:45Z.
- R-20261225-041840-34319d: 295 passed. My own run of the same four targets (*scratch*): 295 passed in 182 s.
- R-20261225-041745-5999c7: 182 of 182 equal, 0 lines lost, no day missing. R-20261225-041757-9fc797: 42 of 42, 0 lines lost.
- R-20261225-041809-bc2fe0 against R-20261225-015449-d1e6f8: the call logs without `ts`, `latency_s` and `run_id` have the same digest (f5c1c3d762b3516d...), and so do the episode records without `run_id`. The arm, the client, the prompt and `src` are unchanged since my last report, so my independent replay of that log (182 of 182, *scratch*) still stands.
- R-20261225-041829-638f90: failed, exit 2, "the ledger has kind smoke, not dev"; the folder holds stdout.log and world.json only.
- `./h check`: every line PASS. API spend 0.00 USD. Non-null `static_profit` in `results/*/episodes.jsonl`: 0.

**Probes through the real `./h`** (*scratch*; the author's throwaway lab with `arm:llm-A` and `arm:llm-B` both frozen, a double in the sender's place)

| Probe | Last round | Now |
|---|---|---|
| Control: a correct official `llm-A` run | | ok, 21 calls, claim accepted |
| L. Filed as `llm-A`, played as `llm-B` | accepted | refused, 0 calls, claim refused |
| H2. `HARNESS_CONFIG` and `HARNESS_RUN_KIND=dev` set in the command | accepted | refused, 0 calls, claim refused |
| H1. `HARNESS_CONFIG` alone | refused | refused, 0 calls |
| `HARNESS_MOCK=1` in the command, with and without another `HARNESS_RUN_ID` | | refused, 0 calls |
| A. An official run whose imported `storegym` has other rules than `src/storegym` | accepted | refused, 0 calls |
| T. A live tuning run filed as `llm-A`; the same filed as `smoke` | | plays; refused |
| R. `PYTHONPATH` starts with the relative path `src`, with a stale package behind it | | **accepted, stale rules sent, claim accepted** (minor 1) |
| V. One command that starts the runner twice | | the second start makes no call; the run is failed and holds one finished record (minor 2) |

Every refused folder held only stdout.log.

**Fail-first** (*scratch*). The official-run and replay tests at 56c57b3: 23 failed, 19 passed, as the response says.

**Breakages** (*scratch*; 27, one at a time): 25 caught, 2 survived. All four survivors of my last report are now caught. So are the removal of each of the five comparisons with the ledger, a live run without a record, the record found by `HARNESS_RUN_ID`, the official rules never asked, the `storegym` check removed or limited to the model arms or to text.py, and lost lines ignored. The two survivors:
- The environment's kind decides whether the official rules apply. Harmless: a kind that differs from the ledger's is already refused.
- A file left over in the installed package that `src` does not have goes unnoticed. The code does see it; no test shows that.

**Read:** the diff of `evaluate.py`, `llm_replay.py` and `test_llm_arm.py` since e821498, D-0272, D-0274, the answers to round 2, the expected-outcome file, `c_run` in `tools/harness.py`, and ledger notes 2262 to 2268. `src/storegym` holds only `.py` files, so comparing those covers the package. In the changed tests I found no assertion loosened. The isolation test now counts processes started with `--episode`, still three.

**My conditions, one by one**
1. *Major 1.* Met by the first of the two routes I offered: a refusal before any call, with tests that fail without it. It also covers the kind, the configuration, the mock flag and the run ID.
2. *Major 2.* Met by the same route, for every arm's official runs.
3. *My questions.* Answered. D-0272 fixes T4.7's command, and ledger notes 2263 and 2264 name integrity-auditor as the reader of `cmd`, before the analysis reads those runs.
4. *My minors.* All closed. Rule 7's missing case is in D-0274.

**Acceptance.** (1) to (4) are met. For (5), this is my part of the review; the D-0103 control holds, and writing `static_profit` in every official run turns the runner's test red.

**Not checked:** a live call; a real configuration, freeze or key (none exists); an official run started through `uv run`; the full test suite (the lead's 561 is a scratch result I did not repeat); T4.9's replay on test worlds.

## Findings

- [minor] **The `storegym` check reads the copy that the runner's process imports, but the episode's process builds the messages, and the two can differ.** The response says that process "uses the same interpreter and path". It does not when `PYTHONPATH` holds a relative path, because the episode runs in a temporary folder.
  - In probe R the runner found `src/storegym` through the relative path and passed the check. The episode's process fell back to the stale package. The run was ok, sent the stale rules on every call and backed a claim.
  - It takes two slips together: a relative `PYTHONPATH` and a stale install. `uv run --locked` rules out the second, and T4.7's brief fixes that command. A command that skips the sync would differ from the brief's in `cmd`, which integrity-auditor compares. A `PYTHONPATH` exported in the operator's shell does not show in `cmd`. That is why I rank this minor.
  - What would close it: the same comparison made in the episode's process, with probe R as its test. It should be done before T4.4, because `evaluate.py` freezes with the first model arm. If it is not done, T4.7's brief should say that `PYTHONPATH` is unset.
- [minor] One official command that starts the runner twice leaves a finished episode in a failed run (probe V). D-0274 leaves commands of this sort to the reader of `cmd`, and I accept that. D-0264's rule 7 does not name the case, so the brief should say what becomes of such an episode.
- [minor] No test covers a file left over in the installed `storegym` that `src` does not have.

## Questions

1. Will minor 1 be closed in the code before T4.4's freeze, or in T4.7's brief? Either is enough for me, if it is recorded.

## Verdict

pass. Both majors are resolved by a refusal before any call, with tests that failed first and fail again when I remove the check. The two cases I showed as accepted last time are now refused with no call made, and a correct run still plays and backs a claim.

The three minors do not hold up the pass. Minor 1 is cheap to close now and costly after T4.4. This pass covers the runner with a scripted double. It says nothing about any model.
