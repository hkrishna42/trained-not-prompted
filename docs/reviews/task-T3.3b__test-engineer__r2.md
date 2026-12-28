<!-- task:T3.3b | reviewer: test-engineer | verdict: pass | 2026-12-28T09:05:35Z | S-0445 -->
## Evidence checked

**Which main.** I read and tested main at 8b60296 (runner dc9e15bc). While I was reading, T3.5a was merged (5b248b7) and changed `experiments/evaluate.py`, so I repeated the core on cde1943 (runner 4e5be568). From there to b22890a no file under src, experiments, tests or analysis has changed.

**The harness.** `./h check` shows no FAIL, at 3673 events and again at 3771. `./h freeze verify`: protocol v2 intact. I read 5.1, 5.4, 4.5 and 10.4 in the text in force.

**The four runs from main.** I opened the record, the log and the outputs of each, and compared the code at their commits.

| Run | What I found |
|---|---|
| R-20261228-070820-5357e3, the tests | exit 0, 367 passed, none skipped. Collecting the four parts myself gives the same counts (55, 13, 132 and 167), and event 3593 had them before the run |
| R-20261228-062746-2658cd, the comparison | exit 0, 17 runs, 33 episodes, 0 differences. The two runner hashes in its result are those of the file at 540925e and at 936a3e4. Of what plays, only the runner changed between the two commits |
| R-20261228-065200-d81280, one run through the harness | both commands of the page print what it says: 50 items, and the digest that begins 1e7f2e4c483cdff0. The world file has the hash that the line names. The line adds up to the episode's profit (relative difference 3.1e-15) |
| R-20261228-070823-e55d08, the breaks | exit 0, 35 of 35 caught, 19 selections pass unchanged. The six file hashes in its result are those of main's files. Every failure message fits its break |

The comparison was made before T4.2d and T3.5a changed the runner. The text of `by_sku()` is the same at 936a3e4 and on main now. T4.2d's own comparison (R-20261228-064758-e3393c, nine arms) differs only in pto and random, by its seed rule.

**My own runs.** All in a scratch clone, with `nice` and at most two processes. None is registered, and no figure of them is to be cited.

| What I ran | What came out |
|---|---|
| My 14 breaks of round 1, with my own script, on the merged runner | each turns a test of the new file red, without help from any other test. The unchanged copy: 13, 55 and 25 passed |
| 25 new breaks that the author has not seen | 19 caught, 6 not: m4 to m6 below |
| 240 episodes through `main()`: 8 arms, all 5 kinds, 3 worlds, 2 seeds, against 5.1 as I typed it from the text | nothing wrong. The five arms write the file and the other three do not. The reports are not in the record, and the bound is in hindsight's record only. Every line adds up, and in official runs it equals what the trajectory gives. No SKU earns more than hindsight's bound for it |
| The four arms that the comparison lacks, and llm-A: ppo and ppo-ref with a stand-in arm file, the model arms with the scripted model | 7 passed. None writes the file, and none of its three fields is in a record. On a runner broken for the four arms, exactly those four fail |
| hindsight's solver stopped by the clock: limits of 0.01, 0.1, 0.5 and 2 s in a scratch copy, each played twice | nothing wrong. Status 1 stands exactly where the solver says that it reached its time limit, also beside 0 and 4 in one line. No SKU of the five arms earns more than the bound. A SKU without any plan gets a null, and the run ends well. This answers known weakness 3, though with a changed limit |
| Re-plans forced on chosen days: none, one and four | for both oracles the line has the right count, SKUs and days |
| The author's comparison on four broken runners: heuristic taken out, pto added, random writing the file with the list unchanged, run_id missing in the line | each ends with exit 1 and names the arm and the file or the field. Unbroken: exit 0 |
| 20 kills of the runner as a line lands | no whole record without its line. In 8 of the 20 the line was there without its record, so kills did fall between the two |
| `analysis/tests/test_records.py` | 126 passed. In round 1 one of them was red by plan |
| Main after T3.5a: the new file with `test_evaluate.py`, the static tests of `test_runner.py`, the author's 35 breaks | 68 passed, 25 passed, 35 of 35 caught with 19 selections passing unchanged |

