# D-0238: T5.1 r3: vLLM stays awake across a rollout's T calls (one weight sync per step); S1 to S2 carries only the adapter, at a constant learning rate; rentals resume from full checkpoints

- Date: 2026-12-24T22:46:36Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl T5.1 r2, majors 2 and 3, and minors on vllm_max_model_length and nested logprobs. In TRL 1.20.0, with vllm_enable_sleep_mode=True, vllm_generation.generate ends every call with llm.sleep(level=2), which discards the weights, and the next call runs sync_weights() again. One call per simulated day would mean 14 or 28 full pushes per group, which A.5 does not count; the memo's 'once per global step' was wrong under sleep mode. S1 to S2 needs a new trainer, because num_generations and max_completion_length are fixed per trainer, and a configuration spans several 11-hour rentals.

## Options considered

Sync: (a) sleep per call and pay T syncs per step; (b) sleep mode off, so vLLM keeps its memory through the update; (c) keep vLLM awake across one rollout with a context manager on TRL's internals. Carry-over: (d) adapter only, fresh optimizer, constant learning rate; (e) adapter plus Adam moments and the schedule, carried by hand.

## Decision

(c) and (d). rollout_func wraps its T days so that it syncs once if the weights sleep, wakes the cache once, holds enable_sleep_mode off for the T calls, then sleeps once at level 2 and restores the flag. It asserts the four 1.20.0 internals it uses (enable_sleep_mode, _llm_weights_sleeping, llm.wake_up, llm.sleep), pinned with the version. T5.2 counts sync_weights calls per optimizer step (must be 1) and times one sync; if (c) fails on the GPU, the fallback is (a), with T times the measured sync added to A.5's step time. vllm_max_model_length is 8,192 in training and 40,960 at evaluation. rollout_func keeps index 0 of generate's nested logprobs. S2's trainer loads S1's final adapter with PeftModel.from_pretrained(is_trainable=True). The Adam state is not carried; lr_scheduler_type is constant in both stages; S2 is seeded with (configuration seed, stage). Within a stage: a checkpoint every 10 optimizer steps (adapter, optimizer, scheduler, random states, trainer state), synced to blobs/ at least hourly, resumed with resume_from_checkpoint. experiments/sft/resume_check.py checks on CPU that a resumed run equals a straight one bitwise, and that the adapter hands over; on the GPU, T5.2 checks state restoration, not bitwise equality.

## Why

(b) holds vLLM's 0.55 share through the backward pass, which A.5's memory line does not allow at S2. (a) is correct but may cost many full weight pushes per step, unmeasured. (c) keeps (a)'s memory behaviour during the update, at one sync per step, for a short wrapper over pinned internals, with a measured fallback. For carry-over, S2's reward scale and row count differ from S1's, so S1's Adam moments are stale estimates for S2; a fresh optimizer at a constant rate is the simpler and better-defined handoff. A constant rate makes schedule state irrelevant across rentals.

## How we would know it was wrong

T5.2 counts more than one sync per step, or the context manager breaks vLLM's cache. Or a resumed run diverges from a straight one on CPU. Or S2's first steps show a loss spike that a carried Adam state would have avoided.
