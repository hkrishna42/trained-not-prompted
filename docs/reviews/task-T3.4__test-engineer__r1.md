<!-- task:T3.4 | reviewer: test-engineer | verdict: revise | 2026-12-25T02:17:18Z | S-0445 -->
## Evidence checked

I worked on scratch copies of HEAD c037af7 (`git archive`), never in the repository. `HEAD:experiments/ppo` is 4d865d2 and `HEAD:src` is 8493afb, the same trees as commit 2430423, which the cited cross-check ran at. `test_ppo.py` is the same blob (1bb19f0) as at 8a06cf5, the commit of the cited test run. Python was the author's locked scratch venv, one process at a time. My scratch runs are review checks, not registered runs, so nothing below may be cited as a result.

**Commands and output**
- `pytest -q experiments/tests/test_ppo.py` on the copy: 31 passed. Imports resolve to the copy.
- `./h check`: 16 PASS, no FAIL.
- The cited run R-20261225-004403-5fd625, read with `jq`, `awk` and `diff` only:
  - all 400 episode NS values equal (profit - naive) / (oracle - naive) from the recorded anchors (largest difference 0);
  - the 20 per-seed final NS, the difference 0.00814605, the standard error 0.00744816 and df 17.4252 recompute;
  - 20 curve points per seed; `held_input_days` and `untrained_input_days` are 0 in both arms;
  - curves, episodes and diagnostics are identical to R-20261224-205238-e21ee5.
- Partial reproduction from the scratch copy: seeds 300 (single file) and 310 (SB3), 80 rollouts, scored by `crosscheck.evaluate` on all 20 eval seeds. The curve points at 81,920 and 163,840 store-days equal `curves.csv` to every printed digit: 0.3100007420135946 and 0.5609402600539248; 0.45434552872370026 and 0.4271216108081396. The three anchors I printed (5000, 5010, 5019) match too. I did not repeat the full check.

**Testing the tests.** I made 49 breaks, one at a time, in `train.py`, `sb3_ref.py` or `crosscheck.py`. `test_ppo.py` caught 23 and missed 26. For 48 of them I ran 30 of the 31 tests, leaving out the SIGTERM test. I ran the SIGTERM test alone against the 49th.

Caught (23):
- no hold in `substitute`; the training normaliser fed raw values;
- the checkpoint's normaliser changed in place at evaluation;
- `features()` ignoring which outputs are held;
- the C_run term dropped; the C_run input clipped; C_run inputs counted in the clip field; the shelf_life scale wrong;
- the final C_run in every single-file checkpoint;
- the clip count one-sided; `input_days` ignoring positions; the evaluator counting on the held observation;
- `Encoder` accepting a clip of 11; CLIP = 12;
- sampling instead of the mode;
- no truncation bootstrap; GAE without lambda; the policy loss sign; the order head missing from the log-prob; episode starts one step late;
- the Welch interval at 80%; delta at 0.10;
- no SIGTERM handler.

Missed (26): listed under the findings.

**Is the code right where the tests are blind? On every path I checked, yes.** I wrote 14 gap checks in scratch. All 14 pass on HEAD, and each of the 26 missed breaks turns at least one of them red, so none of the 26 is an equivalent change. They are at `/private/tmp/claude-501/s/266707906230/scratchpad/test-engineer-T3.4-review/extra/test_gaps.py`, with the break driver `mutate.py` one level up. The author may use them. Two results matter for the claim itself:
- With the same weights, the same rollout and one minibatch per epoch, ten epochs of `train.update` and of SB3's own `PPO.train()` end on the same weights: largest difference 6e-8, against a largest movement of 0.029. Surrogate clipping, the entropy term and gradient-norm clipping were all active.
- Rewards from `SkuVec.step` equal each SKU's own terms in the simulator's episode record, not only their sum.

**A guard refusal.** The guard blocked one inline Python script of mine because it named `results/`. I did not rerun it in another form. I read the run files with `jq`, `awk`, `cat` and `diff`, so I checked the Welch difference, standard error and df from the per-seed values, but took the t quantile from the run.

prof-rl's report was on file before mine. I saw its file name, and the titles of D-0262 and D-0263, in listings. I opened none of them.

## Findings

I found no fault in `train.py`, `sb3_ref.py` or `crosscheck.py`. Every finding is about tests. Adding tests leaves `experiments/ppo` unchanged, so B1 to B6 and M1 to M3 need no rerun of the cross-check.

Protocol 10.10's row for T3.4 lists the unit tests this task owes. A test exists for each item. Six of them stay green when the thing they are named for is broken.

