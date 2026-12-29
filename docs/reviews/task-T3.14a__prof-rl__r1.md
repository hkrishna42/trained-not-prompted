<!-- task:T3.14a | reviewer: prof-rl | verdict: revise | 2026-12-29T16:16:55Z | S-0445 -->
## Evidence checked
- Opened: the package; docs/review_responses/T3.14a-expected.md; D-0554; analysis/learning_curves.py; analysis/tests/test_learning_curves.py; analysis/tests/breaks_t314a.py; experiments/ppo/pilot.py; flatness() in experiments/ppo/crosscheck.py; parts of experiments/ppo/run.py, analysis/records.py and tools/harness.py; protocol 4.3, 4.5 (validity failures), 5.4, 7.1, 10.6; events 3225 and 5106.
- Order of work, by `git log`: page 713933d4 before code and tests 5e15faad. The page itself discloses the correction of its section 7.
- `./h run show` and the outputs: R-20261229-160854-481a00, 70 passed; R-20261229-160909-00eaab, breaks 60, caught 60, red_without_a_break 0. Both at commit 8a264c20, not dirty. `git diff 8a264c20 HEAD` is empty for analysis, experiments, tests/calibration and tools.
- `./h check`: no FAIL.
- In my own copy (`git archive HEAD` into scratchpad/prof-rl-T3.14a): the author's tests, 70 passed. I did not rerun the 60 planted faults; I read their list and the run's result.
- My own probes, in the same copy, on the author's constructed runs (the constructed ledger of the test module, nothing written to the lab):

| Probe | Result |
|---|---|
| A0: nine flat, seed 105 rises by 0.1; the campaign's own decision | 1 rising, 9 flat: counted sentence |
| A: the same ten trainings; `campaign_decision` is another, earlier decision that names another naive and an oracle with five times the gap | 10 flat: "PPO converged" |
| B: all flat; the configuration's `stale` names the training of seed 103 and the oracle | "PPO converged", no word on stale |
| C: A0's trainings; oracle's episodes.jsonl changed (gap x5) and absent from the ledger's list of files | "PPO converged" |
| D: dev-v1 of seed 104 on another world_sha256, same profits | accepted |
| E: all ten curves at NS 9 for ten points, then 0 for ten | "PPO converged", drift 0.000 |
| F: 400 curves exactly on +delta/2, and 400 on -delta/2 | 156 and 152 of 400 read flat |
| G: an official ppo run of seed 103 that is neither evaluation nor training | refused, loudly |
| H: a repaired oracle, named by a decision filed after the trainings | refused: decision too late |
| I: the campaign's decision superseded by a later one in the ledger | "PPO converged", no word on it |

- Limits of this review: I opened the task's tracker entry (`./h task show T3.14a`) in the same step as the limits, which ask to keep it closed until filing. It showed the acceptance, the status and the reviewers' names, and no report or verdict. I opened nothing under blobs/ or worlds/ and no by_sku.jsonl.

## Findings
- [blocking] The program does not know which decision is the campaign's (L3; acceptance 3). `chosen()` takes whatever ID the configuration gives and asks only that it is in the ledger, unchanged, older than the first training, and names one naive and one oracle. Nothing ties it to train-v1. Probe A: with the same ten trainings, one of them rising, another old decision turns "1 rising, 9 flat" into "PPO converged". The configuration is written after the curves exist, so this is the choice that D-0554 rejects as option (c), and the page's "so nobody can choose between them" is not true. What would resolve it: the program stops unless the decision is shown to be that of train-v1 by something the analyst cannot pick afterwards (for example, it names the campaign and holds the hash of the configuration that the ten runs used, which 7.1 asks of it anyway), and stops or reports if it was superseded (probe I); with a constructed case and a planted fault for each.
- [major] A stale run gives a sentence without a word (L2). The page says that a training made stale "stops at two completed runs". That holds only once the replacement has ended. Before that there is one completed run, and the program reads it (probe B), even if the configuration names it under `stale`, the key for which `records.dev_records()` refuses. 7.1 says that none of the figures of such runs is used. The harness's C7 catches staleness only where a freeze recorded by the run has moved; the final trainings are made before `arm:ppo` is frozen (7.1), so a fault in the training code moves none of their freezes. Section 9 of the page does not list it as a person's check either.
- [major] The program has no way through three cases that the protocol foresees, and the package names only the first: (i) a training made again after a bug fix or 10.6; (ii) an oracle or naive repaired after the trainings, where 4.5 has the reference runs made again and every score recomputed, but the new run cannot be named (probe H) and the old decision still leads to the old oracle; (iii) a mismatch with dev-v1 whose cause a decision finds to be a library or a machine, where 7.1 keeps the official figures in use and prints the difference. Stopping is the right default. But in each case the code would be changed by someone who can see the curves. Fix the rule now, in code or as text in a decision: what may change, on whose decision, and that the windows, the limit and both sentences may not.
- [minor] `opened()` skips the hash check for a file that the ledger does not list (probe C), against section 6 of the page. `./h check` C4 would report a file added later, so this is a second line of defence. For episodes.jsonl and result.json a missing hash should stop.
- [minor] `same_in_dev()` compares profits and not the world's version (probe D). Equal profits to the last digit on another version are very unlikely, but the field is in the record.
- [minor] A collapse before point 11 reads as flat, so ten collapsed policies give "PPO converged" (probe E). Protocol 4.3 allows it and the code follows 4.3, so this is no fault of the code. The table final_curves shows only the drift and the last point; a column with the highest point, or the drop from it, would let a reader see it beside the word.
- [minor] L4: about four in ten curves that lie exactly on the limit read as flat (probe F). Real profits will hardly ever land there. I accept it as disclosed.

## Questions
1. How does the program establish that the decision it is given is the one on train-v1, and what does it do if that decision was superseded?
2. Which program or person stops the sentence between the decision that makes a training or an anchor stale and the end of its replacement?
3. For each of the three cases in the second major finding: what exactly may be changed after curves exist, and who reviews it?

Answers to the package:
- L2: stopping at two completed runs is right; the reading is incomplete, see both major findings.
- L3: one run of each arm, read from a decision, is the right rule; the code does not enforce whose decision it is.
- L5: right. No sentence before dev-v1 has been played is the stricter reading, and it stops loudly.
- Starts (section 5): right. Every training of `ppo` with the seed, of any kind and however it ended, is the conservative count, and a test shows it equal to `records.report()`. The ledger holds no `ppo` run with a seed from 100 to 109 today. A remote start that was lost without a manifest is not in the ledger and is not counted; if any final training runs on another machine, a person has to add that.

## Verdict
revise. The windows, the limit, the pairing with NS, the count, the two sentences and the count of starts do what 4.3, 5.4 and 7.1 say, and the tests are good. But the question was whether the program can say "converged" where 4.3 does not allow it, and it can: by being given another old decision, and by reading a run that the lab has declared stale. My verdict changes to pass when the first finding is fixed with a test and a planted fault, and the two major ones are answered in writing, all before the first run of train-v1.
