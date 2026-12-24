# D-0230: T5.1 r2: GPU budget plan with an output budget of reply + 512 notes tokens; about 1.6 configurations fit; pilot cap 10 USD (proposal)

- Date: 2026-12-24T21:02:09Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0204

## Context

prof-rl T5.1 r1, majors 6 and 7: memory beyond S1, and cost sensitivity to the length of notes. Estimates from analysis R-20261224-210103-a139cf (memo A.5), which are arithmetic and not results, at the 0.60 USD/h cap: an RTX 4090 at 30% of compute and 60% of bandwidth, vllm_gpu_memory_utilization 0.55. The rollout phase is 22.7 GB in every case, so decoding runs in waves (2 in S1, 3 in S2). With notes at the protocol's 2,000-token cap, an evaluation episode takes 2.65 GPU-hours, the official evaluation costs 76.3 USD, and 0.2 configurations fit. With notes at 512 tokens: 1.42 GPU-hours, 41.0 USD and 1.6 configurations. With notes at 300 tokens: 1.27 GPU-hours, 36.7 USD and 2.1 configurations. D-0204 estimated 3.6, before the 14-day stage was dropped and the waves were counted.

## Options considered

(a) Maximum output tokens = the reply bound for the SKU count + 512 notes tokens, the same for both sft arms and stated in their shared prompt; pilot cap 10 USD; the official evaluation, the dev evaluator for 8 configurations and the winner's guard (4 episodes); setup time per rental; the rest for training, in the memo's order C1 to C8. (b) No output budget, so notes run to the protocol cap, with fewer evaluation pairs. (c) Drop the tier at G4.

## Decision

(a), as a proposal for Hari. Fixed now: if no configuration beats sft-base on dev, the frozen adapter still gets its official evaluation. Only T5.3's pilot no-go, before any full training spend, can stop the tier. The T5.3 memo redoes A.5 with measured throughput and asks Hari before any full spend.

## Why

Notes are the largest cost driver. Maximum output tokens is a call parameter, which protocol 9.5 lets the prompted arms set, so bounding it for both sft arms alike is fair, and it leaves one configuration affordable with margin. One seed per configuration is the protocol minimum, and the fixed order of configurations leaves no forking path.

## How we would know it was wrong

T5.2's measured throughput puts an evaluation episode or one configuration at more than twice the estimate. Or the output budget cuts a large share of sft-base's replies at 50 SKUs, which would mean the budget handicaps the control and needs raising.
