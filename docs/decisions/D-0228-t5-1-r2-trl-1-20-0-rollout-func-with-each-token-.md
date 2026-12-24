# D-0228: T5.1 r2: TRL 1.20.0 rollout_func with each token's candidate set passed to the trainer, and the card's sampling for both sft arms

- Date: 2026-12-24T21:01:34Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0197

## Context

prof-rl T5.1 r1, blocking 1: TRL 1.20.0's rollout_func path sets the sampling mask to None (grpo_trainer.py _generate). The trainer then recomputes full-vocabulary logprobs, while vLLM returns processed logprobs renormalised over the top-k/top-p candidate set, so the importance-sampling ratios are biased (grpo_config.py's own docstring). Measured on CPU, with HF generate standing in for vLLM (R-20261224-204122-d34af6, memo A.3, via analysis R-20261224-210103-a139cf). With the card's sampling and no mask, Qwen3-0.6B's mean diff was -6.36e-03 per token and the smallest sequence ratio 0.584 over 64 tokens. With the mask, the largest diff was 3.0e-05. Untruncated, they agree without a mask. At temperature 0.7 untruncated, Qwen3-0.6B's mass outside the card's candidate set was 0.0060 per token, and P(no such token in 1,024 tokens) was estimated at 0.0015. Also prof-rl major 2: TRL's rollout_func docstring says prompts come 'with no duplication', but the source repeats each row num_generations times, which the design relies on.

## Options considered

(a) Untruncated sampling (top-k 0, top-p 1, temperature 0.7) for training and both sft arms, correction on. (b) Card sampling with vllm_importance_sampling_correction off, accepting the bias. (c) Card sampling, with rollout_func returning each token's candidate set as sampling_mask and a subclass (MaskedGRPOTrainer, experiments/sft/grpo.py) putting it where TRL's rollout_func path leaves None, so TRL's own fused log-prob kernel normalises over it. (d) Another framework or TRL version.

## Decision

(c). GRPOConfig temperature 0.7, top_k 20, top_p 0.8, equal by construction to rollout_func's vLLM call, which goes through trainer.vllm_generation.generate. Importance-sampling correction on, with its defaults. vllm_gpu_memory_utilization 0.55 in training and 0.90 at evaluation. Otherwise D-0197 stands: TRL 1.20.0 pinned exactly with peft 0.22.0, transformers 5.27.1 and vllm 0.35.0; num_generations = G x T; scale_rewards none; loss dapo; beta 0; one optimizer step per generation batch. rollout_func asserts that each row arrives num_generations times, and the subclass asserts that TRL left the mask None.

## Why

It keeps the sampler the model card recommends for both sft arms, so sft-base is not evaluated on a sampler that A.3 suggests emits out-of-set tokens in almost every long reply. The correction becomes unbiased, and TRL's own code does the normalisation. The plumbing was checked through the trainer: in R-20261224-204739-4d7ffd the trained batch carries the mask, and its logprobs match the sampler's to within 4.8e-07.

## How we would know it was wrong

T5.2 finds that vllm_generation.generate does not return the mask through rollout_func, or that the trainer's logprobs do not match vLLM's processed logprobs on a batch. Or a TRL release fills the mask on this path (the subclass's assertion fails), or stops repeating each row num_generations times, as its docstring says it should (rollout_func's assertion fails). Or the 4B model's mass outside the candidate set turns out negligible, in which case option (a) is simpler.
