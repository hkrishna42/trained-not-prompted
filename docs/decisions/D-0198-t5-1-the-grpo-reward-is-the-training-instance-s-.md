# D-0198: T5.1: the GRPO reward is the training instance's NS minus the share of unusable SKU fields

- Date: 2026-12-24T08:52:11Z
- Actor: rl-engineer
- Session: S-0001
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

lab-finetune asks for normalised episode profit, plus only the minimum shaping needed for valid actions, and a check that invalid output cannot score well. Smoke R-20261224-083200-edebb8 (generated timing world; in the smoke only, the scale D is the naive arm's revenue), anchors at 2 SKUs and 3 days: on both seeds an episode whose every reply is unusable (whole-day fallback: hold yesterday's price, order nothing) earned more profit than protocol 4.5's naive arm and than a valid canonical reply. At 5 SKUs, from 3 to 180 days on 10 seeds each, it earned less than naive on every seed, with the thinnest margin at 3 days (memo Appendix A.2). When all replies in a group are invalid every R is equal and no gradient flows (same run, zero_signal_groups 2).

## Options considered

(a) R = NS - f, with NS by protocol 5.4's formula on the training instance and seed, and f = fallback SKU-fields / (n T) (protocol 9.4's count as a share). (b) Raw profit with per-group standard-deviation scaling. (c) NS alone. (d) NS plus a bonus per valid field. (e) Per-day rewards.

## Decision

(a). J is the sum of the train view's r_t. J_naive and J_oracle come from the naive arm and T3.3's model-oracle on the same instance and seed, computed on CPU when the instance pool is built. Before training, instances where the oracle cannot be computed, or where J_oracle - J_naive is below 1% of the naive arm's revenue, are dropped; this never depends on the policy. Advantages are R_g - mean(R) (scale_rewards none). Notes truncation and length earn nothing. Horizons start at 14 days.

## Why

It is the evaluation metric on the training instance. Within a group the anchors cancel, so advantages are profit differences on the evaluation scale. f makes an all-invalid episode score at most 0, the naive arm's NS, unless its profit beats the oracle's, while a valid reply with the same profit scores one NS unit higher. A per-field bonus could be gamed. Standard-deviation scaling would inflate near-ties among similar replies.

## How we would know it was wrong

In T5.3, training NS rises while the share of parsed replies falls; many pool instances have J_all_fallback >= J_naive; or the oracle cannot be computed on most training instances.
