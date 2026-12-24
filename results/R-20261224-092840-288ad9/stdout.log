### A.1 Observation budget (measured, R-20261224-082525-a376c5)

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

### A.2 Invalid output against naive (measured, R-20261224-083200-edebb8, anchors: 2 SKUs, 3 days)

| Seed | Policy | Profit J | (J - J_naive) / D | R as defined, smoke scale |
|---|---|---|---|---|
| 0 | naive | 235.43 | 0 | 0 |
| 0 | every reply invalid | 236.50 | +0.0018 | -0.9982 |
| 0 | canonical valid reply | 234.69 | -0.0013 | -0.0013 |
| 1 | naive | 222.71 | 0 | 0 |
| 1 | every reply invalid | 223.75 | +0.0019 | -0.9981 |
| 1 | canonical valid reply | 222.00 | -0.0013 | -0.0013 |

| Horizon (days), 5 SKUs, 10 seeds | Seeds where every-reply-invalid earns at least naive | Largest (J_invalid - J_naive) / D | Mean (J_canonical - J_naive) / D |
|---|---|---|---|
| 3 | 0 of 10 | -0.0006 | +0.0081 |
| 7 | 0 of 10 | -0.0332 | +0.0050 |
| 14 | 0 of 10 | -0.0929 | +0.0087 |
| 28 | 0 of 10 | -0.1213 | -0.0476 |
| 56 | 0 of 10 | -0.2482 | -0.0122 |
| 180 | 0 of 10 | -0.0843 | -0.0603 |

### A.3 GRPO smoke (measured, CPU; R-20261224-083200-edebb8, R-20261224-085055-b69a66)

| | R-20261224-083200-edebb8 (tiny, random weights) | R-20261224-085055-b69a66 (Qwen3-0.6B) |
|---|---|---|
| groups (optimizer steps) | 2 | 2 |
| rows per group (G x T) | 12 | 8 |
| seconds per step on CPU | 79 | 1101 |
| share of replies parsed | 0.000 | 0.062 |
| largest advantage error against R_g - mean(R) | 1.8e-07 | 6.8e-08 |
| groups with zero signal (all R equal) | 2 | 1 |
| largest change in a LoRA weight | 2.5e-07 | 1.0e-05 |
| largest change in a base weight | 0.0e+00 | 0.0e+00 |
| same seed, same actions, same profit | True | True |
| largest R of an every-reply-invalid episode | -0.9981 | -0.9970 |
| all checks passed | True | True |
- Qwen3-0.6B group seed 0: R = -0.9973, -0.9973, -0.9973, -0.9973; f = 1.000, 1.000, 1.000, 1.000; parsed 0.000.
- Qwen3-0.6B group seed 1: R = -0.9970, -0.9970, -0.5307, -0.9970; f = 1.000, 1.000, 0.500, 1.000; parsed 0.125.
- Qwen3-0.6B per-step log (step, mean reward, reward std, entropy): 1, -0.9973, 0.0000, 0.052; 2, -0.8804, 0.2158, 0.093.

### A.4 Estimates (arithmetic, not results; constants in experiments/sft/memo_tables.py)

- LoRA rank 16 on every linear layer: 33,030,144 trainable parameters, 66 MB in bf16.
- KV cache per token: 147,456 bytes (Qwen3-4B-2507), 32,768 (Qwen3.5-4B); at 27,000 tokens 4.0 GB and 0.9 GB; quadratic attention FLOPs ratio 4.5.
- Effective compute 49.6 TFLOPS (30% of 165.2); effective bandwidth 605 GB/s (60% of 1008).

| Stage | Prefill (s) | Decode (s) | Training (s) | Seconds per step | Steps per GPU-hour | Episodes per GPU-hour | USD per step at the cap | Steps per GPU-hour at half the utilisation |
|---|---|---|---|---|---|---|---|---|
| S1 (n 5, T 14) | 98 | 129 | 341 | 569 | 6.3 | 51 | 0.095 | 3.6 |
| S2 (n 5, T 28) | 196 | 258 | 683 | 1,137 | 3.2 | 25 | 0.190 | 1.8 |
| S3 (n 10, T 28) | 319 | 391 | 1,118 | 1,828 | 2.0 | 16 | 0.305 | 1.1 |
| S4 (not planned) (n 20, T 28) | 602 | 734 | 2,155 | 3,491 | 1.0 | 8 | 0.582 | 0.6 |

- Sequence length per row (prompt + completion): S1 5,043, S3 7,525.
- Rollout memory, S1: weights 8.0 GB + cache 8 x 5,043 tokens = 5.9 GB, plus the trainer's copy 8.0 GB and LoRA state 0.5 GB (fp32 weights, gradients, two Adam moments): 22.5 GB in all.
- Activation checkpoints per row, S1: 36 x 5,043 x 2560 x 2 bytes = 0.93 GB.
- Evaluation episode (50 SKUs, 180 days): prompt 25,848, completion 1,324; prefill 1,467 s, decode 3,116 s per episode (2 decoding together); 1.27 GPU-hours, 0.76 USD at the cap; cache per sequence 4.0 GB.
- Official evaluation, 2 arms: 24 pairs 61.1 h, 36.7 USD; 12 pairs 18.3 USD; 6 pairs 9.2 USD.
- LLM dev evaluator (2 episodes): 2.55 h, 1.53 USD; 8 configurations 20.4 h, 12.2 USD.
- Budget: 150 - dry run 0.60 - pilot cap 10.00 - official (24 pairs) 36.7 - dev (8 configurations) 12.2 = 90.5 USD for training, 151 GPU-hours.
- One configuration (S1 60 steps, S2 40 steps, S3 40 steps): 42.4 GPU-hours, 25.5 USD, 1,120 episodes; configurations that fit: 3.6.
- RTX 3090 Ti-class card (80 TFLOPS BF16 dense): compute terms x 2.06.
