# D-0233: T5.1 r2: S1 reopens at 14 days with the naive tail, by a rule fixed before the run; reward divided by acting-day naive revenue

- Date: 2026-12-24T21:37:59Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0229

## Context

The lead's code review of d07945e: D-0229 dropped 14-day slices on two point estimates, without their spread, and through a divisor that the tail dilutes differently at each horizon. A ledger note written before the rerun recorded the expected outcome and the rule: S1 reopens at 14 days if both over-ordering policies' tail_naive intervals at 14 days include 0. Measured (R-20261224-212457-1f5a54; memo A.2, via analysis R-20261224-213737-74aac7) on one synthetic store, 10 seeds. The divisor-free deviation from 180 days, with 90% bootstrap intervals: T14 raw +32.2% [+13.8%, +63.3%] and +53.4% [+33.6%, +85.5%]. T14 tail_rule +19.3% [+3.7%, +40.3%] and +27.0% [+9.2%, +51.0%]. T14 tail_naive -0.1% [-16.4%, +19.5%] and +0.5% [-16.6%, +22.0%]. T28 tail_naive +5.1% [-9.2%, +18.9%] and +6.3% [-7.9%, +20.4%]. tail_naive gives the same ranking as 180 days at both horizons. The rule, applied by code: True. Round 2 also divided the reward by naive revenue over the acting days plus the tail, whose length varies by instance.

## Options considered

(a) Keep S1 at 28 days. (b) Reopen S1 at 14 days with the tail, keeping S2 at 10 SKUs and 28 days. (c) Both stages at 14 days. For the divisor: naive revenue over the acting days plus the tail (D-0229), or over the acting days only.

## Decision

(b), by the rule. Everything else in D-0229 stands: each instance is a train-world slice with its own key (env_spec 13) and its prehistory built by env_spec 8; L = the longest shelf life + lead time among its SKUs, + 1; on the tail the naive arm takes over and counts day T-1's flows, with no model call; zero-signal groups get reward None, hence an advantage of exactly 0, and are counted; the run stops on profit above the instance's hindsight bound, or env_spec 7's revenue ceiling where hindsight fails; lambda is 0.1. The changes: R = (J - J_naive) / Rev_naive - 0.1 f, with J and J_naive over T + L days and Rev_naive over the T acting days. The pool drops instances under 1% of the median acting-day naive revenue. The check that an all-invalid reply scores below naive moves to slice_bias, at the design horizons, where it passes (largest R -0.197). T5.3 applies the same rule on real train-world instances, and S1 moves to 28 days if it fails there.

## Why

On this evidence 14 and 28 days cannot be told apart once the tail is in place, while the raw and tail_rule 14-day slices are biased. A 14-day step costs about half a 28-day one (A.5: 644 s against 1,288 s), so S1 gets twice the groups for the same GPU time, when only about 1.6 configurations fit the cap. Against it: half the rows per step, a larger tail share and a larger warm-start share; S2 keeps the 28-day horizon. The acting-day divisor does not weight instances by their tail length.

## How we would know it was wrong

T5.3's rule on real train-world instances puts a 14-day tail_naive interval wholly away from 0. Or S1 training on 14-day slices does not carry to S2's 28-day or the 180-day dev scores. Or many pool instances fall below the revenue floor.
