<!-- task:T3.5b | reviewer: integrity-auditor | verdict: pass | 2026-12-29T03:42:35Z | S-0445 -->
## Evidence checked
- Round 2 of the package, `T3.5b-round1.md`, section 11 of `T3.5b-expected.md`, "Round 2, after the code" and the table of gone files in `T3.5b-tests.md`, the decision and reason of D-0539, D-0542, D-0544 and D-0545, and event 5005. I did not open the task's entry in the tracker or the other reviewer's report of this round. The answers page, which I was told to read, says how prof-rl voted in round 1 and what it found.
- Code: the whole diff of `experiments/evaluate.py` from c83277a6 to ac064c34. `llm_client.py` and `ppo/run.py` are unchanged. The runner's blob is dbe167ec, as section 11.3 says, and nothing under src, experiments, configs, tests or tools differs between 4df48159, where the runs were made, and ac064c34.
- The six runs with `./h run show` and the end of their logs: all by run-operator, at 4df48159, dirty false, exit 0, started in the main checkout. R-20261229-021828-1d20b5 391 passed; R-20261229-021828-867814 396 passed; R-20261229-021828-29139c 279 passed, none skipped in the three; R-20261229-025325-303b43 157 of 157 caught, with 157 such lines in its log; R-20261229-024838-4f6511 17 runs, 33 episodes, 0 differences, and its "before" has the same runner blob as the first parent of the first merge; R-20261229-032613-0b1001 20 of 20, 0 differences, 4 of 4. The ID of the throwaway run in that log occurs 0 times in our ledger.
- `./h check` (not `--deep`): no line other than PASS.
- Own probes: 29 cases on the kit, in a scratch copy of ac064c34 with an environment built there from its `uv.lock` (`integrity-auditor-T3.5b-r2/repo/tests/runner/test_audit.py`, `test_audit2.py`, `test_audit3.py`, `test_audit4.py` in the session's scratchpad). They print what the runner did and assert nothing. A first try had three failures from my own set-up, mended before the run used here.

| Case | Round 1 | Now |
|---|---|---|
| q1, p1: ended run with days on record and no episodes.jsonl, no note | played anew | refused, model and plain arm, exit 1 and closed by hand |
| q5: call log gone, the note silent on it | 30 new calls | refused, names the file and the note |
| q3: `--anew` for a model | 30 new calls | refused |
| p3: `--anew` for a plain arm | result silent | result has `anew` |
| p9: a finished model episode again | 30 new calls | refused |
| q7: files=lost, the log whole | result silent | played; from_file has days 0, not_played 5 |
| p6: two files swapped | refused | refused |
| p2, p4, p8 | played | unchanged, as the answers say |
| x4: a model killed on days 4 and 9, then finished, then a fourth run | | asked 5, 6 and 21 times: each of the 30 days once, and once more for each of the two calls under way at a kill; the fourth run is refused |
| x5: three earlier runs, the third lost from day 2, the second from day 5, the first whole with 8 days | | 8 days from file, all made by run 1, then new ones; model and plain arm |
| x2: killed in the very first call | | refused without a note; with a plain note it plays from day 0, no false "lost" needed |
| x1: call log gone before the end was recorded (with or without episodes.jsonl), result.json gone after it | | 30 new calls, with a plain note; if episodes.jsonl went too, without any note |
| x3: first attempt under `bash -c "..."`, no note | | second run not refused |

## Findings
- The blocking finding of round 1 is resolved, and so are both major ones. I checked each against the code by running it.
- [minor] One way to a second draw is left that the ledger could close (x1). `shows()` reads `api_calls` from the folder's `result.json` alone. If that file goes after the end was recorded, and the call log had gone before, the model is asked anew, although the run's end in the ledger says api_calls 6. The table of gone files does not have this mix, since each of its rows has all files go at one time. It is not without a trace: C4 reports the run twice, for the count of calls and for the missing file, and both stay until they are waived. So it does not hold up a pass. Reading `api_calls` from the ledger's end as well would close it; best done before T4.4 freezes the file.
- [minor] The runner plays an official run whose own command it could not read later (x3). Section 7 of the expected page says so, and on sealed worlds 7.1's stop 9 refuses such a command. The runner could refuse at the start if the command on record does not give the episodes it is about to play.
- [minor] `MODEL_ARMS` holds llm-A, llm-B and llm-C. 10.4 also names llm-A-practice, sft-small and sft-base among the arms that play one episode a run, and those call a model. They are not built, so nothing is wrong today. An arm that is added without entering this list would get the looser rules of an arm whose answers repeat.
- [minor] Test order (known weakness 5). The commits bear out what the package says: 4145968f has the tests before the code of 2a6107f6, and that commit also has one test and 36 faults by the code's author. test-engineer read them and kept them, the table that test-engineer then wrote itself found 12 faulty rows in the author's code, and all 157 faults are caught in the registered run. The changes in the two older test files only add `not_played` and make one expectation stricter. I see no test that was loosened.
- [minor] Run 1d has not been registered on this code and simulator. Its last finished run, R-20261228-215101-5b26f0, is older than T2.7c's merge. R-20261229-033345-f2c0e7 was still running when I looked. My pass does not cover its outcome: a red test there reopens the question.
- Known weaknesses 1, 2 and 8 come down to my check of each note against the run's folder. That check is a real duty and not a formality: for a model nothing else stands between a wrong `files=lost` and a second draw. `not_played` now makes it visible.
- The package does not hint at a verdict and names its own slips.

## Questions
1. Will x1 be closed before T4.4, by reading the ledger's `api_calls`, or left to C4? A line in the task that freezes the file is enough.
2. Which task adds llm-A-practice, sft-small and sft-base to `MODEL_ARMS`, and is there a test that fails if one is left out?
3. What came out of the four reruns (1d, 5, 6 and `breaks_t33b.py`)?

## Verdict
pass. In round 1 an official episode could be played again and nothing in the lab showed it. I can no longer do that with any of the cases I tried: the runner refuses, or the result says how many answers were left on file, or C4 reports the run. The exceptions are the ones the package names: a plain arm's lost file, a run from which every sign was removed before its end, and a command that hides what it plays, for which stop 9 stands on the sealed worlds. A chain of runs asks a model for no day twice that has a reply. The six runs are what the package says they are. I would put my name to this runner for the arms that are built, on two conditions that lie outside its code: no official run of a model starts before T4.2e is closed, and none is played on from file before the check of its note is filed. Not checked: a live model, a sealed world, a power cut, `./h check --deep`, the 157 faults one by one, and the tests line by line.
