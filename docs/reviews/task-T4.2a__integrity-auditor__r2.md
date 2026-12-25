<!-- task:T4.2a | reviewer: integrity-auditor | verdict: pass | 2026-12-25T03:12:28Z | S-0445 -->
## Evidence checked

**Not done.** I ran no Python and no tests, and did not try to: the guard refuses it for board members (Q-030). The refusals, the accepted official run and the claim made from it are therefore judged from the code, the test text and the registered test run. The 17 deliberate breaks and the "11 failed" count are the author's scratch results and I did not reproduce them. No other round 2 report was opened. The brief gave no hint of a wanted verdict.

**Integrity checks**
- `./h check --deep`: 16 PASS, no FAIL. `./h scan --all`: 69 MED, no HIGH.
- API spend 0.00 USD. No line in any `llm_calls.jsonl` has `mock` other than true. No official run exists in the ledger. T4.2 is still in review, as D-0260 requires.
- D-0103's scan: 20 `episodes.jsonl` files, 0 records with a non-null `static_profit`.

**Trace, all four cited runs**
- `./h run show`: R-20261225-030414-04fc87, R-20261225-030329-07f116, R-20261225-030347-321853 and R-20261225-030358-066d26 are at e821498, dirty false, exit 0, by run-operator. `git diff --stat` from e821498 and from the merge 3d71610 to HEAD over `experiments`, `tests`, `prompts`, `configs`, `src`, `analysis`, `scripts`, `pyproject.toml` and `uv.lock` is empty, and the worktree has no change there.
- The installed `storegym` in the runs' environment equals `src/storegym` now. R-20261225-030329-07f116's log shows it rebuilt first.
- The expected-outcome file was last committed at 1c0c260 (02:52:50Z), before the first cited run (03:03:29Z). It says openly that its values come from scratch runs.

**Results, read from the run folders**
- R-20261225-030414-04fc87: 275 passed.
- R-20261225-030329-07f116: 182 of 182 logged prompt hashes rebuilt, 1 episode, no day missing. 182 is the line count I made from the raw log in round 1.
- R-20261225-030347-321853: 4 of 4 and 38 of 38, again my round 1 line counts.
- R-20261225-030358-066d26 against R-20261225-015449-d1e6f8, by my own `jq` and `shasum`: call logs equal without `ts`, `latency_s` and `run_id` (digest f5c1c3d762b3516d...), episode records equal without `run_id`, `result.json` equal without the wall time. Taking two helpers out of the arm changed nothing here.

**Read:** the diff of the runner and the arm since round 1, `llm_replay.py`, the diff of `test_llm_arm.py`, D-0257, D-0260, D-0264, D-0265, the answers, the expected file, T4.2a's ledger events, and the harness's freeze, run, citation and seal code.

**Acceptance, point by point**
1. *No finished episode in a failed official run.* `official_faults()` refuses anything but one world and one seed, and `main()` calls it before the client is made. D-0264 fixes the rule. `test_no_finished_episode_sits_in_an_official_run_that_ends_as_failed` covers a mismatch, an outage and a two-episode run. The harness counts campaigns, not runs, so many one-episode runs in one test campaign are allowed (read in the code; the test uses `--worlds dev`). The one gap, a process lost after the record is written, is disclosed, cannot be closed by the runner, and falls under a rule written in advance (D-0264 rule 7, protocol 10.4). I accept it.
2. *Refused unless the frozen files.* The runner needs `configs/llm/<arm>.json`, an intact `arm:<arm>` freeze naming that file, its prompt and the four code files, and the main checkout. It asks the harness after reading both files, so an edit in between shows. A missing or unreadable answer from `./h` refuses the run. Ten refusal cases include the two that the task names, and one test drives the real `./h` from freeze to claim.
3. *Replay.* Done and registered. The program builds the messages itself and fails on an unequal hash or a missing day; three tampering tests show that it does.
4. *Minors and questions.* All five questions and all five minors are answered. The answer on D-0209 is also in the ledger (seq 2115). The wrong test name is corrected (seq 2079 and 2114).
5. *This review,* for my part.

