---
name: lab-eval-stats
description: How this lab evaluates and reports policies. Covers normalised scores, seeds, interquartile means, bootstrap intervals, paired comparisons, performance profiles and small-sample language-model runs. Use when writing the analysis plan or analysis code, and when reviewing reported results.
---

# Evaluating and reporting policies

The details are fixed in `docs/RESEARCH_PROTOCOL.md`; where this page and the frozen protocol differ,
the protocol wins. This page is the reasoning behind it.

## The score

For arm `a` on world `w` with seed `s`, `J(a,w,s)` is total profit over the episode.

```
NS(a,w,s) = ( J(a,w,s) - J(naive,w,s) ) / ( J(oracle,w,s) - J(naive,w,s) )
```

- Same world and seed means the same demand draws for every arm (common random numbers), so the
  normalisation and all comparisons are paired.
- Do not clip. A score below 0 (worse than naive) or above 1 (above the "oracle", which signals a
  bug or a loose bound) is reported as it is and investigated.
- An episode that ends early (cash floor) keeps its profit at termination and earns nothing after.
  It is also counted in a separate survival rate. This rule is fixed before testing.

## Aggregation

- **Interquartile mean** of NS across all (world, seed) runs of an arm, with a 95% **stratified
  bootstrap** interval: resample seeds within each world. Also give the two-level version (resample
  worlds, then seeds) when claiming anything about worlds not in the test set.
- **Performance profiles**: the share of runs with NS at or above each threshold.
- **Paired differences**: `NS(a) - NS(b)` on identical (world, seed) pairs, with a bootstrap interval
  and the probability that `a` beats `b`.
- A per-world table with every arm, so nobody has to trust the aggregate.

## Seeds and budgets

- The number of seeds is set by a rule applied to the pilot variance, before any test run.
- Every seed that was run is reported. A seed that diverged is a data point.
- Each arm's tuning budget (attempts, compute, tokens) goes in a table in the paper.

## Language-model arms: few episodes

These arms run on a pre-registered subset of worlds and seeds because of cost.

- Compare them only on the shared subset, paired with the other arms' runs on the same pairs.
- List every episode in the appendix. With a dozen episodes, intervals are wide; say so, and do not
  describe a difference as established if its interval includes zero.
- Report invalid actions, refusals and early terminations as counts next to the score.

## Things reviewers will check

- Was the primary comparison named before the results existed?
- How many comparisons are reported? Say the number.
- Do the row counts in the tables equal the run counts in the ledger?
- Are learning curves shown per seed, and is anything called converged that is not flat?
- Is any exploratory analysis labelled as exploratory?

## Reading to verify before citing

Leads for literature-scout, not yet verified: Agarwal et al. 2021 on statistical practice for deep RL
(interquartile mean, performance profiles, the `rliable` library); Henderson et al. 2018 on
reproducibility in deep RL; Patterson et al. on empirical design in RL.
