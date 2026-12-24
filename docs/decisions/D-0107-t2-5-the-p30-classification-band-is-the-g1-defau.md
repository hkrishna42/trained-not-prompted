# D-0107: T2.5: the P30 classification band is the G1 default (perishable 0.25 to 0.45, non-perishable 0.15 to 0.35), recorded before T2.4 reads any M5 sales

- Date: 2026-12-24T00:20:59Z
- Actor: calibration-analyst
- Session: S-0001
- Task: T2.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 5.2 step 0 (G1-candidate spec, sha256 2626e621) and protocol 3.5 and 10.1: the band that classifies elasticity sources must be in the ledger before T2.4's first registered run that reads M5 sales. T2.5 may replace the G1 default only by a decision whose inputs are verified sources and which states the mapping from source to band. No M5 data has been downloaded (T2.1 waits on Q-020), no elasticity output exists, and no analysis of price response was used. Inputs, all read 23 Dec 2026: census2026artsgmper (store-wide gross margin as percent of sales, 2011-2016: grocery stores NAICS 4451 26.6 to 27.7; warehouse clubs and supercenters 452311 21.4 to 24.0); agmrc2024margins (suggested department targets: grocery 25, frozen 30, dairy 30, produce 40-45, meat 28-30, deli 40, bakery 55; and rural-store recommendations grocery and general merchandise 24, meat 27, produce 34, dairy 25); southeastresearch2018autaugaville (the primary of those recommendations). Memo: docs/T2.5_operating_parameters.md.

## Options considered

(a) keep the G1 default; (b) narrow the perishable band towards the fresh-department targets, e.g. g_lo 0.27; (c) lower both bands towards the supercenter store-wide margin; (d) raise perishable g_hi to 0.55 to cover the bakery target

## Decision

(a). Mapping: perishable class = fresh departments (dairy, meat, produce, deli, bakery), targets 25 to 55 percent, all but bakery inside [0.25, 0.45]; non-perishable class = grocery and frozen, 24 to 30 percent, inside [0.15, 0.35]; the store-wide figures 21.4 to 27.7 percent lie inside both bands. P30 keeps the label ASSUMPTION, since its values are not taken from a source; the three refs are recorded as supporting evidence. Every T2.4 elasticity run records this decision's seq as the band's record.

## Why

The sources are targets and recommendations for small rural stores, and store-wide averages of whole firms across all departments. None measures margins by perishability for a chain. They agree with the default without fixing its edges more tightly, so moving an edge on them would claim a precision they lack, and every edge also moves the Lerner elasticity band 1/g. The 55 percent bakery figure is one target from a commercial article, and P30's sensitivity range already reaches g_hi 0.55. No source supports lowering the food bands to a supercenter's store-wide margin, which includes general merchandise.

## How we would know it was wrong

A verified measurement of US grocery gross margins by department or by perishability puts a class's typical margin outside its band; or T2.4's report shows the simulated store's sales-weighted book margin far from the Census 2011-2016 figures. Either would then be handled as a deviation under protocol 12, never by a quiet change.
