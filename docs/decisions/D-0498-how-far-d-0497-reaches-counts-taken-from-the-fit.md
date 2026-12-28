# D-0498: How far D-0497 reaches: counts taken from the fit's closed files or from recorded sales, not counts of simulated play

- Date: 2026-12-28T17:26:34Z
- Actor: lead
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0497's title speaks of counts of items inside a group of one to four SKUs without a limit, while its context and its points are about records and texts made from the fit. The author of T3.3e found three counts in analysis/pilot.py that the title could reach. One of them, the number of SKU-pairs, is asked for by protocol 8.9 and allowed by D-0442 (2). The integrity-auditor ruled on all three in event 4558.

## Options considered

(a) Close every count inside a small group, whatever it is made from. (b) Close only what comes from the fit's closed files or from recorded sales. (c) Judge each program by itself.

## Decision

(b), in the auditor's words: D-0497 holds wherever the small group or the property counted in it comes from the fit's closed files or from recorded sales; counts made from simulated play or from the planner's plans on drawn worlds follow D-0307 and D-0442. The first case holds in every file, also in an analysis of simulated play that splits by a label of the fit, such as the source of the elasticity. The second opens nothing by itself: a figure of a small group stays closed, and D-0419 (3) still closes the count of plans without a markdown. D-0442 (2) stands with its three conditions; of the reasons behind it in event 4150, point 3, two are withdrawn (event 4558).

## Why

A recorded fact about one to four products cannot be called back once it is public, while the planner's plans on drawn worlds are no recorded fact. Closing the counts of 8.9 would hide from a reader that a mean price moved because of the planner and not because of the shift, which would lean towards us, and the protocol asks for them.

## How we would know it was wrong

Somebody works out a fitted value, a sale or a price of one item from such a count on a constructed store, or Hari reads D-0307 as covering every simulated count that rests on few items.
