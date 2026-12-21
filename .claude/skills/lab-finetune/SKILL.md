---
name: lab-finetune
description: Procedure for the stretch tier, RL fine-tuning of a small open language model in the simulator with LoRA and GRPO on a rented GPU. Use for the design memo, the pilot and the training runs of phase 5.
---

# Small-model RL fine-tuning (stretch tier)

Question: can an open model of 8B parameters or fewer, trained by reinforcement learning inside the
simulator on one 24 GB GPU, beat its untrained self and the much larger prompted models?

This is the most expensive and least certain part of the project. It runs only after tier 1 and the
prompted arms are on the record, and it can be dropped by a decision without hurting the paper.

## Before any code: read the current documentation

The tooling in this area changes month to month. Do not write against an API from memory.
Candidates to read and smoke-test (T5.1): OpenPipe ART (GRPO for multi-step agents, with a local-GPU
backend), TRL's GRPO trainer (vendor skill `grpo-rl-training`), and vLLM for serving rollouts (vendor
skill `vllm`). Choose by a 30-minute smoke test on a toy task, record the choice and the versions as
a decision.

## Design memo (T5.1) must settle

- **Model and licence.** Which base model, why, and whether its licence lets us publish an adapter.
- **Memory.** How the model, the LoRA adapter and the rollout server fit in 24 GB.
- **Episode shape.** 180-day episodes are too long to train on directly. Use shorter training
  horizons with a curriculum and a reduced SKU set, and say exactly how evaluation differs from
  training. Evaluation uses the same harness and worlds as the prompted arms.
- **Reward.** Normalised episode profit, plus only the minimum shaping needed for valid actions.
  Check that invalid output cannot score well.
- **Throughput.** Tokens per simulated day times days per episode, divided into measured tokens per
  second: episodes per GPU-hour. From that, the cost of the pilot and of the full run.
- **Controls.** The untrained base model is always evaluated alongside the trained one.

## Pilot (T5.3), inside the pilot cap

Measure real episodes per hour and whether the dev score moves beyond its noise band on short
horizons. Write a go or no-go memo. A full run needs prof-rl's review and Hari's approval of the spend.

## Training (T5.4)

Through `lab-vastai`. Jobs run as registered remote runs. Checkpoints and adapters go under `blobs/`
with their hashes in the ledger, synced at least hourly. Log the learning curve for every seed.

## Failure modes to watch

Format collapse (the model stops producing valid tool calls), entropy collapse (one action for
everything), reward exploits, and gains on the training horizon that vanish at 180 days. Each is a
finding to report, not a run to hide.

## What the paper may claim

Only what the official evaluation shows: trained against untrained on the same test subset, with
intervals, the number of seeds (probably few; say so), GPU-hours and cost. If the answer is that it
did not learn within the budget, that sentence goes in the paper.
