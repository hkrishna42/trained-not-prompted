<!-- task:T3.4 | reviewer: prof-rl | verdict: pass | 2026-12-25T02:55:00Z | S-0445 -->
## Evidence checked

**Read in full this round:** `experiments/ppo/train.py`, `sb3_ref.py`, `experiments/tests/test_ppo.py`, `experiments/tests/breaks_t34.py`, `tests/sim/test_no_peek.py`, `experiments/tests/conftest.py`; `crosscheck.py` up to the start of `main()`; `docs/review_responses/T3.4-round1.md` and `T3.4-expected.md`; D-0146, D-0225, D-0258, D-0259, D-0262, D-0263, D-0266, D-0267, D-0269; protocol H4, 4.3 (hold and cross-check), 4.7, 8.3, 8.6, 12; the ledger notes on T3.4, including the lead's list of unregistered trainings (seq 2097). I did not open the other reviewer's round 2 report.

**`./h check`:** C0 to C15 pass. `./h run list --kind official` is empty: no arm has touched a test world.

**Code identity, by `git rev-parse` and `git diff`:**
- `experiments/ppo` is tree 3a0a137 at caaddc9, HEAD and b850a53, and 4d865d2 at the cross-check's commit 2430423. `src`, `refdp.py` and `refmodel.py` are the same at 2430423 and caaddc9.
- I read the whole diff 4d865d2 to 3a0a137. It changes what the decoder is given (two call sites), SB3's logged diagnostics, a `train_seed` field, `describe()` and texts. `crosscheck.py` is unchanged.
- The whole `experiments` tree is bc66871 at b850a53 and at caaddc9, so the break run tested exactly the code and tests now on main.

**Runs, by `./h run show` and their files:**
- R-20261225-025112-13a4f7: commit caaddc9, dirty false, exit 0, 41 passed.
- R-20261225-022917-fb6bd5: base 41 passed; I listed `breaks.json` and all 49 entries are `caught` with pytest exit 1; none is an error or a timeout.
- R-20261225-020034-668736: the peeking copy fails in `_same_up_to` with `action 0`, `observation 1` and `info 1`. This is the no-peek assertion, not an unrelated crash.
- R-20261225-022635-a42558: 360 arrays, 0 differing. I read `equiv2.py`: weights, normaliser, C_run, held row, profits and counts, 20 checkpoints of each implementation.
- R-20261225-004403-5fd625: metrics reread. In `episodes.jsonl`, 400 episodes, largest NS 0.982 (single) and 0.975 (SB3), `held_input_days` and `untrained_input_days` 0 throughout. My full recomputation of the interval is in round 1, and the files are unchanged since (C4).

**What I could not do.** I ran no test. The guard refused both the `mkdir` for my scratch folder and the brief's own `git archive ... | tar -x` command. I did not look for another route. The test, break, peek and equivalence results above are the registered runs', not mine. The role's instruction to run the no-peek test myself is therefore not met in either round.

## Findings

**Round 1's blocking finding is closed.** `test_future_demand_parameters_do_not_reach_the_past` puts a trained `train.Policy` through T2.2's own `future_perturbed` and `_same_up_to`, over `K.worlds()`, and asserts that the perturbation reaches the simulator. `pinned()` changes observation shapes only. It passes from main and a peeking copy fails. D-0146 is met for this task.

**Round 1's decoder finding is closed in the code.** D-0258 lists both options and picks the one that does not build re-ordering into the arm. The cross-check stands, and for a stronger reason than the 20-rollout comparison: `decode` reads five fields, `held_obs` changes only one of them (`pipeline`), and that field is 0 at every observation when lead times are 1, which `Encoder.observe` enforces on every training batch. The decoder's input is therefore the same under both rules at all 800 rollouts, not only the first 20.

**Ruling on weakness 1 (the two departures).** I accept that the 4.7 and 4.3 sentences go into the first amendment after the G1 signature instead of before it. Both concern a finished check that produces no paper score, D-0262 confines them to T3.4, and an edit now would void the board's passes. The acceptance rests on the conditions in the next finding.

