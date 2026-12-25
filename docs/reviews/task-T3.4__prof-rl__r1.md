<!-- task:T3.4 | reviewer: prof-rl | verdict: revise | 2026-12-25T01:56:32Z | S-0445 -->
## Evidence checked

**Read in full:** `experiments/ppo/train.py`, `sb3_ref.py`, `crosscheck.py`, `experiments/tests/test_ppo.py` (28 test functions, 31 cases); D-0213 to D-0220, D-0225, D-0146; `docs/review_responses/T3.4-expected.md`; protocol 4.3, 4.7, 4.8, 5.1, 6, 10.10, 12 and the lead-time parts of H4, 8.3 and 8.6; env_spec 6, 7, 10, 14.5 to 14.7; `src/storegym/access.py`; `tests/sim/test_no_peek.py`; the T3.4 ledger notes.

**`./h check`:** every check C0 to C15 passes. No official run exists, so no test world was touched.

**Runs, by `./h run show` and their files:**
- R-20261225-004327-c9bec0: stdout says 31 passed, exit 0, dirty false.
- R-20261225-004403-5fd625 (cited cross-check): exit 0, dirty false, commit 2430423. Its `experiments/ppo` tree is 4d865d2, the same as HEAD's, and nothing it depends on in `src`, `refdp.py`, `refmodel.py` or `uv.lock` differs from HEAD.
- R-20261224-205238-e21ee5 (scratch): same recorded hashes for curves, episodes and diagnostics; a diff of the two `result.json` files shows only `train_seconds`.
- R-20261224-201406-647579 (pilot): seed 902 has Delta_flat 0.0349, so D-0219's rule doubles the budget. D-0219 (20:13:17Z) predates the pilot's start (20:14:06Z).
- R-20261224-203022-bdb987 (stopped): ran 901 s with an empty stdout. The fastest training run in either completed cross-check took over 1,800 s, so no seed can have finished in it. I accept that it is not an attempt.
- R-20261224-204845-41763c: 360 arrays compared, 0 differing, between the pilot's code and the review-fix commit. I also read the diff from c0743eb to HEAD and found no change to a computed number.

**My recomputation from `episodes.jsonl` and the anchors, with jq and awk:**
- All 400 NS values equal the file's. Largest NS is 0.982; none is above 1.
- Means are 0.8024 and 0.7943, difference 0.0081, 90% interval [-0.0048, 0.0211]. This reproduces the claim.
- Robustness: the mean of ratios gives low-D eval seeds (D from 68 to 701) the same weight as the rest. Scoring each seed as a ratio of sums instead gives a difference of 0.0064 with interval [-0.0004, 0.0132], so agreement does not depend on that choice.
- `held_input_days` and `untrained_input_days` are 0 in all 400 episodes. Mean `clip_input_days` is 27.2 and 25.3 of 60.

**Implementation against the library's source.** I compared `gae`, `collect`, `update` and `ActorCritic` with the installed SB3 2.9.2 (`ppo.py`, `on_policy_algorithm.py`, `buffers.py`, `policies.py`): the recursion, the time-limit bootstrap, advantage normalisation, the clipped loss, the value loss, gradient clipping, initialisation gains and Adam's epsilon. I found no difference in algorithm. The callback in `sb3_ref.py` snapshots after update k and before the next rollout moves the normaliser, as it should.

**Leakage, by reading.** The arm sees only the arm view. `sku_rewards` reads the observation, the next observation and r_t, and uses r_t only for the sum check. This answers weakness 1: the split reads nothing the arm may not see. Training episode seeds start at 2^32 and cannot meet the evaluation seeds.

**What I could not do.** I ran no Python and no test of my own. The guard refuses the scratch venv's interpreter that my brief offered, no `pytest` is on the path, and the brief rules out uv in the main checkout. I did not work around it. So I did not run the no-peek test, and the test results above are the registered run's, not mine.

## Findings

- [blocking] **The PPO policy has not been through the no-peek test, and D-0146 makes that a condition of closing T3.4.** D-0146 names "the PPO policy wrapper in T3.4", says the reviewer checks it, and gives as its wrong-if that T3.4 closes without it. `tests/sim/test_no_peek.py` names T3.4 too. At HEAD, `future_perturbed` is used for T2.8's arms, H* and `pto`, but not in `test_ppo.py`. The package, the expected-outcome note and the task evidence do not mention D-0146, and it is not among the known weaknesses. From reading the code I expect it to pass, but expectation is not the test. To clear this: put a `train.Policy` from a trained checkpoint through T2.2's test (`future_perturbed`, `_same_up_to`, with the assertion that the perturbation reaches the simulator), and cite a registered run from main. If `experiments/ppo` does not change, the cross-check need not be rerun.

