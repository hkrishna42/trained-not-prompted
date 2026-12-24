# D-0204: T5.1: GPU budget plan for the stretch tier, with a 10 USD pilot cap (proposal)

- Date: 2026-12-24T09:28:57Z
- Actor: rl-engineer
- Session: S-0001
- Task: T5.1
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

T5.3's acceptance asks for work 'within the pilot cap', but no document sets one. The GPU caps are 150 USD in total, at most 0.60 USD per hour and 12 hours per machine (D-0005). Analysis run R-20261224-092840-288ad9 (tables/t51_memo.md, section A.4) gives estimates, which are arithmetic and not results, at the 0.60 USD/h cap, assuming an RTX 4090 at 30% of compute peak and 60% of bandwidth. One 180-day evaluation episode takes 1.27 GPU-hours. The official evaluation, 2 arms x 24 pairs, costs 36.7 USD. The LLM dev evaluator for 8 configurations costs 12.2 USD. That leaves 90.5 USD for training. One configuration (S1 60 steps, S2 40, S3 40) is 42.4 GPU-hours, 25.5 USD; 3.6 configurations fit.

## Options considered

(a) Dry run at most 0.60 USD, pilot cap 10 USD, the official evaluation and dev evaluator as estimated, the rest for training. One training seed per configuration (seed 300). Configurations run in the memo's fixed order C1 to C8 until the training money is spent. (b) Several seeds of one configuration and no configuration search. (c) Spend nothing on GPUs before G4 decides the tier (D-0011).

## Decision

(a), as a proposal for Hari. The T5.3 memo replaces every estimate with measured tokens per second, and asks Hari again before any full training spend (T5.3 acceptance). The final configuration is chosen only by the LLM dev evaluator's mean NS; a tie goes to the earlier configuration.

## Why

The official evaluation at the largest P_LLM stays affordable. One seed is the minimum protocol 4.6 allows and is reported as a limitation. A fixed order of configurations, stopped only by money, leaves no forking path.

## How we would know it was wrong

T5.2's measured throughput puts an evaluation episode or one configuration at more than twice the estimate, or the real price of a 24 GB card is close to the cap and utilisation is below the assumptions.
