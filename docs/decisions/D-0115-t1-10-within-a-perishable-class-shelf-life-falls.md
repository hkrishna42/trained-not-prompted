# D-0115: T1.10: within a perishable class, shelf life falls with the item's chain-wide sales rate by rank; T2.5a reports the P42 share in four cells, by assignment and by pack_min (prof-or T2.5 r1 M2, question 6)

- Date: 2026-12-24T00:55:32Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 15.3 P37 and L19: each item's class, then its shelf life uniformly within the class, from a hash of item_id, so shelf life is independent of sales rate. broekmeulen2019quantifying (verified, seq 566) Table 2: top-half sellers have 0.60 times the shelf life of bottom-half sellers. Independence puts short lives on slow movers more often than the source does, which inflates spoilage, the value of markdowns and of not stocking, and the share T2.5a's 20% rule reads (min(1, mu S / n) <= 1 - g, env_spec 7.1). No M5 data have been read.

## Options considered

(a) keep the hash assignment and have T2.5a report the share under both assignments; (b) class by hash as now, and within each perishable class shelf life by rank of mu_bar_i (P22, chain-wide, train data), slowest longest, spread evenly over the class's whole days; (c) the class itself by sales rate, the fastest perishables taking the short class

## Decision

(b). S_i = S_hi - floor(m (k_i - 1) / n_c), with S_lo..S_hi the class's days (P35, P36), m = S_hi - S_lo + 1, n_c the class's SKU count among the store's items and k_i the item's place in ascending mu_bar within its class, ties by SKU position; so the slowest item gets S_hi and every S_i lies in the class. Arithmetic at P37's defaults with 15 SKUs in a class: the slowest seven against the fastest seven give a mean shelf-life ratio of 0.59 (short, 3 to 7 days) and 0.58 (medium, 8 to 21), against the source's 0.60. T2.5a reports the P42 share in four cells: assignment by sales rate (nominal) or in hash order (the v1.0 rule), times perishable pack_min 4 (nominal) or 1. The 20% rule reads the nominal cell only; the other three are reported.

## Why

(a) keeps a mechanic the only verified source contradicts, in the direction that inflates the very share the 20% rule reads. (c) gives a ratio of about 0.34 (class means 5 and 14.5 days, arithmetic), far stronger than the source. (b) uses the same chain-wide train statistic as the pack rule, so it reveals nothing about a test window and gives each item the same shelf life in every world; it reproduces the source's ratio. A deterministic rank is stronger than the real, noisy relation (the slowest items always get the longest lives), so against the hash rule it lowers spoilage, the infeasible share and the value of markdowns and of not stocking. Which is nearer the M5 store is unknown; the four cells show how much each choice moves the share.

## How we would know it was wrong

A verified source shows shelf life independent of, or rising with, sales rate in US grocery; or T2.5a's cells show that the assignment, not pack_min, decides whether the 20% rule fires, in which case the paper reports both cells beside the share.
