<!-- task:T5.1 | reviewer: prof-rl | verdict: revise | 2026-12-24T09:43:38Z | S-0001 -->
## Evidence checked
- Acceptance: `./h task show T5.1` (status review, submitted 2026-12-24T09:30:59Z). Memo docs/T5.1_finetune_design.md (702 lines). Scripts experiments/sft/{obs_budget,grpo,memo_tables}.py at merge 1960bc9. Decisions D-0196, D-0197, D-0198, D-0204. Protocol H5, 4.1 (audit item 3), 4.5, 4.6, 5.3, 5.4, 9.2 to 9.6. env_spec 7, 8, 9, 10, 13, 14.2, 14.5, 14.6, 14.7. lab-finetune SKILL.md. PLAN.md 9 and 11. harness/policy.json.
- `git diff --stat be73a69 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`: empty, so the memo is against the current protocol and spec.
- `./h check`: 16 PASS, no FAIL.
- `./h run list | grep sft`: exactly five runs, all named in the memo, so no hidden attempt. `./h run show` on each: the recorded `commit` is the main checkout's (Q-026). Each result.json's `worktree.commit` resolves in git: 2899083, f0b7e51, 7d28615, 1f8d45b. Code provenance: `git diff --stat 7d28615 1960bc9 -- experiments/sft/` changes one line of grpo.py. `git diff --stat 1f8d45b 1960bc9 -- experiments/sft/` and the obs_budget diff from 2899083 are empty. `git diff f0b7e51 7d28615` is the per-step logprob gather and nothing else.
- The Appendix against the run: `awk` extract of the memo's BEGIN/END block, diffed with results/R-20261224-092840-288ad9/tables/t51_memo.md: IDENTICAL.
- Run outputs read directly:
  - results/R-20261224-085055-b69a66/result.json (0.6B). log_history step 1: reward_std 6.37e-08, grad_norm 5.83e-08, frac_reward_zero_std 0.0, completions/clipped_ratio 1.0. Step 2: clipped_ratio 0.875. Groups: seed 0 has all R equal; seed 1 has R = -0.997, -0.997, -0.531, -0.997.
  - results/R-20261224-083200-edebb8/result.json (tiny). Both groups have all R equal. Steps 1 and 2: grad_norm 1.23e-09 and 1.46e-09, reward_std 1.25e-07 and 1.87e-07, frac_reward_zero_std 0.0. lora_max_abs_change 2.5e-07.
  - The failed run's stdout.log: SFT_MAXTOK=256 with the default N=2, T=3. The successful retry used N=1, T=2, MAXTOK=128.
- The TRL 1.20.0 source in the author's scratch env, read only:
  - grpo_trainer.py: the rollout_func branch of `_generate` (lines 2442-2460); the grouping by `rewards.view(-1, num_generations)` (2981); `is_std_zero = torch.isclose(...)` (3004); `old_per_token_logps = None` when steps are aligned (2908-2921); the IS ratio (3247-3261); the RepeatSampler (1460); the rollout_func docstring (268-275); the filtered-sampling warning (1283-1293).
  - grpo_config.py lines 333-344 (IS correction and the candidate set) and 977 (default mode `sequence_mask`).
  - generation/vllm_generation.py line 437 (`logprobs_mode="processed_logprobs"`).
- Fetched: Qwen3-4B-Instruct-2507 config.json (36 layers, 32/8 heads, head_dim 128, hidden 2560, intermediate 9728, 262,144: matches). Qwen3.5-4B config.json (32 layers, 8 of them full attention, 16/4 heads of 256: matches the memo_tables constants). TRL v1.20.0 grpo_trainer docs (the rollout_func text, and `vllm_gpu_memory_utilization` default 0.3). I fetched the NVIDIA Ada whitepaper but could not render the PDF here, so I did not verify H1's figures or page numbers.
- I recomputed by hand the LoRA count (33,030,144), the KV bytes per token, the attention constant and the evaluation-episode prefill and decode from A.4's printed inputs. They agree.
- Not run: pytest. No test covers experiments/sft (`grep -rl experiments.sft tests/`: none). The scripts need the scratch env, and the brief forbids uv in the main checkout.