- [blocking] **B1. The clip's bound is not tested.** 10.10 and 4.3 ask for "a test of the bound". `test_every_normaliser_clips_at_no_more_than_10` checks the constant, the constructor's refusal and the stored number, never an input. All 30 tests pass when `normalise()` does not clip at all, when `clipped()` clips at 100, and when training inputs are unclipped. The cited run clips on about 27 and 25 of 60 days, so this path is in use. Needed: a check on the values that reach the network, at evaluation and in training, with an input that would exceed 10 unclipped.
- [blocking] **B2. The test for a feature built from `pipeline` and an unheld field does not use the path that matters.** It calls `features(obs, specs, fixed, held)`. Evaluation calls `encode`, which calls `features(obs, specs)` and holds in `substitute`. With `encode` changed to run the feature map on the held observation, all 30 tests pass. Needed: the same assertion on `encode`'s network input.
- [blocking] **B3. The four counts are not shown to be days.** In the constructed episode no counted input moves on both SKUs on one day. Counting SKU-days instead of days in `held_input_days`, `untrained_input_days` or `clip_input_days` passes in all three cases. A store field such as `pricing_regime` moves on every position at once, so in S8 that fault would multiply the count by N and defeat 4.3's S8 check. Needed: a day on which both SKUs move, for each count.
- [blocking] **B4. "No evaluation updates the normaliser" is tested only on the caller's object.** A `Policy` that updates a running mean and variance in its own copy, day by day, passes everything, in both implementations. The order test misses it too, because each episode builds a new `Policy`. Needed: the policy's own checkpoint compared before and after an episode, for both implementations.
- [blocking] **B5. "A checkpoint uses C_run up to that checkpoint" is tested for the single file only, and for C_run only.** Three breaks pass: the final C_run in every SB3 checkpoint, and the final normaliser in every checkpoint of either implementation. 4.3 says the evaluator "uses the normaliser as it stands at k". SB3 checkpoints taken before the update instead of after it also pass. Needed: C_run, the normaliser and the weights at k, for both.
- [blocking] **B6. The structural scale is not tested where it enters the network.** The C_run test passes a hand-made scale to `substitute`, and another test checks `scales()`. Nothing checks that `encode` joins them: with every scale replaced by 1 there, all tests pass. Needed: one C_run input whose scale is not 1, moved through `encode`.
- [major] **M1. The shared adapter has almost no tests, and the cross-check cannot see it.** The package's weakness 3 says only unit tests cover the shared parts. These breaks pass: the bootstrap value taken from the next episode's first observation; each SKU given its neighbour's reward; holding cost charged to the neighbour; every SKU given an equal share of r_t; the reward scale dropped; actions sent to the wrong SKUs; training drawing its episode seeds from 5000 to 5019, the evaluation seeds. The reward test checks only the sum, which a wrong split keeps. The seed break matters most for integrity, since only a comment guards the separation of training and evaluation episodes.
- [major] **M2. "The policy reads stock on order nowhere" (D-0214, D-0216) is not tested.** The decoder can read the true pipeline at evaluation and everything passes. So can a feature that reads `pipeline` without declaring it. The held set and the record `stock_on_order_read_by_an_unheld_input` rest on the hand-written `sources`, and 8.3, 8.6 and H4 read that record later. On HEAD the declared sources match the fields read. Needed: the same action with the pipeline full and emptied, and declared sources checked against the fields read.
- [major] **M3. Three learner terms and the naive anchor have no test.** Removing surrogate clipping, reversing the entropy sign or removing gradient-norm clipping passes. I did not run these through the cross-check, so I do not know whether it would catch the first and third. It cannot catch the entropy sign, because attempt 0 has `ent_coef` 0, and a T3.6 attempt that turns entropy on would meet untested code. `naive_profit` priced one level below list also passes, though it sets the NS scale. Needed: a one-update comparison with SB3, and `naive_profit` against the runner's `naive` arm.
- [minor] **m1. What "agree" allows.** The interval's half-width is about 0.013, so a true learner difference up to about 0.037 NS could still have passed. That is the pre-registered rule working as designed. The one-update equality is the sharper evidence for the update step, and is worth citing from a registered run once it is a test.
- [minor] **m2. The cross-check never exercised the substitution.** C_run was empty at all 400 checkpoints and no held input moved. Weakness 3 should say so: the hold, C_run and the substitution rest on unit tests alone, which is why B2, B5 and B6 matter.
- [minor] **m3. The package does not list the stopped run R-20261224-203022-bdb987.** The ledger explains it fully: stopped after 15 minutes, no output, not counted as an attempt. A reader of the package alone sees "attempts 1" with no mention of it.

## Questions

1. 10.10 asks for C "computed from T2.6's list". T2.6 is still `todo`, and `FIXED_G1` is written by hand under D-0214. Which task's acceptance will hold the comparison of `FIXED_G1` with that list, and does it come before T3.5 records attempt 0's hash?
2. The runner takes `act.train_seed` from the arm file, and a checkpoint does not store its seed. What would catch an arm file that names the wrong seed?

I leave to prof-rl whether one constructed world meets 4.3's "on train worlds", and whether 4.7's process rule covers checkpoint evaluation.

## Verdict

**revise.** The code passed every check I made, the cited cross-check recomputes from its own files, and its first two curve points for one seed of each implementation reproduce exactly. But this task owes tests that would fail if the code were wrong, and for six of 10.10's listed tests that is not yet so.

I would pass it when:
- B1 to B6 each have a test in `test_ppo.py` that passes on HEAD and goes red on the break named above;
- M1 to M3 are answered, by tests or in writing with evidence;
- a registered run from main shows the new test file passing.

If `experiments/ppo` changes in answering this or another review, the author must also show that the change moves no number, or 4.3's rerun rule applies.
