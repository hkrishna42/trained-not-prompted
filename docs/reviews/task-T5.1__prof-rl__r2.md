<!-- task:T5.1 | reviewer: prof-rl | verdict: revise | 2026-12-24T22:35:10Z | S-0445 -->
## Evidence checked
- **Read in full:** the package, my round 1 report, `docs/review_responses/T5.1-round1.md`, the memo (889 lines), D-0228, D-0230, D-0233, D-0234, and `experiments/sft/{grpo,slice_bias,naive,is_check,memo_tables}.py`. `git diff --stat dbbf97c HEAD -- experiments/sft` is empty, so the code on main is the code that ran.
- **Record:**
  - `./h check`: 16 PASS.
  - `./h run list` filtered on sft: 19 runs, all named in the memo or the response. None hidden.
  - `./h run list --kind official`: empty, so no test world was touched.
  - The five smoke runs in force and the analysis run record `worktree.dirty` false, at 3f3c702 or dbbf97c as the package says.
- **Appendix A:** the memo's verbatim block, extracted with awk and diffed with results/R-20261224-213737-74aac7/tables/t51_memo.md, is identical.
- **Slice statistics recomputed.** From the `rows` of results/R-20261224-212457-1f5a54/result.json, with my own awk bootstrap (4,000 resamples of the 10 seeds, a different random stream):
  - A.2's over-ordering rows reproduce. For example, T14 raw ×2 is +0.322 [+0.139, +0.615] and T14 tail_naive ×2 is -0.001 [-0.167, +0.193].
  - I ran the same statistic for the two policies the memo leaves out (blocking 2). Those figures are an exploratory reviewer check, not a registered run.
- **GRPO smokes:** `checks`, `anchors`, `groups` and `config` of R-20261224-212514-1e6569 and R-20261224-213120-f268dc. `git diff 3f3c702 dbbf97c -- experiments/sft/grpo.py`.
- **TRL 1.20.0 source in the author's environment:**
  - grpo_trainer.py: the rollout_func branch of `_generate`, the mask padding, the None-reward path, and the correction and dapo normaliser in `_compute_loss`.
  - vllm_generation.py: `_init_vllm`, `sync_weights`, `generate`.
  - grpo_config.py: `vllm_max_model_length`.
- **Ledger order:** events 1808 (lead's note, 21:19:38Z), 1811 (author's expected outcome and rule, 21:21:21Z), 1815 (end of the slice run).
- **D-0234's power arithmetic** redone by hand: 0.97 at a deviation of 0 and 0.82 at 5% are right, given its assumed standard error.
- **Not done:** I re-executed no script. My brief allowed a scratch copy, but the guard refuses board members `mkdir` and the export, and I did not look for a way round it. I did not run pytest; round 1 found no test covering experiments/sft. Nothing about vLLM could be executed, because it is not installed in that environment.

## Findings
- [blocking] **The memo says a check passes that was removed because it failed.**
  - Section 10.1 lists what `grpo.py` checks and "exits non-zero unless all its checks pass". The list includes "an all-invalid episode scores below naive".
  - That check is not in the `checks` of either GRPO run. dbbf97c deleted `all_invalid_scores_below_naive`.
  - The measured value is the opposite: R_all_invalid is +0.080, +0.586 and -0.807 on seeds 0, 1 and 2.
  - Section 10.2 repeats "an all-invalid episode scores below naive" as something the smokes show, with no horizon. Sections 5.3 and A.4, the response and the package state it correctly, so I read this as stale text, not concealment.
  - It still has to go. The memo is to be frozen with the arm, and "invalid output cannot score well" is a question lab-finetune requires it to settle.
  - To resolve: correct 10.1, and limit 10.2 to `slice_bias` at 14 and 28 days on one store.