- [major] **The protocol amendment for the decoder is incomplete and nothing binds it.** For the lead. It does not concern T3.4's code, and I do not hold T3.4 for it, but I want the written answer before any trained arm is scored (T3.5's pilot), and I will check it at G3.
  - *8.3 is missing from the drafts.* It says the trained policies hold `pipeline`, "so for them the lead-time shift shows only through its consequences", and fixes a label for the paper: "visible at day 0 to the heuristic; to the trained policies only through its consequences". Since D-0258 the arm's decoder reads `pipeline` directly, so that label is false for the arm. D-0266 itself says 8.3 reads this record. The five draft sentences cover 4.3, H4, 8.6 and 4.7 only.
  - *The lead's list is shorter than the drafts.* Item 14 (ledger seq 2043) names 4.3 and 8.6, not H4.
  - *No decision ties it to a task.* D-0259 does this for class H*: it stops the pilot until the amendment is in, and has Hari told before he signs. Items 14 and 15 exist only in a note, and D-0269's conditions on T3.5 do not include them.
  - *Section 12 applies.* H4 is confirmatory, so this amendment needs prof-stats' review, mine, and Hari's approval. Hari should be told of it with the G1 request, as for H*.
- [minor] **The size and sign of the decoder change under a lead-time shift are unmeasured.** D-0258 says the old rule supports H4 "by construction". Over-ordering to capacity and under-ordering from a target fitted at lead time 1 are both costly, and nobody has shown which costs more. The reason for D-0258 is that the new rule measures the inventory position correctly. The paper should not say that it makes the lean smaller.
- [minor] **`describe()['action_decoder']` is typed text, not read from the code.** If a T3.6 attempt changes the decoder, the record that H4, 8.3 and 8.6 rely on can go stale while its test still passes. T3.6's freeze record should cite the behavioural test (`test_the_network_does_not_read_stock_on_order_and_the_decoder_does`) run on the frozen configuration.
- [minor] **D-0225's record omits that scores existed.** The lead's unregistered `mode.py` had printed mean profits for the raw and the executed mode at 20:41 UTC, eight minutes before D-0225 chose the raw mode. The note at seq 2097 says the author was told only how often the actions differ, and that neither mode was better throughout. I accept that, and both learners use the same mode, so the cross-check is unaffected. T3.5's record of attempt 0 should cite that note beside D-0225.
- [minor] **The cross-check's sensitivity is still unknown.** The answer to question 4 is honest. `test_one_update_equals_sb3s_own_update` is good evidence for the losses, the clips and the optimiser step, but it uses one minibatch, so it does not cover minibatching. Wherever the check is cited, say: agreement within 0.05 at a matched budget on curves still rising as a group, sensitivity to a planted fault untested.

The brief and package did not hint at a verdict. The package names the weaknesses and leaves the ruling on the first to me.

## Questions

Round 1's five questions are answered: 1 by the no-peek test and its runs; 2 by D-0258; 3 by the author's list and the lead's note at seq 2097; 4 as untested, stated plainly; 5 by D-0263, whose handicap falls against `ppo`.

For the lead, to be answered in writing before T3.5 scores any trained policy:

1. Which decision makes the amendment (4.3, 4.7, H4, 8.3, 8.6) a precondition of T3.5's first score, and does the G1 request to Hari name it?
2. What will 8.3's visibility label say, now that the trained arm's decoder reads `pipeline`?

## Verdict

pass. The acceptance text is met: a shared per-SKU policy with bounded actions, returns and advantages tested on toy problems with known values, and agreement with SB3 under the rule 4.3 fixed in advance. My round 1 conditions were a no-peek test with a registered passing run, written answers with decisions on the two major findings, and answers to the questions; all are met on the evidence I opened. The code change since the cross-check cannot alter its numbers. This pass covers T3.4 only. It is not a claim that either learner has converged, that the check would catch a given fault, or that the protocol text is ready: the amendment above is owed before T3.5 scores a trained policy, together with D-0269's two conditions before attempt 0's hash.
