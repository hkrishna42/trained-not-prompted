# D-0100: Episode record carries each SKU's expected static profit at each grid index (true parameters, stock not limiting) for protocol S13; the sold-out flag is 1 on days that open with no sellable stock

- Date: 2026-12-23T05:37:12Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Ledger seq 520. Protocol 7.5 S13 needs Gamma_{i,w}, the static gain over list in money, from true parameters on test worlds. Spec 14.4 gives true parameters only to the three reference arms, 14.7 serves test worlds only to official test runs, and 14.3 recorded source, r and shift factor but not the demand path. S13 therefore had no defined route, and ad hoc code would read the sealed configuration outside the loader. Separately, soldout_hist at zero opening stock was defined only by vacuous truth.

## Options considered

Route: (a) a 14.3 field written by the simulator; (b) a separate official run, not an arm, that loads test worlds; (c) the oracle's privileged run logs it. Sold-out flag at zero opening stock: (a) 1; (b) 0

## Decision

Route (a). Per SKU, once per episode, static_profit[j] = sum over days 0..T-1 of (p_ij - c_i) E[D_it(p_ij)] for each grid index j in [lo_i, hi_i], null outside. It uses the true c and lambda, with the Lambda_max cap and any shift factor. E[D] is the family's mean: lambda, or (1 - pi) lambda. No inventory cost enters. It is computed at reset and depends on the world only. S13 reads it from naive's official test episodes. Sold-out flag (a).

## Why

Route (a) adds no reader of the privileged channel and no run. The simulator already holds the parameters, and the record already carries demand and r to metric code only; the arm view exposes no record (14.5). (b) adds a test-world run that is not an arm, which check C14 and the once-per-arm rule do not cover. (c) makes a reference quantity the output of an arm. The field also lets T2.2 test section 16 item 7 directly. Sold-out 1 at zero stock: sales then equal the sellable stock (0), and demand is known only to be at least 0. So every consumer (H*'s estimation days, pto's censoring, the text wrapper) must treat the day as censored, not as a zero of demand.

## How we would know it was wrong

A T2.2 test finds that static_profit differs from a brute-force mean over shocks with unlimited stock; or a static check or red-team probe finds an arm's path to the record; or a consumer is found that needs zero-stock days flagged 0.
