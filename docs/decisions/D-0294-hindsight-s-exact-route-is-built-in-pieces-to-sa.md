# D-0294: hindsight's exact route is built in pieces to save memory, with identical output, before the cited runs

- Date: 2026-12-25T17:10:14Z
- Actor: lead
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Measured by T3.3's author (scratch): one level of the final lead_time check at d_L +6 reaches a peak footprint of 14.7 GB on a 16 GB machine. The burst is refmip._exact (D-0211, route 2), 13.3 GiB on SKU 34 and 13.2 GiB on SKU 23, because a day's successor rows are built all at once before duplicates are removed. The oracle's own choice of plan peaks at 0.88 GiB. macOS killed one superseded run under memory pressure today (R-20261225-093126-722ed5). hindsight also plays every shift level of shift-v1 in the official campaign, so the same burst would come back there, on each of those episodes.

## Options considered

(a) no code change: run lead_time serial and alone, and later every long-lead-time hindsight episode alone too; (b) build and de-duplicate each day's successors in pieces, same states in the same order, same transition count and limit, so the same result; (c) a memory-based cap on route 2, which changes which SKUs get the exact value.

## Decision

(b), once, in refmip._exact only: the forward layers and the backward step work through the states in pieces. DP_WORK, the count made before a layer is built, the routes and their order, MARGIN and the solver settings stay as D-0211 has them. It is accepted only if the output is exactly equal, not nearly: bound, dual, incumbent, method, status, prices and orders, in a unit test against the one-piece path and against the per-SKU hindsight values already on file in R-20261225-142856-f8b251 and R-20261225-140621-b140b4. If it is not exactly equal, or the peak does not fall well below today's, the change is dropped and (a) applies. The peak footprint per hindsight episode at each lead-time level is reported, for planning the campaign.

## Why

The output does not change, so no reviewed argument changes, and round 2 can check the equality. It is cheap now and costly after the first official run. Under (a) a long-lead-time hindsight episode must run alone on this machine, in the campaign as well. Memory pressure can also slow the solver, and its 600 s safety limit is wall time, so a crowded machine could change a bound; (b) removes that risk at its source. (c) would change the bounds for a computer's sake.

## How we would know it was wrong

any hindsight value, method or plan differs from the one-piece code on the same SKU, or an SKU falls back to route 3 that did not before; or the peak footprint at d_L +6 stays above about 5 GB per process.
