<!-- task:T3.4 | reviewer: test-engineer | verdict: revise | 2026-12-25T03:14:57Z | S-0445 -->
## Evidence checked

I am a fresh test-engineer: I wrote neither round 1's report nor any test of this task. I worked on a scratch copy of caaddc9 (`git archive`), one process at a time, with the author's locked scratch venv. My runs are review checks, not registered runs, so nothing below may be cited as a result.

**The package's evidence**
- `pytest -q experiments/tests/test_ppo.py` on the copy: 41 passed in 21.40 s, none skipped; imports resolve to the copy.
- `./h check`: 16 PASS, no FAIL.
- Tree hashes: `experiments/ppo` is 3a0a137 at caaddc9 and at b850a53, the commit the break run used. `src` is unchanged since 2430423, the cross-check's commit.
- R-20261225-025112-13a4f7: 41 passed, exit 0, dirty false, commit caaddc9.
- R-20261225-022917-fb6bd5, `breaks.json`: 49 breaks, all with verdict "caught".
- R-20261225-022635-a42558: 360 arrays, 0 differing. Its record names the old code only by a scratch folder, so I compared that folder's `experiments/ppo` with 2430423's: no difference.
- R-20261225-020034-668736: exit 1, and the failing test is the peeking policy's, as intended.
- R-20261225-004403-5fd625, recomputed from `curves.csv` with awk: 20 checkpoints per seed, each at the right rollout and store-days; Delta_flat positive for 10 of 10 single-file and 9 of 10 SB3 seeds; `c_run` 0 at all 400. From `episodes.jsonl`: 400 rows, held and untrained days 0.
- **My own reproduction with the merged code**: seeds 300 and 310, 40 rollouts, 20 evaluation seeds. Mean profits 363.74510787671227 and 386.927501369863 equal `curves.csv` to every digit. The decoder change moved neither.

**Round 1's findings**
- I read each new test against B1 to B6 and M1 to M3, and reran 13 of the author's 49 breaks: H2, N2, F1, C2, K2, K5, Q5, L1, L3, A1, A3, P2, R1. All 13 are caught, by the tests the table names.

**My own breaks**
- I made 24 breaks of other kinds, one at a time, and ran 40 of the 41 tests against each (all but the SIGTERM test). **5 were caught and 19 were missed.**
- Caught: n18 normaliser epsilon 1.0; n19 variance update without its between-batch term; n21 held-input refusal removed; n22 C_run tracked from one row; n23 the evaluator dropping a day from the counts.
- Missed: listed under the findings.

**Is the code right where the tests are blind? On every path I checked, yes.** I wrote 12 gap checks. All 12 pass on caaddc9, and each of the 19 missed breaks turns at least one red, so none is an equivalent change. Two are worth noting:
- One whole rollout of `collect` equals SB3's own `collect_rollouts` from the same weights and torch seed: observations and actions exactly; rewards with the bootstrap, values, log-probs, advantages and returns within float error. It crosses one truncation and ends in mid-episode.
- An update in 4 minibatches over 3 epochs equals SB3's `train()` on the same minibatches: largest gap 6e-8, largest movement 0.032.

I also trained both implementations on three different worlds at once. Both ran, and all three worlds' SKUs appear in the training rows.

Files, which the author may use: `/private/tmp/claude-501/s/266707906230/scratchpad/test-engineer-T3.4-r2/test_gaps_r2.py` (checks g1 to g11), `mutate.py` (the breaks), `mine.log` and `author.log` (output). `mine.log` was written before g11 existed, so it shows n24 with none of my checks red; I reran n24 afterwards and g11 catches it.

**Not checked**
- I did not run the other 36 of the author's breaks, or rerun the cross-check beyond 40 rollouts.
- I did not train a faulted learner through the cross-check, so I do not know which learner breaks below it would catch.
- I saw that prof-rl's round 2 file exists. I did not open it.

## Findings

Round 1's B1 to B6 and M1 to M3 are closed. I found no fault in `experiments/ppo`. Every finding below is about tests, so none needs a rerun of the cross-check if `experiments/ppo` stays as it is.