**Not covered.** The whole test suite. A second machine. The comparison on the runner as T3.5a left it. ppo and ppo-ref with a real arm file, since there is none yet. The solver at its true limit of 600 s.

**What I knew of the other review.** I saw in commit subjects and in `./h task show` that integrity-auditor has passed this task. I have not read its reports.

## Findings

**Round 1 is answered.** B1: run 2 is the comparison from main. M1 and m1: each break that I named is now caught by the new file. m2: the comparison has lists of its own and ends with exit 1 on the two runners of round 1 and on two more. m3: the run stands in `docs/ops/looked_at_runs.txt`, and its folder is committed.

**I found nothing wrong in the runner.** What is left are breaks that no test sees. For each I checked by running that the code on main is right.

- [minor] m4: the list of the five arms is held, but not its use. If `play()` also writes the file for ppo and ppo-ref while the list stays as it is, all of these stay green: the new file (13), `test_evaluate.py` (55), all of `tests/runner` (167) and T3.5a's `test_train_seed.py` (29). For llm-B and llm-C the same holds with the new file, `test_evaluate.py`, the static tests of `test_runner.py` (25) and `test_llm_arm.py` (132). Where a test already plays these arms, one assertion that there is no line by SKU would hold it.
- [minor] m5: that a reference arm writes its line in every kind of run is held at `play()` and not at `main()`. If `main()` drops the line in tune and analysis runs, the new file, `test_evaluate.py` and the static tests stay green.
- [minor] m6: three fields of the planners' reports can be wrong without any test noticing: the oracles' count of re-plans always 0, hindsight's status always 0, and hindsight's plan value replaced by its bound. 5.4 prints the first, and by 4.5 a re-plan without a known cause is a validity failure. 10.4 reads the second. This code is T3.3's and older than this task.
- [minor] m7, for T3.5 and not for this task: `test_every_arm_plays_as_it_did_beside_the_simulator` plays every arm file without a training seed. With a stand-in for ppo it fails, because the runner refuses ppo without one since T3.5a. That is loud and hides nothing. Whoever lands the arm file has to give this test a seed and a checkpoint. Leaving ppo out of it would leave m4 open.

**Tests that would close m5 and m6.** I tried one for each break in a scratch file. All pass on main's code, and each break turns only its own test red.

- The two other kinds, played through `main()`.
- A chosen plan that does not know the state of one day: one re-plan, with its SKU and day. The state has to be forgotten after the planner has chosen, because it plays its candidates too.
- `refmip.bound()` with a limit of 0.001 s and without the exact routes: status 1, in all 45 calls that I made.
- hindsight's profits by SKU against its plan values, within 1e-9. At pytest's usual tolerance the break does not show, because the bound is only 1e-6 above the plan.

## Questions

1. To the lead: which task closes m4 to m6 before T4.4 freezes `experiments/evaluate.py`? T3.5b is the next one that changes the file.

## Verdict

pass. The acceptance text is met, and I would put my name to it.

- In every kind of run the five arms write one file of their own. The reports have left the record, and the bound has stayed.
- The profits by SKU add up, and a test fails if a cost or the check of the sum is taken out.
- In the comparison from main no other arm's record changed.
- static_profit stands in naive's official lines only, and every record and line names the hash of the world file that was played.
- The merge came first: T3.3a and T4.4 are open. Of the 533 runs on record none is filed under T3.3a, and none has the arm oracle, oracle-list or hindsight (the runs that T3.3c made of the planner carry labels of their own).

To the question of this round: yes, the 13 tests and the 35 breaks hold what M1 and m1 found missing. They do not hold m4 to m6. Those should be closed before the file is frozen, but they do not keep this task open.
