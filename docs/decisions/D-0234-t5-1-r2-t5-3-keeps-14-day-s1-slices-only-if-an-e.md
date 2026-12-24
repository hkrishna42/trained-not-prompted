# D-0234: T5.1 r2: T5.3 keeps 14-day S1 slices only if an equivalence test against 180 days passes, margin 15%, on 36 train worlds x 10 seeds

- Date: 2026-12-24T21:45:11Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0233

## Context

The lead's review of 49b174c. D-0233's rule ('reopen 14 days if both tail_naive intervals include 0') is easier to pass the fewer seeds it uses, because a wide interval always includes 0. D-0233 had T5.3 re-apply that rule on real train-world instances. The synthetic run stands as it is (R-20261224-212457-1f5a54), and its weakness is stated in the memo. Also from the review: the synthetic measure divides each seed's gaps by that seed's revenue before summing, so it is only nearly divisor-free. The power estimate below is arithmetic on that run's 14-day tail_naive 90% intervals, [-0.164, +0.195] and [-0.166, +0.220]: se at 10 seeds = (0.220 + 0.166) / (2 x 1.645) = 0.117.

## Options considered

(a) Keep D-0233's 'interval includes 0' rule for T5.3. (b) An equivalence rule like protocol 4.3's cross-check (TOST at 0.05): 14 days kept only if both 90% intervals lie inside a margin fixed now. (c) Drop 14-day slices without testing.

## Decision

(b). The test runs in T5.3, before any training spend, as a registered CPU run on train worlds. Instances: all 36 train worlds, one 5-SKU subset each drawn by h(sft-equiv, world_id), window from day 0, with D-0233's own-key and tail rules. Seeds 400 to 409, so 360 (instance, seed) units. The comparison is the same subset over its 180-day window. Policies: canonical, over x2, over x3 and naive, as slice_bias. Statistic, fully divisor-free: for policy k and horizon T, dev = (sum dJ_k(T) / sum dJ_naive(T)) / (sum dJ_k(180) / sum dJ_naive(180)) - 1, with dJ = J_policy - J_canonical summed over units, no per-unit divisor. Interval: 90% percentile, from 4,000 two-level bootstrap resamples (worlds, then seeds within). Margin: 0.15, fixed now. S1 is 14 days if both policies' 14-day intervals lie inside (-0.15, +0.15). Otherwise S1 is 28 days if both 28-day intervals do. Otherwise neither horizon is shown equivalent: no training spend on this curriculum, and T5.3's memo proposes a new decision. An interval that crosses a margin counts as not equivalent. A rerun needs a recorded bug fix, as protocol 4.3 requires, and all attempts are reported. Everything else in D-0233 stands.

## Why

Equivalence has to be shown, not merely not refuted. The margin of 0.15 lies well below the raw 14-day slice's measured biases (+32% and +53%) and at about the raw 28-day slice's (+12% and +15%), which round 1 accepted as a horizon. So 14-day slices are kept only if they are shown no less faithful than that. Power, an estimate: se = 0.117 x sqrt(10/360), doubled for between-world heterogeneity = 0.039; power = 2 Phi(0.15/0.039 - 1.645) - 1, about 0.97 at a true deviation of 0, and about 0.82 at 0.05. The test uses scripted policies on CPU, so the count costs no GPU money.

## How we would know it was wrong

The interval widths on real instances are much wider than estimated, so the test is underpowered and fails for lack of data. Or 15% turns out too loose: S1 passes, yet training on 14-day slices fails to carry to 28-day or 180-day dev scores.
