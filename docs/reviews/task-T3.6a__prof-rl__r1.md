<!-- task:T3.6a | reviewer: prof-rl | verdict: revise | 2026-12-29T16:35:12Z | S-0445 -->
## Evidence checked
- Opened: the package; docs/review_responses/T3.6a-expected.md; D-0553, D-0557, D-0452, D-0505; events 3497, 4393, 4394; the inputs, `versions` and `loop` parts of analysis/pilot.py; analysis/keep.py; `attempts_of`, `carries` and `hold` in analysis/describe.py; experiments/ppo/pilot.py; analysis/tests/test_loop.py; protocol 4.2, 4.3 and the passages of 4.5 on validity failures. T3.6a's tracker entry and the other reviewer's report stayed closed.
- Order of work, by `git log`: page 608f6498, tests 270e33ba, code be99cd78.
- `./h run show` and the outputs, all three not dirty: R-20261229-161126-919aa6, 406 passed; R-20261229-161822-c6e12c, 164 calls, 204 files, `differ` 0, `tests_failed` 0; R-20261229-162521-36c9aa, `breaks` 66, `caught` 66, `red_without_a_break` 0. `git diff 56c79d31 HEAD -- analysis experiments` is empty. `./h check`: no FAIL.
- In my own copy (`git archive HEAD` into scratchpad/prof-rl-T3.6a): test_loop.py, 56 passed. I did not rerun the other 350 tests, the comparison or the 66 planted faults.
- 4.2's rule worked out apart from keep.py on 20,000 random attempts of `heuristic`, `pto` and `ppo`, some pairs with D at or below 0: 0 disagreements in `m`, `c` and the verdict.
- My own probes, on the author's constructed lab:

| Probe | Result |
|---|---|
| P1a: `pto`'s attempt 0 crashed; attempt 1 earns 80, 80; attempt 2 earns 100, 80 | attempts 1 and 2 kept; the loop has attempt 2 |
| P1b: the same; the crash was the lab's fault, found late, and attempt 0 (90, 90) is run again after attempt 2 | attempt 0 is put first and kept, 1 and 2 are now refused; the loop has attempt 0 |
| P2a: the pilot's training with seed 0 beats the bound on one pair, `E` not doubled | refused |
| P2b: the training with seed 1 does so | taken: the term goes from 0.0026 to 0.024654, `c` of attempt 1 to 0.315310, and an attempt with `m` 0.1125 is refused in place of kept |
| P2c: the training with seed 0 does so, `E` doubled | taken in the same way, although that run is an input |
| P3: a `tune` run without an end, or ended by signal 9, that nobody named | listed like a crash and counted; "stop" is empty |
| P4: an attempt of `ppo` whose record has another evaluate.py and run.py than the pilot's | a verdict, no word on it |
| P5: the attempt after one that asked for an audit | "stop" still says that the loop waits |
| P6: attempt 0 crashed and the second pilot doubled `E` | right: three scores of the second pilot, budget 2 `E`, first scored version kept |

My first try at P2 changed the curve so that `E` was doubled, and said nothing about the bound; the rows above are from the corrected probe.

- Rulings of my own role behind this work: the paired form for `pto` with a random fit (event 4393, acceptance 4); the words of D-0505 on a crashed attempt 0 of `ppo` (acceptance 3 and 6); D-0452 has prof-rl review each decision on a fault of the lab's own. I did not write the program, the page, D-0553 or D-0557.

## Findings
- [blocking] An attempt 0 that is run again late rewrites the loop (acceptance 6 with 7). 4.2 has such an attempt judged "against the version kept by then", for every arm. `numbered()` always puts the runs of `attempt_0` first, whenever they started. In P1b, 4.2 holds attempt 0 against attempt 2: `m` is -0.0125, so it is refused and attempt 2 stays. The program keeps attempt 0, turns two verdicts that were on file from kept to refused, and ends with another version, without a word. The configuration cannot say it otherwise, since `numbers` starts at 1. The page has no such case. Resolve it with a hand case, a test and a planted fault; if the case is not to be judged by the program, it has to refuse a run of attempt 0 that started after a later attempt. For `ppo` the page should also say which pilot then gives the threshold.
- [major] The pilot's trainings can beat the bound unseen (Q1; P2b, P2c). An arm above the bound on any pair is a validity failure (4.5), and that is D-0557's own reason for Q1. But seeds 1 and 2 are never inputs, seed 0 leaves the log where `E` was doubled, and `experiments.ppo.pilot read` does not look at the bound. Their scores stand behind every threshold of `ppo`, and a score above the bound makes `c` larger, so it refuses attempts. Either the three are held to the bound here or in the reading of the pilot, or the page names who does it, and when.
- [major] A run that broke off passes for a crash (P3). By 4.2 an attempt that the machine ended is no crash, keeps its number, and no later attempt starts before it has ended. The package says that the program cannot know of a run that nobody names. Here it can see it: it prints "no end on record" or "a signal (9)" itself and leaves "stop" empty. A try is then lost, and the next version is judged too early. The `loop` row should say that it waits until a person has given the cause.
- [minor] P4: only the files that the configuration names are compared with the pilot's. 4.2 lets an attempt change the arm's one file and never the evaluator. A repair of shared code can be rightful, so a refusal may be too much; a list of the recorded files that differ, `train.py` apart, would let a person see it.
- [minor] P5: "the loop waits until it has closed" stays in every later verdict, since nothing can say that the audit has closed. A line that is always there is no longer read. Let the configuration name the decision that closed it, or word it as a record.
- [minor] The program does not hold `store_days_used` of `heuristic` and `pto` to `E` (4.3, Parity). The acceptance does not ask for it. The page should say under "Not here" where that is checked.

## Questions
1. What does the program do with a run of attempt 0 that started after a later attempt of its loop, for each of the three arms?
2. Where are the pilot's trainings with seeds 1 and 2, and that with seed 0 after a doubling, held to the hindsight bound?
3. Who reads "no end on record" before the next attempt starts, and what in the output tells them to?

Answers to the package:
- Q1: yes, (b) is the protocol's. 4.5 speaks of an arm on a pair and not of a score. It has to reach the pilot's trainings too (second finding).
- Q2: yes, (b). A run beyond the 30 must not be passed over, and `no_attempt` with a decision is the way out.
- Q3: yes, both ways of counting give the same number of versions still to come.
- The threshold: right in every case of (3), the doubled `E` and P6 included, but for a pilot score above the bound; right in (4), with my own ruling behind it; right in (6), but for an attempt 0 that is run again late.

## Verdict
revise. The rule, the last checkpoint, the three scores, the doubling and the paired form are right, and my own calculation agrees with every verdict that I tried of the rule itself. But in one case that 4.2 foresees, the program gives another kept version than the protocol and changes verdicts that were already on file, in silence. My verdict changes to pass when that case is judged as 4.2 says or refused, with a test and a planted fault, and the two major findings are answered in writing, before attempt 6 of `heuristic` and the first attempts of `pto` and `ppo` are judged.
