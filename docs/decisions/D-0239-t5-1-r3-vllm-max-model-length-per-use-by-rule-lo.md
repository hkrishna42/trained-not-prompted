# D-0239: T5.1 r3: vllm_max_model_length per use by rule (longest call x 1.25, rounded up to 1,024), replacing D-0238's two typed values; the rest of D-0238 restated unchanged

- Date: 2026-12-24T22:55:05Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0238

## Context

D-0238 fixed vllm_max_model_length at 8,192 in training and 40,960 at evaluation, typed by me without grounding. Checked against A.1's measured maxima afterwards: S2's longest call (maximum 10-SKU prompt, 512 notes in, a 1,000-token frozen prompt that is an assumption, and the 768-token output budget) leaves under 2% of 8,192 free, and section 7 does not give the evaluation value I cited it for. prof-rl r2's minor asked for the length to be set per stage and at evaluation.

## Options considered

(a) Keep 8,192 and 40,960. (b) A rule computed by memo_tables from A.1's measured maxima, with a margin for the frozen prompt's assumed length. (c) Leave it to T5.2 to measure.

## Decision

(b). vllm_max_model_length for S1, S2 and evaluation = ceil(longest call x 1.25 / 1,024) x 1,024. Longest call = A.1's measured maximum prompt for the SKU count + notes in (512 in training, the protocol's cap at evaluation) + the frozen prompt (1,000, assumption) + the output budget. memo_tables prints the three values in A.1 and asserts that A.1's maxima still give section 7's output budgets (640, 768, 1,664). T5.2 checks that S2's value holds its longest call and re-derives the values from the measured frozen prompt. The rest of D-0238 is restated unchanged: rollout_func keeps vLLM awake across a rollout's T calls (one sync if the weights sleep, one cache wake, enable_sleep_mode held off for the T calls, one level-2 sleep after, the four 1.20.0 internals asserted and pinned); T5.2 counts sync_weights per optimizer step (must be 1) and times one sync, with sleep per call plus T x that time in A.5 as the fallback; rollout_func keeps index 0 of generate's nested logprobs; S1 to S2 carries only the adapter (PeftModel.from_pretrained, is_trainable=True), with a fresh optimizer, a constant learning rate in both stages and S2 seeded with (configuration seed, stage); within a stage a full checkpoint every 10 optimizer steps, synced to blobs/ at least hourly, resumed with resume_from_checkpoint; resume_check.py checks resume and handoff bitwise on CPU, T5.2 checks state restoration on the GPU.

## Why

A typed value with no arithmetic behind it is the kind of number the lab does not allow, and 8,192 would have failed if the frozen prompt runs past about 1,100 tokens. The rule keeps the value tied to the measured counts and is recomputed when they change. The 25% margin costs nothing material: vLLM's cache is paged, so the length bounds a sequence, not the memory reserved per sequence.

## How we would know it was wrong

T5.2 sees a call rejected for length at S2 or at evaluation, or the frozen prompt measures above 1.25 x its assumed share of the call.