- [major] **The action decoder is blinded to stock on order, and the record that H4 depends on does not say so.** `Policy.act` passes `held_obs` to `decode`, so the decoder's inventory position counts the pipeline as 0. The level is an order-up-to target, so under a longer lead time the arm orders again each day for stock already on its way, until the simulator's capacity clip stops it. That behaviour comes from a fixed formula, not from anything training taught. H* applies its own formula to the real pipeline (4.10).
  - D-0216 states the choice but does not list the alternative, a decoder that reads the true pipeline.
  - 4.3's hold is written for network inputs. H4, 8.3 and 8.6 explain the lead-time lean by what the policies "cannot have learned", and ask only whether a feature carries stock on order. `describe()` answers that with false and is silent on the decoder.
  - This choice pushes towards H4 being supported in the lead-time family, so it must be made openly. Answer in writing, before attempt 0's hash is recorded at T3.5: why this reading and not the other, what each implies for H4, and add the decoder to `describe()`. If the choice stays, ask protocol-author to name it in 8.6's lead-time sentence.

- [major] **Two departures from the protocol's words need recording there before it is frozen.** I accept both on the evidence for this cross-check, and neither needs a rerun.
  - *Episodes in one process (weakness 2).* 4.7 says every episode "in every kind of run" gets a new process. My ruling is that the defence is enough here: `evaluate` builds a new environment, view and `Policy` for each episode, `train.py` keeps no mutable module state, the greedy action draws no random number, and the tests cover order and an unchanged checkpoint. This covers T3.4's cross-check only. T3.5's pilot and T3.6's dev checkpoints must use the per-episode runner unless 4.7 is amended.
  - *A constructed world (weakness 6).* 4.3 says "on train worlds". One constructed small configuration is a fair test of whether two learners agree, and I do not require T2.6's worlds. The text should say what was done.
  - Both need a decision that names the protocol section, and a request to protocol-author.

- [minor] **"8 flat, 2 rising" understates the drift.** Delta_flat is positive for all 10 single-file seeds and 9 of 10 SB3 seeds, with means 0.0174 (se 0.0027) and 0.0134 (se 0.0037). As a group both are still rising. The check shows agreement at a matched budget on a rising curve, not at a plateau; say so wherever it is cited. T3.5 should expect the same when it sets E.
- [minor] **Say "agree within 0.05", not "identical".** The single file is ahead at 18 of 20 checkpoints. Checkpoints within a seed are correlated, so this is weak evidence, and I found no cause in the code, but it should be reported.
- [minor] **SB3's diagnostics were not kept.** Its 8,000 lines hold only the rollout number, though SB3 logs KL, clip fraction, entropy and explained variance. Final NS is a blunt instrument; these would have compared the learners directly. The single file's mean KL per update rises from about 0.017 at rollout 100 to between 0.045 and 0.058 at rollout 800, which T3.5 should watch.
- [minor] **The clipped stock input loses information.** A bin that is zero on nearly every row and filled on under roughly 1% of them sits at the clip whatever it holds, so one old unit and twenty look alike to the network. That handicaps `ppo` against H*, which reads the bins exactly. Decide whether attempt 0 keeps it before its hash is recorded, without a dev score.
- [minor] **`C_run` was empty at every checkpoint of the cross-check,** so the structural-scale substitution rests on unit tests alone. Add this to weakness 3.
- [minor] **The held set still awaits T2.6's list.** 10.10 asks for C computed from that list; `FIXED_G1` is typed from 4.3. Carry the confirmation as a named duty before G2.
- [minor] **Scratch runs record the main checkout's commit, not the code's.** Commit 3d130d0 on the pilot's record contains no `experiments/ppo`. Only ledger notes tie the pilot to tree 65c6652. The cited runs do not have this problem.
- [minor] **"Written before the runs" needs a qualifier.** The expected-outcome note was written before the runs from main but copied from the scratch run, so it predicts a reproduction, not a result.

## Questions

1. Does a trained `train.Policy` pass T2.2's no-peek test, and in which registered run?
2. Under a lead-time shift, why should the decoder ignore stock on order that the arm is shown and H* uses? What would H4's lead-time result mean under each choice?
3. Was any PPO, from either implementation, trained on `t34-reduced-1` or an earlier version of it before D-0218 and D-0219 were recorded? D-0218 mentions only an anchor probe. List any unregistered training runs, including the code reviewer's 160-rollout runs that D-0225 mentions, and say whether any changed the world, the budget or a hyperparameter.
4. Could this check fail? Would a known fault, such as treating truncation as termination, fall outside the interval at this budget? If that is untested, say that the check's sensitivity is unknown and that the unit tests carry that burden.
5. Will attempt 0 enter T3.5 with the clipped `on_hand/capacity` bins, and on what reasoning?

## Verdict

revise. The central result holds up. I recomputed the agreement from the raw episodes, it survives a different way of averaging, the update matches SB3's source, and the seeds, budget rule and interval were fixed before the runs. I found no sign of leakage or an exploit. I cannot pass it because D-0146 requires a no-peek test of this policy before the task closes, and there is none. My verdict becomes pass when that test exists with a registered passing run, the two major findings are answered in writing with their decisions, and the questions are answered. If `experiments/ppo` changes only in `describe()`, the cross-check stands; if the decoder changes, show that it computes the same actions whenever the pipeline is empty, as it is throughout this check.
