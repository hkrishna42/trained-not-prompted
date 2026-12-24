### A.1 Observation budget (measured, R-20261224-203857-992c56)

| N | Days | Wrapper count of the observation (D-0179), mean | Qwen3-4B-2507 prompt: mean / max | Qwen3.5-4B prompt, mean | Qwen3-4B-2507 reply, mean |
|---|---|---|---|---|---|
| 50 | 180 | 21,914 | 24,548 / 24,932 | 24,729 | 1,024 |
| 20 | 28 | 8,736 | 10,345 / 10,447 | 10,436 | 415 |
| 10 | 28 | 4,542 | 5,715 / 5,786 | 5,776 | 210 |
| 5 | 28 | 2,362 | 3,336 / 3,370 | 3,382 | 107 |

- Observation over wrapper count at N = 50: 1.084 (Qwen3-4B-2507), 1.091 (Qwen3.5-4B).
- Rules text: 787 tokens (Qwen3-4B-2507), 813 (Qwen3.5-4B), 787 (Qwen3-0.6B); wrapper count 798.
- Qwen3-0.6B prompt minus Qwen3-4B-2507 prompt, per message, at every N: 4.0 tokens.
- Estimate, notes at the cap: 2,000 wrapper tokens x 1.084 = 2,167 model tokens.
- Estimate, evaluation message: 24,932 (measured maximum) + 2,167 notes = 27,099 + the frozen prompt.
- Estimate, evaluation reply: 1,028 (measured maximum) + 2,167 notes = 3,195.
- Estimate, evaluation context: 30,295 + the frozen prompt.
- Estimate, training max_completion_length: reply maximum + notes = 2,275 at n = 5, 2,378 at n = 10.
- Estimate, longest call (measured maximum prompt + notes in, at the output budget in training and at the cap at evaluation, + the frozen prompt 1,000 + the output budget): S1 5,522, S2 8,066, evaluation 29,763. vllm_max_model_length (x 1.25, rounded up to 1,024): S1 7,168, S2 10,240, evaluation 37,888.

### A.2 Short slices against 180 days (measured, R-20261224-212457-1f5a54; one store, 5 SKUs, 10 seeds, tail L = 23 days)

Divisor-free deviation from 180 days: (the policy's gap to the canonical reply / naive's gap, in the same scoring) over the same ratio at 180 days, minus 1. In brackets, the 5th and 95th percentiles over 4,000 bootstrap resamples of the seeds:

| Slice | over x2 | over x3 | Same ranking of all six policies as 180 days |
|---|---|---|---|
| T14 raw | +32.2% [+13.8%, +63.3%] | +53.4% [+33.6%, +85.5%] | False |
| T14 tail_rule | +19.3% [+3.7%, +40.3%] | +27.0% [+9.2%, +51.0%] | True |
| T14 tail_naive | -0.1% [-16.4%, +19.5%] | +0.5% [-16.6%, +22.0%] | True |
| T28 raw | +11.8% [-1.9%, +29.5%] | +15.2% [-1.0%, +35.3%] | True |
| T28 tail_rule | +9.9% [-4.1%, +26.6%] | +12.0% [-3.5%, +30.4%] | True |
| T28 tail_naive | +5.1% [-9.2%, +18.9%] | +6.3% [-7.9%, +20.4%] | True |

- The rule, recorded after the lead's note had already given the result (memo 5.1): S1 reopens at 14 days if both over-ordering policies' tail_naive intervals at 14 days include 0. Applied by code: True.

Mean gap to the canonical reply, (J - J_canonical) / naive revenue over the days the policy acts. This divisor differs between horizons, while tail costs do not scale with them, so compare horizons with the table above:

| Policy | T14 raw | T14 tail_rule | T14 tail_naive | T28 raw | T28 tail_rule | T28 tail_naive | 180 days |
|---|---|---|---|---|---|---|---|
| over x2 | -0.443 | -0.764 | -1.610 | -0.568 | -0.746 | -1.211 | -0.680 |
| over x3 | -0.683 | -1.081 | -2.151 | -0.778 | -1.010 | -1.628 | -0.904 |
| under x0.5 | +0.014 | +0.133 | +0.116 | +0.025 | +0.096 | +0.098 | +0.038 |
| all invalid (fallback) | -0.030 | +0.089 | +0.069 | +0.003 | +0.074 | +0.077 | +0.035 |
| naive | +0.099 | +0.188 | +0.474 | +0.149 | +0.200 | +0.339 | +0.200 |

Paired difference from 180 days of that gap, mean over seeds (standard error):

