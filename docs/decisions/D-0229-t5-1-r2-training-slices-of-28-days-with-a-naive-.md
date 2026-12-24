# D-0229: T5.1 r2: training slices of 28 days with a naive-arm tail; reward scaled by naive revenue; zero-signal groups zeroed; hindsight tripwire

- Date: 2026-12-24T21:01:54Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0198

## Context

prof-rl T5.1 r1: blocking 2 (end stock at cost and free pipeline orders under-charge overstock on short slices), and majors 1 (the tripwire), 3 (zero-signal groups) and 4 (reward scale). Code review through the lead: the tail's naive arm must count day T-1's flows, and round 1's horizon table compared different stores. Measured on one timing store cut to length (R-20261224-204104-ce9de5, memo A.2, via analysis R-20261224-210103-a139cf). Overstock bias against 180 days: raw +0.237 at 14 days and +0.126 at 28. tail_rule (no orders, tail sales not credited): -0.084 and -0.066. tail_naive (the naive arm takes over for L days, all T + L days scored): +0.065 and -0.008, with a largest deviation from 180 days over five policies of 0.021 at 28 days and the same ranking. The all-invalid policy's largest R is -0.158 under tail_naive with lambda 0.1. The proxy group spread is 0.071 at 28 days. In both GRPO smokes, a zero-signal group had advantages of exactly 0 and a gradient norm of 0.0 (R-20261224-204739-4d7ffd, R-20261224-205148-b35f58).

## Options considered

(a) Raw slices, as D-0198. (b) Longer raw slices only. (c) tail_rule. (d) tail_naive with no horizon below 28 days. (e) A terminal penalty on end stock. For the scale: J_oracle - J_naive (D-0198), per-group standard deviation, or the naive arm's revenue over the scored days.

## Decision

(d). Each training instance is a train-world slice with its own key (env_spec 13), its prehistory built by env_spec 8, and L = the longest shelf life + lead time among its SKUs, + 1. On the tail the naive arm (experiments/sft/naive.py) takes over and counts day T-1's flows; no model call is made. R = (J - J_naive) / Rev_naive - 0.1 f over all T + L days. The pool drops instances whose naive revenue is under 1% of the pool's median. A group whose R are all equal in float64 returns reward None, so TRL gives it an advantage of exactly 0; it is counted. The run stops if an episode's profit exceeds the instance's hindsight bound (T3.3), or env_spec 7's revenue ceiling where hindsight fails; NS is logged only. Stages: S1 5 SKUs and 28 days, S2 10 SKUs and 28 days.

## Why

tail_naive is the only scoring measured that tracks 180 days in both directions at 28 days; tail_rule over-credits under-ordering. Revenue is policy-independent, needs no oracle, cannot be near zero after the pool rule, and is the unit A.2 is measured in. An unusable reply's action is one a valid reply can send, so f only breaks ties toward format. Exact zeros stop float noise from becoming Adam steps. The hindsight bound is the protocol's bug signal (4.5, 5.4).

## How we would know it was wrong

On real train-world instances (T5.3), tail_naive's 28-day ranking of scripted policies differs from 180 days. Or training gains on slices do not carry to the 180-day dev score. Or the hindsight solver is infeasible on most instances. Or many pool instances fall to the revenue floor.