## Findings
- [blocking] **The vLLM importance-sampling correction is biased on the path the memo chose, with the sampling it chose.**
  - Memo section 4 says that top-p 0.8 and top-k 20 are fine because "0.35.0 qualifies" for the candidate-set normalisation. That holds only for TRL's built-in generation.
  - In the rollout_func branch of `_generate`, TRL 1.20.0 hard-sets `sampling_mask = None` (grpo_trainer.py 2460). The rollout_func contract has no slot to return the mask (docstring 268-275).
  - So the trainer recomputes logprobs over the full vocabulary. TRL's vLLM, meanwhile, returns `processed_logprobs`, renormalised over the top-k/top-p set (vllm_generation.py 437). TRL's own config docstring says that in this case "the IS ratios are biased" (grpo_config.py 337-340), and the trainer logs a warning saying so (1288-1293).
  - The default `vllm_importance_sampling_mode` is `sequence_mask` (config 977). It sums a per-token log-ratio that is never positive over replies of hundreds of tokens, then masks sequences outside [C_min, C_max]. That can mask most rows and stall training: the same mechanism TRL turns into a hard error for structured outputs (1276, "#7954").
  - The CPU smoke could not see this. It sampled at temperature 1 with no truncation, through HF generate.
  - To resolve, record a decision for one of:
    - (a) train and evaluate both sft arms with untruncated sampling (top_k 0, top_p 1, at a stated temperature), keeping trained = evaluated and sft-base on the same settings;
    - (b) turn the correction off and state the bias;
    - (c) show a supported way to pass the candidate set from rollout_func.
  - Then add a CPU test that the trainer's recomputed logprobs match the sampler's under the chosen settings.
- [blocking] **The short-horizon reward under-charges overstock, so it invites a predictable exploit that does not transfer to 180 days.**
  - env_spec 7: end stock is worth v_T x c (v_T = 1); orders still in the pipeline are "neither paid for nor counted"; and a unit that would spoil after day T-1 is still valued at cost (L12).
  - The memo trains on 14- and 28-day windows and itself says shelf lives run "up to three weeks" (section 6). On S1, a unit ordered early in the window of a SKU with a shelf life above about 14 days can never be written off inside the episode. Its overage cost is holding (r c / 365 per day) plus the order fee, where at 180 days it is the write-off.
  - The policy cannot condition on the days remaining, because the observation has only weekday and day_of_year (env_spec 10, 14.2). It will therefore learn a uniform bias toward stock levels that pay on short windows.
  - The slice's oracle knows the horizon (protocol 4.5) and benefits from the same valuation, so NS does not cancel the bias.
  - Section 6 lists "horizon overfitting" only as something to detect afterwards. Section 5 and D-0198 say nothing of this mechanism.
  - To resolve:
    - measure it on CPU now (for example, a scripted over-ordering policy against the canonical reply, at T = 14 and 28 against 180, on the timing world);
    - adopt a mitigation in the instance builder, which leaves the frozen simulator alone. Examples: a scored tail under a fixed no-order rule, longer than the longest shelf life plus lead time; or horizons no shorter than that. Or justify having none, with the measurement;
    - record the outcome in a decision that supersedes D-0198.
- [major] **The exploit tripwire contradicts the frozen protocol.**
  - Section 6 stops the run on "any training NS above 1, meaning above the oracle".
  - Protocol 4.5 and 5.4 say the oracle "is a reference policy, not a bound" and that "NS above 1 is possible without any bug". Even an exactly solved oracle is optimal in expectation, not on one demand path, and a CRN group plays one path. The tripwire would fire on luck.
  - The protocol's bug signal is NS_h > 1, against the hindsight bound. The pool builder would need hindsight on every instance; the memo computes only naive and the oracle.
- [major] **The advantage contract rests on thinner evidence than the memo and D-0197 state.**
  - In R-20261224-083200-edebb8 both groups had identical R, so the "1.8e-07 advantage error" that D-0197's Why cites compared TRL's advantages with zeros. It could not fail on a mis-grouping within a step. The only non-trivial check is one group of 8 rows in R-20261224-085055-b69a66, with one distinct episode and T = 2.
  - TRL 1.20.0's own rollout_func docstring and documentation page say the function "receives the raw per-process prompt slice with no duplication; it is responsible for returning the correct number of completions per prompt". The design relies on the opposite: RepeatSampler (1460) repeats each row num_generations times, and the smoke's assertion confirms it happens.
  - The memo quotes that docstring selectively and does not flag the contradiction. Yet a release that brings the code in line with its documentation would break the design.
  - To resolve:
    - add a CPU test with injected, all-distinct per-episode rewards (G >= 4, T >= 3, more than one step);
    - record the doc and source contradiction in D-0197's wrong-if.