- [blocking] **The naive tail appears to favour under-ordering at S2's horizon, the memo does not report it, and D-0234's gate cannot see it.**
  - A.2's deviation table and D-0234 cover only over ×2 and over ×3. The same run holds `under x0.5` and the all-invalid policy. The same statistic gives:

    | tail_naive | T14 | T28 |
    |---|---|---|
    | under x0.5 | +28% [-68%, +128%] | +52% [+12%, +93%] |
    | all invalid | -16% [-135%, +92%] | +30% [-19%, +76%] |

  - For under x0.5 at 28 days the interval excludes 0. On the raw 28-day slice it does not (-12% [-80%, +71%]).
  - **In absolute terms it is smaller.** Under-ordering's advantage over canonical is 0.29 of naive's at 28 days, against 0.19 at 180 days. The difference is +0.10 [+0.02, +0.17].
  - **Caveats:** one synthetic store, 10 seeds, and a comparison I chose after seeing the data. It is a warning, not a finding about real worlds.
  - It matters because this is the mirror image of round 1's B2. Section 5.1 reports only that the over-ordering intervals include 0 and that the ranking holds. The test that releases the training money would pass a slice that rewards running stock down.
  - To resolve:
    - report these rows in the memo;
    - supersede D-0234 with a test that also covers under-ordering, with a margin suited to a small gap (for example an absolute one, in units of naive's gap to canonical) and a fixed consequence;
    - in the same run, check that the all-invalid policy scores below naive on the real instances. Section 10.3 does not ask for that now.
- [major] **"The rule fixed before this run" was written after its answer was known.**
  - The lead's note (event 1808) says that with the divisor removed, 14 and 28 days with the naive tail "are both within noise of 180 days". The author's rule (event 1811) came 1 min 43 s later. It asks whether those intervals include 0, on the same store and the same seeds, in a deterministic script.
  - Memo 5.1, A.2, D-0233 and the response present the rule as pre-stated. The response mentions the lead's figures but does not say they came first.
  - The response also says the result "came out as expected". The note predicted `tail_rule` below 0 at both horizons; at 14 days it came out at +19% and +27%, with intervals above 0.
  - D-0234 limits the harm. Say plainly that the 14-day choice was made with the result in view, and drop the pre-registration wording.
- [major] **With sleep mode on, TRL re-pushes the weights on every daily call, not once per step.**
  - The design sets `vllm_enable_sleep_mode=True` and calls `trainer.vllm_generation.generate` once per simulated day. In 1.20.0 `generate` ends with `sleep(level=2)`, which discards the weights. The next call therefore runs `sync_weights()` again: LoRA merge, full weight push, prefix-cache reset.
  - That is 14 pushes per group in S1 and 28 in S2. Section 3.3's "once per global step" is wrong for this configuration. My own round 1 minor said the same and was incomplete; I correct it here.
  - The replies stay correct. The cost is in neither A.5 nor section 9's uncounted list.
  - To resolve: correct the text, and either keep vLLM awake for the whole rollout or have T5.2 time the sync.
- [major] **How a configuration runs from start to finish is not specified.**
  - `num_generations` = G × T is 112 in S1 and 224 in S2, and the output budget changes from 640 to 768. Both are set once per trainer, so S1 to S2 needs a second trainer. The memo does not say whether the adapter, the Adam moments and the learning-rate schedule carry over.
  - One configuration is estimated at 79.8 GPU-hours and a rental lasts at most 12, so it spans about 8 rentals. A.5 counts their setup time, but nothing describes a resume or a check that a resumed run matches an uninterrupted one.
- [major] **The affordable plan is one configuration, and the memo should say so.**
  - 1.6 configurations fit at the output budget. C2 would stop part-way, and no rule says whether a partly trained configuration can be selected.
  - The dev money reserved (17.1 USD, 20 episodes) is for 8 configurations. By A.5's figures, releasing all of it still does not pay for a second one.
  - In the expected case the result is one seed at one untuned learning rate, and the selection rule and the winner's guard never operate. Fix the rule for a partial configuration, and state this in section 8 and in D-0230, which Hari has to decide.
- [minor] `vllm_max_model_length` is not set. TRL then infers the context from the model config (262,144 tokens), while A.5's 3.7 GB cache holds about 25,000. I could not test whether vLLM 0.35.0 refuses to start. Set it per stage, and at evaluation.
- [minor] T5.2's `rollout_func` must unwrap `generate`'s logprobs, which are nested one level deeper than the smoke's. TRL does this itself only on its built-in path.
- [minor] D-0234 tests windows from day 0 only, while training slices use drawn offsets. State that limit, or draw the offsets.
- [minor] Section 4.3 compares the proxy spread (0.212 at 14 days) with the gaps of over ×2 and naive. The gaps of under x0.5 (0.116) and all-invalid (0.069) are smaller than the spread. Quote them too.
- **Resolved from round 1:**
  - B1, as far as a CPU can show. The mask reaches the trainer and the logprobs agree (3.0e-05 on Qwen3-0.6B). D-0228 makes the vLLM check a condition.
  - B2 as I stated it, for over-ordering. The bias was measured and a tail adopted.
  - The tripwire, the non-degenerate advantage test, exact zeros for zero-signal groups, the policy-independent divisor, memory for every stage, the notes sensitivity, and the env_spec route.
- **On moving the all-invalid check:** measuring it at the design horizons is legitimate, and the package disclosed it. Only sections 10.1 and 10.2 are wrong.
- **On the brief:** it pointed to the package and hinted at no verdict.

## Questions
1. What are the 14- and 28-day deviations for under x0.5 and the all-invalid policy, from your own code? What margin and consequence will the superseding test use for under-ordering?
2. Does vLLM stay awake across a rollout's T calls? If not, what does T5.2 measure for the repeated sync, and where does it enter A.5?
3. What carries over from S1 to S2 and across rentals (adapter, Adam moments, schedule, random state), and which check shows that a resumed run is the same run?
4. If the money ends part-way through C2, is C2 eligible for selection? If only C1 completes, what will the paper say about tuning?

## Verdict
revise. Every item in the acceptance text is present, the record is clean, and most of round 1 is answered with real evidence, including both blocking items as I put them then. Two things stop me signing. The memo lists as passing a check that was removed after it failed, and whose measured value is the opposite. And the run that justifies the naive tail also shows, in rows the memo does not report, a lean toward under-ordering at 28 days that the test gating the training money is not built to detect. Neither needs a GPU. I would pass once sections 10.1 and 10.2 are corrected, the under-ordering rows are reported, D-0234 is superseded by a test that covers both directions, and the four majors are answered in writing.
