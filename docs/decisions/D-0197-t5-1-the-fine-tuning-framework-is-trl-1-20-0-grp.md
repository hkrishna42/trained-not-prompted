# D-0197: T5.1: the fine-tuning framework is TRL 1.20.0 GRPOTrainer with a rollout_func, num_generations = G x T

- Date: 2026-12-24T08:52:04Z
- Actor: rl-engineer
- Session: S-0001
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.3 makes every simulated day one call with a fresh prompt and no conversation, so an episode is T independent (prompt, reply) rows that share one return. lab-finetune asks for a choice among OpenPipe ART, TRL's GRPO trainer and vLLM for serving, made from current documentation and a smoke test. Documentation and package metadata were read on 2026-12-24 (docs/T5.1_finetune_design.md section 3 and Sources). The smoke must run on this machine's CPU (Apple M1 Pro, no CUDA).

## Options considered

(a) TRL 1.20.0 GRPOTrainer with rollout_func (experimental). The rollout plays G episodes of T days per dataset row, with num_generations = G x T, so TRL's advantage block of num_generations consecutive rows is one group of episodes; PEFT LoRA; vLLM colocated. (b) TRL tools or environment_factory: the turns accumulate in one completion, a growing conversation that protocol 9.3 forbids. (c) TRL HarnessAsyncGRPOTrainer: the right row shape, but it needs an OpenEnv server, a sandbox and a separately served vLLM with NCCL weight transfer. (d) OpenPipe ART 0.5.24: additional_histories fits the shape, but its training backend needs a GPU (Unsloth does not train without one), so no CPU smoke is possible here, and its backend extra pins trl==0.20.0 (uploaded 2025-07-29), transformers==5.2.0 and unsloth==2026.3.3. (e) Our own GRPO loop on transformers and PEFT.

## Decision

(a), with exact pins trl==1.20.0, peft==0.22.0, transformers==5.27.1 and vllm==0.35.0. Settings: scale_rewards none, loss_type dapo, beta 0, num_iterations 1, one optimizer step per group, vLLM colocate with sleep mode on the GPU. Nothing was added to uv.lock, which is sim-engineer's. The smoke ran in a scratch virtual environment outside the repository, and the GPU environment needs its own lock (lead and sim-engineer).

## Why

The maintained trainer supplies the loss, LoRA wrapping, vLLM weight sync and the sampling-logprob importance correction. The one contract we add on top, advantages over consecutive blocks of num_generations rows, was read in trl/trainer/grpo_trainer.py and checked on CPU. In R-20261224-083200-edebb8 every row's advantage equalled its episode's R_g - mean(R) to within 1.8e-07, and the base weights were unchanged. The smoke's assertions are kept to fail loudly if an upgrade changes the contract.

## How we would know it was wrong

A TRL change breaks the rollout_func grouping (the smoke assertion fails); T5.2 finds that rows with different prompts within one group do not pass through vllm_generation; or colocated vLLM and the trainer do not fit a 24 GB GPU in stage S1 even with sleep mode and rollouts in two waves.
