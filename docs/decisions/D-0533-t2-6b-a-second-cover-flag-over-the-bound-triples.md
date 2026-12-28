# D-0533: T2.6b: a second cover flag over the bound triples only, and one SKU's figures printed rounded

- Date: 2026-12-28T22:27:46Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

P07 fires on any SKU's cover under 10 days unshifted. A capacity can lie under 10 days of true demand because the prehistory was quiet, with no bound at work, which Q_max cannot cure. cover_min_days and the ends of ratio are one SKU's figures, and a bound capacity over an exact cover gives back its fitted mean demand (event 4337, D-0490). Asked by the lead before any number of the study was seen.

## Options considered

Change P07's cover test to bound triples only; keep it literal and add a flag beside it. Print the figures in full; round them; leave them out.

## Decision

cover_min_days, cover_below_10_days and p07_fires stay as they are. New flag cover_below_10_days_where_bound, false if nothing is bound. If p07_fires is true through the cover alone and this flag is false in both families, the decision on P07 may keep 64 and says why. Printed: cover_min_days with one decimal, every figure under ratio with two; all flags are taken before the rounding.

## Why

The text of P07 is literal, so what fires is not changed; the flag shows whether Q_max is the cause. Rounding keeps the range and blunts the way back to one SKU's demand.

## How we would know it was wrong

A reviewer works a single SKU's fitted value out of the rounded figures, or a capacity that is short because of Q_max is not counted as bound.