**History.** After the fix, the official-run tests of 5ce2ad5 were restructured, one refusal case now demands all four code files where it demanded one, and the end-to-end test and a harder replay case were added. I found no assertion loosened.

I found no fabrication, no substitution and no number that disagrees with its source.

## Findings

- [minor] **The analysis code's owner has not been told what D-0265 leaves to it.** Weakness 3 and D-0265 rest on T3.7a comparing three things: one configuration hash and one prompt hash per label, equal to the frozen files'; the ledger's arm against the record's arm; and `llm.mock` false. No note or decision under T3.7a, T4.7 or T4.9 names D-0265. D-0257 was filed under T3.7a for this reason. Until this is recorded, it is a control on paper only.
- [minor] **"The harness never lets a mock run be official" is true of the ledger's flag, not of what the runner reads.** The runner and the client read `HARNESS_MOCK` from the environment. The cited runs start with `env NAME=value ...`, so a prefix `HARNESS_MOCK=1` in an official command is easy to write. The ledger would say official and not a mock, `official_faults()` would be skipped, and a script that passes in a double could play. `python -m experiments.evaluate` itself would stop, since the live sender is refused in a mock run. What remains is visible in the ledger's `cmd`, in `llm.mock` and in every log line, but only the comparison above would catch it.
- [minor] **D-0264 rule 3 and D-0257 disagree.** Rule 3 lets an episode ended by a budget stop be played again, uses up no retry, and asks for no ledger note. D-0257 has the analysis stop on any attempt after the first that has no earlier note, and on any third attempt. An infrastructure failure, its retry and then a budget stop would need a legitimate third attempt that the analysis rejects. It fails on the safe side, but the two must agree before T3.7a's code is frozen.
- [minor] **The freeze covers `src/storegym/text.py`, not the copy that runs.** The rules text and the rendering come from the installed `storegym` package. `uv run` rebuilds it when `src` changes, and the cited runs show that. A command that skips the sync could send a stale rules text while the freeze shows intact. The recorded `cmd` is the only sign of it, and a replay in the same stale environment would agree with it. This holds for every arm and the simulator freeze.
- [minor] The replay shares `parse` and `kept` with the arm, as weakness 8 says, and `check_messages` now uses the same code. The cut of the notes is still tested on its own by `test_notes_over_the_cap_are_cut_to_the_longest_start_that_fits`, so I ask for no change.

## Questions

None blocks this pass. Each should be answered in the record of the task it names.

1. T3.7a: will a note or decision under that task quote D-0265's three comparisons, with a test on a constructed folder whose `llm.mock` is true?
2. T3.7a: how does the attempt count treat an episode played again after a budget stop, and does that need a ledger note first?
3. T4.7: will the run brief fix the exact command, with `uv run --locked` and no `HARNESS_*` variable set inside it?
4. T4.9: how are test-world prompts replayed under the seal? This has to be decided before T4.7, because an official run under a `replay` label needs its own freeze.

**A check I wanted and could not make,** for a registered run: in the lab fixture of `test_llm_arm.py`, run the real `./h run exec --kind official --arm llm-A` with a command that begins `env HARNESS_MOCK=1` and plays the double. Report the run's `mock` flag in the ledger, its status, and whether `./h claim add` accepts an analysis of it. I expect false, ok and accepted, which would confirm the second finding.

## Verdict

pass. Both majors of round 1 are resolved by code that refuses the run before any call, with tests and a recorded decision for each, and every minor and question has a written answer. The four runs trace to the code on main, and every count I could make agrees with them. The remaining findings concern controls that belong to T3.7a, T4.7 and T4.9; none exposes a result today, because no official run and no model call exists. This pass covers the runner with a scripted double. It says nothing about any model. It does not lift D-0260: T4.2 stays open and T4.3 makes no live call until test-engineer has passed this task too.