- [blocking] **B1. The return and advantage tests do not see which value the bootstrap uses.** The acceptance text asks for unit tests of returns and advantage estimates. `gae()` is well tested on numbers it is handed, but `collect()` chooses those numbers. Every toy problem shows one constant observation, so V is the same at every step and row, and the one-update test hands one rollout to both learners. All 40 tests pass when:
  - n08: the rollout's last bootstrap is V of the previous observation, not of the one after the last step;
  - n09: the values at truncation are added to the wrong SKUs;
  - n20: the SB3 glue drops `TimeLimit.truncated`, so the library stops bootstrapping at truncation.

  Needed: a test in which V differs between steps and rows. My g3 does it and is red on all three.
- [major] **M1. Nothing tests that training is random in the way the design assumes.** These pass: n01, every episode of every store replays one seed; n02, the episode stream ignores the training seed; n03, initial weights and action sampling ignore the training seed; n04, training uses only the first world it is given. Both learners share the episode stream, so the cross-check cannot see n01, n02 or n04. n02 and n03 would make training seeds less independent, and T3.5's variance estimate and seed rule rest on that independence. No test, and neither the pilot nor the cross-check, gives the trainer more than one world, which is how T3.5 will use it. (g5, g5b, g6)
- [major] **M2. The learner is tested only with one minibatch and the test's own optimiser.** Attempt 0 uses 32 minibatches. These pass: n05, only the first minibatch of each epoch is used; n06, minibatches are never shuffled; n07, advantages are normalised over the rollout instead of the minibatch; n10, `learn()` ignores the learning rate and epsilon in `hp`. T3.6 will edit these settings. (g4, g9)
- [major] **M3. "A shared per-SKU policy" has no test.** These pass: n11, each SKU's row holds its neighbour's stock and sales; n12, a feature leaks the SKU's position. Needed: permuting the SKUs permutes the actions, and each row holds its own documented values. (g1, g2)
- [major] **M4. What an action means is not tested, only its bounds.** D-0216 says level j orders the fewest whole cases that reach j/20 of capacity. These pass: n13, the level rounds down; n14, middle levels order twice as much; n15, the price index is shifted by one. The tests around the decoder compare `decode` with itself or look only at the bottom and top levels. (g7)
- [major] **M5. Nothing tests that evaluation encodes an observation as training did.** n24, evaluation clipping at 5 while training clips at 10, passes. The clip count would then also be wrong, since it is taken at 10. (g11)
- [minor] **m1.** Two cross-check helpers are loosely tested: n16, `flatness` comparing with all earlier points, and n17, checkpoints taken at the last k rollouts, both pass. The cited run is right on both; I recomputed it from `curves.csv`. (g8, g10)
- [minor] **m2. "49 of 49 caught" is not a coverage figure.** The tests were written against those 49 breaks. Weakness 8 says only these kinds were tried, which is honest; wherever the 49 are cited, say beside them that 19 of 24 new ones were missed.
- [minor] **m3.** The equivalence run's `result.json` identifies the old code by a scratch path only. Recording its tree hash would let a reader check it after the scratch folder is gone.

## Questions

1. T3.5 trains on several train worlds. Will its first registered run record which worlds and how many episodes of each a seed saw? That would show M1's n04 directly in the data.
2. Which learner faults would the cross-check catch at its budget? Weakness 2 says this is unknown. With B1 and M2 tested, I do not ask for the experiment.

## Verdict

**revise.** The code passed every check I made, the merged code reproduces the cited numbers I tried, and round 1's findings are closed. I cannot pass it because the acceptance text asks for tests of returns and advantages, and three faults in exactly those numbers leave every test green.

I would pass it when:
- B1 has a test in `test_ppo.py` that passes on the current code and is red on n08, n09 and n20;
- M1 to M5 are answered, by tests or in writing with evidence;
- a registered run from main shows the new test file passing.

If `experiments/ppo` does not change, nothing else needs rerunning.
