# D-0090: Protocol v1.4 analysis and reporting: H2's prior corrected; H2's sensitivity recorded before T3.7; a uniqueness key for official episodes; scope cuts only before their campaign's first run; abstract sentences at 97.5% with the split outcome; no long-horizon claim; Hari's acceptance a freeze condition

- Date: 2026-12-23T04:33:11Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0077

## Context

G1 r1. prof-advisor B2 (and D-0079): the H2 prior misread gym-invmgmt. prof-stats M1: no sensitivity record for the primary hypothesis. prof-rl M3: nothing told a retry from a second look. prof-stats M2: cuts had no timing rule. prof-stats m1, m3, m4; prof-advisor M2 (long-horizon), M3 (Q-020); integrity-auditor M2 (Hari's acceptance) and minor (D-0062 citations); prof-stats B1 (T3.7a and T3.8 texts).

## Options considered

Prior: correct in place vs delete. H2 sensitivity: none vs MDE and TOST power from dev pairs. Retry: harness only vs a uniqueness key with a prior ledger note. Long-horizon: register a lookahead check vs drop the claim.

## Decision

Everything in D-0077 stands, plus the following. H2's prior: blind planners trail the best learned policy in gym-invmgmt and only the informed one beats it, which is the analogue of our oracle; field DRL beats incumbents; structured single-item heuristics are often near-optimal; StoreBench bears on H5. 7.8 records H2's MDE (about 3.08 sigma_d / sqrt(120)) and TOST power at delta from S7's 30 dev pairs before T3.7, as functions of sigma_d, on 12's not-a-deviation list. 7.1's uniqueness key: one completed official episode per (arm, world, eval seed, training seed, regime, variant, shift level), unless a retry's ledger note citing the failed run and its 10.4 cause preceded it; otherwise it is a second look and never used. 10.9: a cut that removes confirmatory status, a family, a seed set or an arm is decided only before its campaign's first official run. 13.2: intervals are 97.5% at H2's alpha; the split outcome sentence; H4a's sentences carry RQ3 when H2 fails; the not-distinguished sentence prints H2's sensitivity. 7.5: alpha is per direction, and counts are of comparisons. 7.6: no long-horizon claim; the store is '50 independent single-item pricing-and-ordering problems over 180-day episodes'. 14: Q-020 (1) and (3) should be answered before the freeze. 15: Hari's signed acceptance of D-0071, D-0079 and D-0072 is a freeze condition. D-0062 is cited as carried by D-0077. 7.7 names T3.7a and the T3.7a and T3.8 texts Q-024 should give. The header states D-0080.

## Why

Each closes a G1 finding without changing a hypothesis's test: the prior is now what the cited table shows; the primary hypothesis gets the same design context as H1; the uniqueness key makes 'once per arm' checkable; the timing rule stops a cut from reading run outputs; dropping 'long-horizon' avoids a claim the independent-SKU store may not support.

## How we would know it was wrong

The dev pairs give a sigma_d so unlike the test pairs' that the recorded MDE misleads (the paper prints both); or a legitimate retry's note is missed by the analysis (the key lists it as an exception).