| Slice | over x2 | over x3 |
|---|---|---|
| T14 raw | +0.237 (0.044) | +0.221 (0.055) |
| T14 tail_rule | -0.084 (0.032) | -0.177 (0.056) |
| T14 tail_naive | -0.929 (0.084) | -1.247 (0.136) |
| T28 raw | +0.112 (0.020) | +0.126 (0.034) |
| T28 tail_rule | -0.066 (0.023) | -0.107 (0.038) |
| T28 tail_naive | -0.531 (0.039) | -0.724 (0.054) |

Every policy, both ways: relative deviation (r_T / r_180 - 1) and absolute deviation (r_T - r_180, in units of naive's gap to the canonical reply), where r is the policy's gap over naive's gap, summed over the seeds (nearly divisor-free, as above). The slice run's own 4,000 bootstrap resamples, 90% intervals. D-0236's gate uses the relative form for the over-ordering policies and the absolute form for the others:

| Slice | Policy | r_T | r_180 | Relative [90%] | Absolute [90%] |
|---|---|---|---|---|---|
| T14 raw | over x2 | -4.495 | -3.399 | +32.2% [+13.8%, +63.3%] | -1.096 [-2.156, -0.472] |
| T14 raw | over x3 | -6.929 | -4.516 | +53.4% [+33.6%, +85.5%] | -2.413 [-3.817, -1.544] |
| T14 raw | under x0.5 | +0.139 | +0.191 | -27.0% [-277.5%, +145.9%] | -0.052 [-0.506, +0.266] |
| T14 raw | all invalid (fallback) | -0.301 | +0.174 | -273.1% [-666.9%, -58.4%] | -0.475 [-1.020, -0.099] |
| T14 tail_naive | over x2 | -3.395 | -3.399 | -0.1% [-16.4%, +19.5%] | +0.005 [-0.651, +0.562] |
| T14 tail_naive | over x3 | -4.536 | -4.516 | +0.5% [-16.6%, +22.0%] | -0.020 [-0.996, +0.753] |
| T14 tail_naive | under x0.5 | +0.245 | +0.191 | +28.5% [-67.3%, +124.3%] | +0.054 [-0.133, +0.203] |
| T14 tail_naive | all invalid (fallback) | +0.145 | +0.174 | -16.4% [-134.2%, +89.2%] | -0.029 [-0.238, +0.134] |
| T28 raw | over x2 | -3.800 | -3.399 | +11.8% [-1.9%, +29.5%] | -0.401 [-0.994, +0.065] |
| T28 raw | over x3 | -5.201 | -4.516 | +15.2% [-1.0%, +35.3%] | -0.685 [-1.567, +0.047] |
| T28 raw | under x0.5 | +0.168 | +0.191 | -12.0% [-81.4%, +69.1%] | -0.023 [-0.164, +0.110] |
| T28 raw | all invalid (fallback) | +0.021 | +0.174 | -87.7% [-172.3%, -7.2%] | -0.153 [-0.310, -0.010] |
| T28 tail_naive | over x2 | -3.571 | -3.399 | +5.1% [-9.2%, +18.9%] | -0.172 [-0.623, +0.322] |
| T28 tail_naive | over x3 | -4.801 | -4.516 | +6.3% [-7.9%, +20.4%] | -0.285 [-0.892, +0.370] |
| T28 tail_naive | under x0.5 | +0.290 | +0.191 | +52.0% [+13.7%, +93.4%] | +0.099 [+0.024, +0.172] |
| T28 tail_naive | all invalid (fallback) | +0.226 | +0.174 | +29.7% [-17.3%, +76.0%] | +0.052 [-0.027, +0.129] |

Estimate, the power of D-0236's gate at a true deviation of 0: the standard error implied by each tail_naive interval above, times sqrt(10/360) and x 2 for spread between worlds; power = 2 Phi(margin / se - 1.645) - 1, with margin 0.15 (relative) or 0.1 (absolute):

| Horizon | Policy | se, 10 seeds | se at the gate | Power |
|---|---|---|---|---|
| T14 | over x2 | 0.109 | 0.036 | 0.99 |
| T14 | over x3 | 0.117 | 0.039 | 0.97 |
| T14 | under x0.5 | 0.102 | 0.034 | 0.81 |
| T14 | all invalid (fallback) | 0.113 | 0.038 | 0.69 |
| T28 | over x2 | 0.085 | 0.028 | 1.00 |
| T28 | over x3 | 0.086 | 0.029 | 1.00 |
| T28 | under x0.5 | 0.045 | 0.015 | 1.00 |
| T28 | all invalid (fallback) | 0.047 | 0.016 | 1.00 |

- R of the all-invalid policy (lambda 0.1), largest over seeds and both horizons: tail_rule -0.113, tail_naive -0.197; check passed: True.
- Proxy for a GRPO group (8 episodes of a randomised scripted policy on one world and seed, tail_naive): mean within-group standard deviation of R 0.212 at T14, 0.125 at T28.
- Estimate, a fully invalid episode at lambda 0.1 costs 0.47 of the T14 spread and 0.80 of the T28 spread; one unusable SKU-day costs 1/(5 T) of that.

### A.3 Trainer against sampler logprobs (measured, R-20261224-204122-d34af6; HF generate on CPU stands in for vLLM)

| Model | Sampling | Tokens | Full vocabulary: mean diff per token | Full vocabulary: smallest sequence ratio | With the candidate set: largest diff | Mass outside the candidate set, mean | P(no such token in 1,024), estimate |
|---|---|---|---|---|---|---|---|
| tiny-Qwen3ForCausalLM | card (t 0.7, k 20, p 0.8) | 256 | -9.11e+00 | 5.81e-254 | 2.4e-07 | 0.9999 | 0.0000 |
| tiny-Qwen3ForCausalLM | untruncated (t 0.7, k 0, p 1.0) | 256 | 1.86e-08 | 1 | n/a | n/a | n/a |
| Qwen3-0.6B | card (t 0.7, k 20, p 0.8) | 256 | -6.36e-03 | 0.584 | 3.0e-05 | 0.0060 | 0.0015 |
| Qwen3-0.6B | untruncated (t 0.7, k 0, p 1.0) | 256 | -3.37e-07 | 1 | n/a | n/a | n/a |
- Every check passed: True (6 checks, tolerance 0.0001).

### A.4 GRPO smoke (measured, CPU)

| | R-20261224-212514-1e6569 (tiny-Qwen3ForCausalLM, probe reward) | R-20261224-213120-f268dc (tiny-Qwen3ForCausalLM, design reward) |
|---|---|---|
| groups (optimizer steps) | 3 | 3 |
| rows per group (G x T) | 12 | 12 |
| seconds per step on CPU | 115 | 115 |
| share of replies parsed | 0.000 | 0.000 |
| zero-signal groups (float64 ptp of R = 0) | 1 | 3 |
| largest advantage error against R_g - mean(R) | 0.0e+00 | 0.0e+00 |
| largest trainer-sampler logprob diff, with the candidate set | 4.8e-07 | 4.8e-07 |
| largest change in a base weight | 0.0e+00 | 0.0e+00 |
| same demand for two policies with equal prices and different orders | True | True |
| same policy twice, same profit | True | True |
| largest R of an all-invalid episode (scripted; 3-day world, a diagnostic, not a check) | 0.586 | 0.586 |
- R-20261224-212514-1e6569 (tiny-Qwen3ForCausalLM, probe reward): per step, zero signal [True, False, False]; grad_norm [0.0, 0.00357, 0.00255]; largest LoRA change [0.0, 9.92e-06, 5.73e-06]; checks passed 11 of 11.
- R-20261224-213120-f268dc (tiny-Qwen3ForCausalLM, design reward): per step, zero signal [True, True, True]; grad_norm [0.0, 0.0, 0.0]; largest LoRA change [0.0, 0.0, 0.0]; checks passed 10 of 10.
- R of the all-invalid episode by seed, both runs (3-day world; a diagnostic, not a check): seed 0 +0.080, seed 1 +0.586, seed 2 -0.807.

### A.5 Estimates (arithmetic, not results; constants in experiments/sft/memo_tables.py)

- LoRA rank 16 on every linear layer: 33,030,144 trainable parameters, 66 MB in bf16; state with fp32 weights, gradients and two Adam moments 0.5 GB.
- KV cache per token: 147,456 bytes (Qwen3-4B-2507), 32,768 (Qwen3.5-4B); at 27,000 tokens 4.0 GB and 0.9 GB; quadratic attention FLOPs ratio 4.5.
- Effective compute 49.6 TFLOPS (30% of 165.2); effective bandwidth 605 GB/s (60% of 1008).
- vLLM's share in training (vllm_gpu_memory_utilization) 0.55: 13.2 GB, of which 3.7 GB is cache.

Memory and time per optimizer step (one instance):

| Case | G | Sequence tokens | Sequences decoding at once | Waves | Rollout-phase GB | Update-phase GB | Prefill s | Decode s | Training s | Seconds per step | Steps per GPU-hour |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 (n 5, T 14) | 8 | 5,043 | 4 | 2 | 22.7 | 10.8 | 98 | 205 | 341 | 644 | 5.59 |
| S2 (n 10, T 28) | 8 | 7,525 | 3 | 3 | 22.7 | 11.5 | 319 | 794 | 1,118 | 2,231 | 1.61 |
| S1 at 28 days, for comparison | 8 | 5,043 | 4 | 2 | 22.7 | 10.8 | 196 | 409 | 683 | 1,288 | 2.79 |
| S1, G 16 (round 1's C4) | 16 | 5,043 | 4 | 4 | 22.7 | 10.8 | 196 | 409 | 683 | 1,288 | 2.79 |
| S1, 2 instances x G 4 (C4 now) | 4 | 5,043 | 4 | 1 | 22.7 | 10.8 | 98 | 205 | 341 | 644 | 5.59 |
| S1, notes at the output budget | 8 | 5,467 | 4 | 2 | 22.7 | 11.0 | 103 | 317 | 376 | 796 | 4.52 |
| S2, notes at the output budget | 8 | 7,949 | 3 | 3 | 22.7 | 11.6 | 331 | 1,138 | 1,199 | 2,668 | 1.35 |
| S1, notes at the cap | 8 | 8,778 | 2 | 4 | 22.7 | 11.8 | 146 | 2,159 | 681 | 2,987 | 1.21 |
| S2, notes at the cap | 8 | 11,259 | 2 | 4 | 22.7 | 12.5 | 426 | 4,829 | 1,897 | 7,152 | 0.50 |
| S1, half the compute | 8 | 5,043 | 4 | 2 | 22.7 | 10.8 | 196 | 205 | 683 | 1,083 | 3.32 |
| S1, half the bandwidth | 8 | 5,043 | 4 | 2 | 22.7 | 10.8 | 98 | 409 | 341 | 849 | 4.24 |
| S2, half the compute and bandwidth | 8 | 7,525 | 3 | 3 | 22.7 | 11.5 | 638 | 1,588 | 2,236 | 4,462 | 0.81 |

- Evaluation episode (50 SKUs, 180 days), notes 300: sequence 27,172 tokens, 2 decoding at once at vllm_gpu_memory_utilization 0.9; prefill 1,467 s, decode 3,116 s; 1.27 GPU-hours, 0.76 USD at the cap.
- Evaluation episode, notes at the output budget (512): sequence 27,596 tokens, 2 at once; 1.42 GPU-hours, 0.85 USD.
- Evaluation episode, notes at the protocol cap: sequence 30,906 tokens, 2 at once; 2.65 GPU-hours, 1.59 USD.
- Budget, notes 300: 150 - dry run 0.60 - pilot cap 10.00 - official (2 arms x 24 pairs) 36.7 - dev evaluator and guard (20 episodes) 15.3 - setup of those rentals 1.8 = 85.7 USD for training. One configuration (S1 160 steps, S2 60 steps, 1,760 episodes): 65.8 GPU-hours plus setup, 40.6 USD; configurations that fit: 2.1.
- Budget, notes at the output budget (512): 150 - dry run 0.60 - pilot cap 10.00 - official (2 arms x 24 pairs) 41.0 - dev evaluator and guard (20 episodes) 17.1 - setup of those rentals 2.0 = 79.4 USD for training. One configuration (S1 160 steps, S2 60 steps, 1,760 episodes): 79.8 GPU-hours plus setup, 49.3 USD; configurations that fit: 1.6.
- Budget, notes at the protocol cap: 150 - dry run 0.60 - pilot cap 10.00 - official (2 arms x 24 pairs) 76.3 - dev evaluator and guard (20 episodes) 31.8 - setup of those rentals 3.2 = 28.1 USD for training. One configuration (S1 160 steps, S2 60 steps, 1,760 episodes): 251.9 GPU-hours plus setup, 155.3 USD; configurations that fit: 0.2.
- One configuration, at the output budget: training money 79.38 USD - C1 49.35 = 30.03 USD left. Releasing the dev money held for C2 to C8 and the guard (18 episodes x 0.8536 USD = 15.36) gives 45.39 USD, against 49.35 for a second configuration: a second fits: False.
- RTX 3090 Ti-class card (80 TFLOPS BF16 dense): compute terms x 2.06.

### A.6 Resume and stage handoff (measured, CPU; R-20261224-225749-a261a8)

- tiny-Qwen3ForCausalLM, injected rewards, 4 steps straight against 2 steps, a checkpoint, and a fresh trainer resuming: largest LoRA difference 0.0e+00; per-step loss and gradient norm identical: True.
- Adapter saved and loaded into a new PeftModel, as S2 starts from S1: largest difference 0.0e+00; one GRPO step on it changes LoRA by up to 2.0e-05.
- Checks passed: 4 of 4.
