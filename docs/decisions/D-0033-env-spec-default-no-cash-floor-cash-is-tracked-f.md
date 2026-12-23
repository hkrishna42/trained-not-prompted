# D-0033: env spec default: no cash floor; cash is tracked for the cash identity but not observed (pending T1.5 and prof-or)

- Date: 2026-12-23T02:20:06Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol section 2 leaves the cash floor [open], to be decided with prof-or; the spec needs a termination rule now. A floor adds bankruptcy as an outcome. docs/related_work.md reports that in RetailBench only 2 of 7 models last the 180 days, so survival can dominate a profit comparison. A store inside a chain does not go bankrupt on its own. Observing cash would also reveal the true unit cost, which D-0032 keeps hidden for the cost family.

## Options considered

(a) no floor, cash unobserved; (b) floor: initial cash C0, episode terminated when end-of-day cash < F, cash observed; (c) no termination but a penalty on negative cash

## Decision

(a) as the spec default. (b) is written out in docs/env_spec.md section 9 so that a superseding decision can switch it on without redesign.

## Why

Normalised profit (protocol section 5) is the primary metric; a floor would make it partly a survival score and couple days through cash, which the base-stock and planner baselines do not model. (c) invents a cost with no data behind it.

## How we would know it was wrong

T1.5 or prof-or adopt a floor; or the board judges unlimited working capital implausible for the store modelled; or a trained policy builds stock to levels no store could finance (red-team check at T2.9 and T3.9).
