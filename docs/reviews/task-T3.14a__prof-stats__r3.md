<!-- task:T3.14a | reviewer: prof-stats | verdict: pass | 2026-12-29T18:49:04Z | S-0445 -->
## Evidence checked
- Read: "Round 3" of the package; `docs/review_responses/T3.14a-round2.md` (it sums up prof-rl's round 2; I have opened no report of prof-rl and not the tracker entry); D-0606; the whole diff 5b92e4d7..HEAD of the program, the tests, the planted faults and the page; protocol 4.5, 7.1 and 10.6 on repairs; the head, the family counts and four paths of `worlds/index.json`.
- Order of work, by `git log`: page 12d3152e, tests 7d6382b6, program db7914c5; then two more cases, tests eb157763 and program ed79a323. The functions that the program calls (`experiments/ppo`, `records.py`, `confirm.py`, `evaluate.py`) are unchanged since round 2.
- Runs, by `./h run show` and their folders: R-20261229-183733-9566d3 (138 passed) and R-20261229-183807-c8cddf (`breaks` 115, `caught` 115, `red_without_a_break` 0, `not_caught` empty). Both on 2ad64acf, not dirty, exit 0.
- My own copy by `git archive HEAD`: 46 of the 138 tests, those on the closing of the line, corrections, the check, the bound, the sentences and the readings, pass. The other 92 I did not run there.
- My own probes on constructed runs, inline in that copy, no file kept:
  - Ten trainings with the final seeds that show curves rising by 0.04, then the line changed from `oracle` to a bound twice as far away, then the ten official trainings. Filed as arm `ppo`, kind dev or smoke: the program stops and names both decisions. This was my probe A1 of round 2, and it is closed.
  - The same, filed under another arm: first finding.
  - `check_line()` with the real `worlds/index.json` (36 train and 6 dev worlds) and constructed anchors, with no world file in the copy: it holds for the right lists of worlds and stops at one train world less. The tests use an index and absolute paths of their own, so this was open.
- The ledger today: 18 runs of `experiments.ppo.run`, all filed as arm `ppo`, kind smoke, with the seeds 0, 1 and 2.
- Not done: I planted none of the 115 faults again, did not run `./h check`, opened no run folder of T2.9 and nothing else under worlds/, blobs/ or any by_sku.jsonl.

## Findings
- [major] **There is another way of the same kind: a training of a final seed that is filed under another arm.** `final_trainings()` asks for the ledger's arm `ppo`, and nothing compares that name with what is run: `run.py` takes its arm from the configuration and never looks at the ledger's. In my probe ten trainings by `experiments.ppo.run` with the seeds 100 to 109, filed as arm `smoke`, kind `smoke`, or as `ppo-ref`, kind dev, close nothing. The line is then changed, and the program says "PPO converged", 10 flat. Here the table of starts shows 1 for each seed, so the trace that I relied on in round 2 is not there, and the number of starts that 7.1 has printed is too low. The arm `smoke` is what this lab files its smoke runs under, these two among them, so such a name can be given in good faith. It does not hold up the pass: no such run exists; all 18 trainings so far carry the right arm; 7.1 and section 11 of the page leave no lawful use for a final seed before the line; a harmful change of the line needs the reviews of 7.1 and, for the bound, Hari's approval; and no filter on a ledger can catch every wrong label. But the repair is as small as the last one and costs nothing now: let any run whose command is `experiments.ppo.run` and whose seed is 100 to 109 close the line, whatever its arm. `ppo-ref` has the seeds 200 to 202 (section 6 of the protocol), so its place in `test_other_runs_close_nothing` with seed 100 protects no lawful run. Please do it with a test and a planted fault, or give section 9 a search of the ledger by command and seed, before the decision on `train-v1` is filed.
- [minor] **D-0606's exception for another index needs two more conditions in its text.** See the answer below.
- [minor] The stop for a late correction names the new decision twice ("D-0001 superseded by D-0002, D-0002"), once as the one that supersedes and once as a line filed late. It is right, but reads like a slip.

## Questions
None that has to be answered before this pass.

**The package's questions.**
- *Is the way of round 2 closed?* Yes, for every kind of run and every way of ending, for the first line and for a correction. *Is there another?* Yes, the first finding. Beyond it I see only what the package names: a run that never reached the ledger.
- *Is the exception for another index right?* Yes in substance, and it does not lean. A curve depends on the train and dev worlds, the code, the configuration and the seed. If none of these changed, a new training would give the same bytes (7.1), so making it again could change no reading and keeping it favours nobody. As written, though, it looks at the worlds alone. It should also say:
  1. that every other file in the ten runs' `files` has the same hash, `arms_file` and the code of storegym among them. `run.py` reads `open/arms.json` and refuses to start if its list is not what the network holds, and the index records a hash for the arms (`records.arms`);
  2. that case 1 goes first. If the index changed because of a simulator bug, 10.6 has every official run made again, also where the train and dev worlds came out the same. "The trainings stand" must not be read against that.

  The protocol wins over a decision in any case, and the program stops there until its code is reviewed, so nothing wrong can come of it unseen. A line in the next decision that touches this is enough.

## Verdict
pass. My major finding of round 2 is repaired as I asked, with tests for five kinds of start and a planted fault for each. The replaced line now says what changed, the caption is fixed on the page, and the check of the line works on the real index. The sentences, the windows, the limit and the calculation are those that I signed in round 2. What is left needs a wrongly labelled run of a seed that nobody may use yet. It should be closed before the decision on `train-v1` is filed, since it would leave no trace in the table of starts.
