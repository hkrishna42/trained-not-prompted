# D-0300: T3.1: how the runner reads unstocked_sku_days_by_class from the episode record, and on which store 13.5's clause is tested

- Date: 2026-12-27T19:09:05Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Amendment item B1 (docs/review_responses/T1.11-amendment-1-draft.md, B1.6 and B1.12) gives the runner a new field: for each shelf-life class, the SKU-days that begin with nothing on hand and nothing on order and on which the arm orders nothing, the same for every arm. The text leaves five things open: at which moment of the morning the two quantities are read; what is on order on day 0; whether the order is the one asked for or the one accepted; whether the value comes from the episode record or from what the arm saw; and on which store the test of 13.5's clause plays (each such SKU-day of heuristic is one its case rule refused). B1 is not in the protocol until Hari approves it, and this decision changes no text of B1.

## Options considered

Moment: before the morning's deliveries, after them, or on hand after them with on order before. Order: asked for, or accepted. Source: the record with the world file, or the observations, which would be one more exception in 5.1. Store for the clause: the lab's development configuration, or a store built to be hardest for the clause within the default ranges.

## Decision

(1) Moment: units on hand plus units on order as the arm sees them, after the morning's deliveries and before its own order (env_spec 3 and 6). The moment changes no count: a delivery only moves units from on order to on hand, so the sum is the same before it, and the same as at last night's close after write-offs. (2) Orders in transit when day 0 begins are on order (env_spec 8 step 5). (3) Orders nothing means the arm asked for 0 cases. The accepted order gives the same count, because at position 0 the room is the whole capacity, which is at least one case (P40; the loader refuses n_min under 1). (4) Source: the record. The position at the start of day t is the opening stock, plus the arrivals of days 0 to L - 1 (what was in transit), plus, over the days before t, order_placed times the case pack less sales and write-offs, with the loaded world's true lead time and case pack, as the runner already takes its true unit cost. The record does not show what was due after its last day, so an episode shorter than a lead time is refused. (5) Form: one whole number for each of the three classes, like the received and spoiled units beside it. U_c is that number over the class's SKU-days, which order_clips_by_class holds. Every day counts, the first and the last included. (6) The clause's test plays attempt 0 for 180 days on 50 SKUs that sell 0.05 to 15 a day, every perishable at P30's lowest margin and with a life at an end of P35's or P36's range, so that 4.10's lowest critical ratio, 0.4995, is met at every rate, and half of them with very erratic demand. What the case rule said is read from the plain second version of the class, not from the arm.

## Why

The moment is free, so I took the one the arm decides at, which a test can check against the observations. Read from the record, the field stays what 5.1 says every value is, needs no new exception there, and anyone can rebuild it. (6) is where the clause is most likely to fail within the default ranges. I looked for a counterexample and found exactly one way, now a test of its own: the critical ratio is at or below 1/2 (margin 0.25 and a 3-day life) and the whole department sold nothing on the weekdays of today and tomorrow on any remembered day. The reorder point is then just under 0, and nothing is ordered although a case pays. In scratch searches this happened only in departments of one or two SKUs with very erratic demand, and never on the full-size store.

## How we would know it was wrong

On any world or arm the count differs from one made from the observations the arm acted on. Or a SKU with nothing on hand or on order asks for a case and gets none. Or the clause's test fails: then the clause goes and the test stays (B1.12). Or a department in T2.6's worlds holds so few SKUs that two weekdays without a sale are likely: then T3.3a checks the clause on the pilot's own pairs before 13.5's sentence is printed.
