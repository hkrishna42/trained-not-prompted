<!-- task:T3.14a | reviewer: prof-rl | verdict: pass | 2026-12-29T18:49:51Z | S-0445 -->
Round 3. The task's tracker entry and prof-stats' report of this round stayed closed. All figures come from constructed ledgers and are no result.

## Evidence checked
- **Opened:** the package, docs/review_responses/T3.14a-round2.md, the changes of the page, D-0606, D-0593, the diff 5b92e4d7..HEAD of analysis/learning_curves.py and its tests, experiments/ppo/run.py, the harness's rule on stale runs (tools/harness.py, C4-runs), protocol 4.5, 7.1 and 10.6, and the acceptance of T0.11.
- **Runs from main**, both at 2ad64acf, not dirty, exit 0: R-20261229-183733-9566d3, 138 passed. R-20261229-183807-c8cddf: `breaks` 115, `caught` 115, `red_without_a_break` 0. `git diff --stat 2ad64acf HEAD -- analysis experiments src` is empty.
- **Order in git:** page 12d3152e, tests alone 7d6382b6, code db7914c5, two added cases ed79a323.
- **`./h check`:** no FAIL; one WARN on C4, waived.
- **The ledger:** 29 `ppo` runs, all of kind smoke, with seeds 0, 1, 2 or none; no `ppo` run with a seed from 100 to 109. No run of `experiments.ppo.run` under another arm's name.
- **My own copy** (`git archive HEAD`, scratch folder prof-rl-T3.14a-r3): the author's tests, 138 passed.
- **Round 2's probes again.** A line, then one training of seed 100, then a second line with a gap five times larger, then ten official curves that rise:

| The one training | Result |
|---|---|
| `ppo`, kind dev, smoke or tune | stops |
| `ppo`, made elsewhere, began before the correction, imported | stops |
| a dev run before the first line (J0) | stops |
| **R:** the same trainer and seed 100, registered with `--arm smoke`, or with `--arm ppo-ref` | "PPO converged"; starts of seed 100: 1 |
| **V:** `--seed 0`, and `HARNESS_SEED=100` set inside the command | "PPO converged"; starts of seed 100: 1 |

- **The new check of worlds on the real `worlds/index.json`** (36 train, 6 dev worlds): a configuration with all open worlds passes; a dev world less, a dev world trained on, and a sealed world in the curve are refused.
- **Not checked:** the 115 planted faults were not run again by me, nor the lead's scratch run with T3.7f. I did not try the check on a filed pilot configuration. No world file was opened.

## Findings
- [major] **There is one more way, by the arm's name.** The time closes at a run whose arm in the ledger is `ppo`. Neither the trainer nor the harness compares that name with the configuration's `arm`: `experiments/ppo/run.py` reads the seed and the configuration, and not the arm. So the same training registered as `--arm smoke`, which is how this lab registers most smoke runs, shows the curve of a final seed, closes nothing, and is missing from the starts that 7.1 has the paper print. The command is in the ledger, so the program can see it. The simplest rule: any run of the trainer with a seed from 100 to 109 closes the time and counts as a start, whatever its arm. `ppo-ref` has the seeds 200 to 202 (8.8), so no lawful run is lost. V is the same with a seed hidden in the command; 7.1 already refuses an official run that sets a `HARNESS_` variable, and `records.py` has `sets_variable`. I do not block on this as I did in round 2: there a true record (`dev`) left the line open, and here the record itself has to be wrong about its arm or seed. It has to be closed, or given to a named person with the command for the search, before the first run of `train-v1`.
- [major] **D-0606's exception for the index is right about the curves and cannot be carried out as written.** If every train and dev world has the same path and hash, no curve and no anchor on dev worlds can have changed, and nobody can use the exception to choose, since the comparison is mechanical. But three texts stand against "the trainings stand". (a) 10.6 says that after a simulator bug found after G2 every official run is redone. A decision cannot make an exception to the frozen protocol. (b) `worlds/index.json` is in the freeze `open-worlds` and the sealed worlds are in `test-worlds`. A repair moves both, so the harness holds every official training as stale, and it can back no claim. (c) T0.11, which would let a finished run stand after a signed change, refuses a changed world by its acceptance. The program stops meanwhile, so no wrong sentence can come out. Answer in writing: either the trainings are made again whenever the index changes, or the exception holds only where 10.6 does not order the runs made again and a rule that Hari signed lets them stand. It then also needs the condition that the trainings' own code files are the same.
- [minor] The page says that a training of `ppo-ref` with seed 100 closes nothing, and a test holds it. If the first finding is repaired as I suggest, both change.

**The package's questions.**
1. *Is the way of round 2 closed?* Yes, for every kind, for failed, broken-off and imported runs, and for the first line as for a correction. *Is there another?* Yes: a wrong arm or a hidden seed in the record, by the first finding. Outside the ledger there is the lost remote run, which the page gives to a person.
2. *The exception for the index:* right as a matter of method, not in force as written, by the second finding. The rest of case 2 answers my major finding of round 2: field by field, each with its reason, and all ten trainings again with another configuration.
3. *The minor findings of round 2* are answered: worlds and seeds, the missing bound, the search for stale runs, and the table beside "converged".

## Questions
1. Will a run of the trainer with a final seed close the time whatever its arm, or who searches the commands before `train-v1`, and with which command?
2. Under which text would the trainings stand after a repair of sealed worlds, given 10.6 and the freeze `open-worlds`?

## Verdict
pass. The blocking finding of round 2 is closed, with tests that were red first and planted faults, and my own probes stop where they should. Both sentences stand as signed, and nothing written after a correctly recorded training of a final seed can change what the program reads. The two major findings need a wrong record or a repair that has not happened, and in the second the program stops. I ask for a written answer to both before the first run of `train-v1`.
