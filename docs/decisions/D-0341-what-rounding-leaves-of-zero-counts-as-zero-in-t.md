# D-0341: What rounding leaves of zero counts as zero in the confirmatory analysis, up to 1e-12 of the absolute values it comes from

- Date: 2026-12-28T03:55:40Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

7.2 speaks of ties between a flipped mean and the observed one. It says nothing of a difference that is zero but for rounding. Such a remainder has the same sign on many pairs, so 7.2's test takes it for a difference: before the rule, two identical arms came out ahead or behind in 25 of 2,400 constructed outcomes (docs/review_responses/T3.7b-expected.md, 10.2). prof-stats asked for a record (T3.7b r1, finding m1). The words are item X7.1 of T2.9b's text (D-0327, events 3148 and 3159), which waits for Hari's signature.

## Options considered

(a) No rule: two identical arms can be classified as different. (b) One absolute tolerance: it does not follow the size of the scores, so it cannot hold for NS and for raw profit alike. (c) A tolerance relative to the difference: it catches nothing, because the remainder is the difference. (d) A tolerance of 1e-12 relative to the sum of the absolute values that the value comes from, each pair first, then the mean over the pairs against the mean of their absolute values.

## Decision

(d), in one function for every mean over pairs (over_pairs, with settled and by_seed, analysis/confirm.py): estimates, levels of a curve, resamples, T_k, the table of points. For H4's condition 1 an estimate at most 1e-12 below delta counts as delta.

## Why

prof-stats' figures (r1, m1; 200,000 draws for each size): a filled-in episode comes back with an error of at most 3.8e-13 of the two scores at a profit near 1,000,000 and a gap near 1,000, and 3.8e-12 at a gap near 100; about 1e-16 where nothing is filled in. My recount on drawn numbers (scratch, nothing of the study, not to be cited): at most 1.4e-16 times the profit over the gap. The limit is passed only where the profit is more than about 7,000 times the gap times the sum of the two scores' sizes, first met at 9,173. Past it, two scores that are exactly equal, one of them filled in, can come out as different by that residue, and nothing else changes. Below it a real difference of 1e-12 of a score is hidden, which nobody would report. The rule can only turn a remainder into zero. Its one side effect, where all differences are as small as a remainder, is in event 3159.

## How we would know it was wrong

The dev-world output that T3.7a runs the code on has a pair whose profit is more than some hundreds of times its gap, or a comparison whose differences are all of the size of a remainder.
