# D-0054: Protocol analysis plan v2: confirmatory tests are studentised sign-flip tests on per-pair mean differences; bootstrap descriptive only; no claim beyond the three test stores

- Date: 2026-12-23T03:00:34Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0037

## Context

T1.5 r1, prof-stats B1: the seed-within-world bootstrap that decided H1, H3 and H5 undercovers at 1-2 seeds per world (about 83% at 2). M2: the two-level bootstrap treats 12 clustered worlds (3 stores x 2 windows x 2 draws) as independent. M4: the pooled IQM over PPO training seeds can trim a failed seed away and is not a paired statistic. M6, M7, m3, m5: secondary count and wording, H1's detectable effect, Monte Carlo error, TOST. prof-rl major on the K rule.

## Options considered

(a) keep the stratified bootstrap with a small-stratum variance correction; (b) decide on a store-level cluster bootstrap (3 clusters); (c) a studentised sign-flip test on pair-level paired differences, conditional on the test worlds and the frozen arms; statistic: difference of IQMs, IQM of paired differences, or mean of paired differences; PPO per-pair value: pooled over seeds or the per-pair seed mean

## Decision

(c) with the mean of paired differences d_p = NSbar(a,p) - NSbar(b,p), where NSbar averages a trained arm's seeds within the pair. Exact over all 2^n sign vectors when n <= 16, otherwise 100,000 vectors from default_rng(20261223), rerun with 20261224 to flag Monte Carlo-unstable results. Intervals by test inversion. Bonferroni within families, none across. At 6 pairs H1 stays confirmatory (min p 1/64 < 0.025), H3 and H5 become descriptive. A sentence about the training procedure also needs the Student-t interval over the 10 per-seed values. Two-level bootstrap dropped; no claim about stores outside the test set; per-store table. Stratified bootstrap (B=20,000) kept for descriptive summaries only, with a coverage warning on P_LLM. Secondary results never say 'ahead' and the paper counts them. Equivalence by TOST at the family's alpha. H1's minimum detectable difference recorded at T4.4 end. Missing episodes: complete-case plus NS=0 and arm-minimum imputations. docs/RESEARCH_PROTOCOL.md sections 0, 1, 7.

## Why

Under the stated symmetry null the sign-flip test's error rate is exact at any number of pairs or seeds per world, which no bootstrap variant gives at 1-2 replicates; studentising keeps it asymptotically valid for mean-zero asymmetric differences. Pairs are independent given worlds and frozen arms because shocks are keyed per seed (env_spec 13), LLM replies are sampled independently, and protocol 4.7 forbids carry-over. The mean of paired differences is paired, has a one-sentence meaning, and uses the same per-pair seed mean as P(a>b). Three stores cannot support any interval about other stores, so no such claim is made.

## How we would know it was wrong

The analysis code's null-data test (7.7) rejects more often than alpha beyond Monte Carlo error; or test inversion gives a set that is not an interval often enough to confuse readers; or reviewers judge that the conditional-on-policies scope hides training-seed variance that the T_k rule does not capture.