- [major] **Zero-signal groups are not zero-gradient, and TRL's own zero-std metric misses them.**
  - With all R identical, float32 means gave reward_std 1.2e-07 to 1.9e-07 (tiny) and 6.4e-08 (0.6B, step 1). TRL logged frac_reward_zero_std 0.0 for every one of those groups, because `torch.isclose` uses an absolute tolerance of 1e-8 (3004).
  - grad_norm was non-zero in both runs, and LoRA moved 2.5e-07 in the tiny run with no signal at all. Adam turns such gradients into steps and pollutes its moment estimates.
  - With one group per optimizer step, and early pools likely full of all-invalid groups, those steps are noise. Section 6's monitoring, as written, relies on TRL's metric.
  - To resolve: in rollout, detect ptp(R) == 0 in float64 and skip the step or zero the advantages exactly, and keep your own counter.
- [major] **Reward scale across instances.**
  - `scale_rewards="none"`, together with D allowed down to 1% of naive revenue, lets per-group advantage magnitudes differ by large factors. With one instance per optimizer step, small-D instances dominate the updates.
  - The f margin ("one NS unit") is a profit margin of D, which is tiny on small-D instances.
  - A.2's evidence uses D = naive revenue, a far larger denominator than J_oracle - J_naive. Its "thin margin" and "below naive" findings therefore do not carry over to the design's units.
  - To resolve: state the expected distribution of D / revenue, and either justify scale_rewards none under it or change it.
- [major] **The soundness of episode-level credit and one group per step is asserted, not argued.**
  - One scalar covers 14 to 28 calls and 70 to 280 SKU-day decisions. There are 8 episodes and 1 instance per optimizer step, and "one configuration" is 140 steps.
  - The memo calls this "the known weakness" but weighs no alternative, though the simulator makes two of them cheap:
    - several instances per step at a smaller G;
    - day-level groups by CRN branching. env_spec 13 makes trajectories deterministic given (world, seed, actions), so G replies to the same day-t state can be scored by a k-day continuation under a fixed rule.
  - Answer in writing with an argument or a CPU estimate of the between-episode NS spread. Adopting either alternative is not required.
