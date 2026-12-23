# D-0049: env spec: two robustness options in the mechanics, a share of shoppers who pick the freshest unit and a constrained pricing regime; whether they are run is the protocol's

- Date: 2026-12-23T02:43:58Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r1 M3: one price per SKU per day plus FIFO picking understates both spoilage and the value of markdowns, and moves the ranking between order-only and price-and-order policies. M4: free daily repricing on all SKUs, above list included, is implausible for an everyday-low-price grocer; asks for a pre-registered plausibility threshold or a constrained-pricing variant. Under D-0043 the spec owns mechanics and the protocol owns which runs happen.

## Options considered

(a) list both as limitations only; (b) add the mechanics as options with defaults that leave round 1's store unchanged, and ask the protocol to register (or decline) the runs and the plausibility threshold; (c) make the constrained regime and mixed picking the defaults

## Decision

(b). P43, the share of each day's sales taken newest-first, phi: default 0 (FIFO), range 0 to 1. P47, the pricing regime: default free; 'constrained' clips every price to at most list and lets a non-perishable SKU change price only on the first day of the M5 week (calendar wday 1); perishables may mark down on any day. Cohort-specific prices (stickering near-dated units) are not modelled and stay a limitation.

## Why

(a) answers neither finding. (c) changes the store that PLAN.md and protocol section 2 describe, after the protocol was written against it. (b) costs a few lines of mechanics, keeps one frozen simulator able to run the checks, and leaves to the protocol the choice of runs, thresholds and wording.

## How we would know it was wrong

The protocol declines both runs, in which case the options are unused and the paper lists L3 and L7 as untested limitations; or a run shows the ranking of arms flips between regimes, which the paper must then report.