- [major] **Memory: lab-finetune asks how the model, the adapter and the rollout server fit in 24 GB, and the memo shows only S1.**
  - S1's 22.5 GB already omits the CUDA context, vLLM's workspace and allocator fragmentation.
  - Reviewer arithmetic from A.4's printed inputs, not a run: S3 at G = 8 needs a cache of 8 x 7,525 x 147,456 B, about 8.9 GB, which on top of 16 GB of weights and 0.5 GB of LoRA state exceeds 24 GB. C4 (G = 16) exceeds 24 GB already at S1.
  - TRL's colocate default `vllm_gpu_memory_utilization` = 0.3 (docs) would give vLLM less than its own 8 GB of weights, and the memo does not set the value.
  - D-0196 counts "fits one 24 GB GPU" as met.
  - To resolve: have memo_tables print the memory for every stage and for C4, fix the vLLM memory fraction, and cost the remedy (two waves in A.4's decode term, QLoRA, or a 48 GB card within the hourly cap).
- [major] **The cost estimate is honest about utilisation but not about its largest driver.**
  - Notes are fixed at 300 tokens in and out (an assumption), against a cap of 2,167 model tokens. Section 6 itself expects length drift. Decode and training both scale with the completion length, and no sensitivity row covers notes.
  - The "half the utilisation" column halves peak compute only; bandwidth stays at 60%, so the label overstates what was varied.
  - Uncounted items: sft-base's dev scoring (2 episodes), T5.2's 4B parse-rate measurement, per-rental setup and model download, hourly checkpoint sync, storage.
  - To resolve: add rows for notes at the cap and for bandwidth at half, and list what is uncounted.
- [major] **The env_spec route for training is open (the author's item 1, confirmed).**
  - 14.5 lets the runner set train=True only for heuristic and pto fitting and for ppo and ppo-ref training. 14.6's list of what small configurations serve does not include training instances.
  - The memo also does not say whether a slice uses the train world's demand stream or its own key, which 13 requires for small configurations. Nor does it say how "its own prehistory" is built.
  - These need a recorded amendment route before any sft training run, and an answer in the memo.
- [minor] The 0.6B "parse rate 0.062" mostly measures the 128-token cap: 15 of 16 replies were clipped (clipped_ratio 1.0 and then 0.875). Label it so in the memo and in the task evidence.
- [minor] Training samples from LoRA merged into bf16 weights, while evaluation serves the unmerged adapter. Early LoRA deltas, of order the learning rate, may round away in a bf16 merge, so rollouts could sample from a different policy than the trainer scores and the one that is evaluated. Ask T5.2 to compare logprobs, merged against adapter, at one checkpoint.
- [minor] "TRL syncs before each call" (section 3.3) is inaccurate: it syncs once per global step, before rollout_func (2444). State that GRPOConfig.temperature must equal the temperature of rollout_func's vLLM call, because the trainer divides by args.temperature.
- [minor] Section 10.1 should list the failed run's settings (N=2, T=3, MAXTOK=256) beside the retry's.
- [minor] State plainly that under Q-026 these five runs are not citable, and which runs from main replace them in T5.2 and T5.3.
- [minor] [S8] cites vLLM's "latest" documentation, not 0.35.0's. I could not verify H1's figures or page numbers here.
- [minor] Dev selection has no analogue of 9.5's guard: no fresh-pair check of the chosen configuration against C1. With 2 dev episodes and about 4 configurations, the winner's curse should at least be disclosed.
- [minor] On the brief: it pre-listed the author's doubts and the runs' purposes, but it pointed to the artefacts and did not hint at a verdict. I judged from the files and the source above.
- Verified sound, for the record:
  - CRN within a group is sound by construction: env_spec 13 indexes U by (world, seed, day, SKU), independent of actions.
  - The grouping by `rewards.view(-1, num_generations)` is as described.
  - With num_iterations = 1, TRL computes no extra old-logprob forward pass, so the 6P training term holds.
  - The pool uses train worlds only, under the 14.7 seal and the audit in 4.1 item 3, and the observation carries no day count, as 9.2 requires.
  - Tier 1 needs no GPU (PLAN.md 11), so the whole 150 USD cap belongs to this tier.

## Questions
1. Which option do you take for the IS bias (blocking 1)? Show the CPU test that the trainer's and the sampler's logprobs agree under it.
2. How large is the terminal-valuation bias on the timing world at 14 and 28 days against 180 (blocking 2), and which mitigation do you adopt?
3. Which bound does the exploit tripwire use? Will the pool builder compute hindsight per instance? Is T3.3's oracle (still in progress) feasible on 5 to 10 SKUs over 14 to 28 days, and at what CPU cost per instance?
4. What spread of D / naive revenue do you expect in the pool? Why keep scale_rewards none under it?
5. Why one instance per optimizer step? What estimate of the between-episode NS spread under the base model supports 140 steps having any signal? Did you weigh day-level CRN branching?
6. Which vllm_gpu_memory_utilization do you set? What is the memory, by the memo's formula, for S2, S3 and C4, and what is the costed plan B?
7. Does a training slice use the train world's demand stream or its own key, and how is its prehistory built (env_spec 8, 13)?
8. If every configuration's dev mean NS is at or below sft-base's, what happens to the tier? Is that rule fixed now?

## Verdict
revise. Every item in the acceptance text is present in the memo: the model and its licence, LoRA with GRPO, a framework chosen from current docs and a smoke test, the reward, the curriculum, the observation budget and the cost estimate. The Appendix is byte-identical to a registered analysis run, and the record is clean: five runs, none hidden, and the failure disclosed. But two defects in the design that would be frozen with `arm:sft-small` block a pass. First, on the rollout_func path TRL itself says the importance-sampling correction is biased under the sampling the memo picks, and the memo asserts the opposite. Second, the 14- and 28-day reward values end stock at cost, so it under-charges perishable overstock in a way the 180-day evaluation will punish. The majors need written answers with evidence: a tripwire that contradicts protocol 5.4, advantage-contract evidence that is partly vacuous and contradicted by TRL's own docstring, float-noise steps on zero-signal groups, reward scale, credit assignment, memory beyond S1, cost sensitivity to notes length, and the env_spec route. All of them can be fixed with CPU work and text. I would pass once both blocking items are resolved by a superseding decision and a CPU check, and the majors are answered.
