# D-0121: T1.10 r2: P22 mu_bar_i is the item's mean daily sales per store, over the train stores' listed item-store-days in the train years, not a chain total (prof-or T1.10 r1 m-c)

- Date: 2026-12-24T01:13:21Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.10 r1 m-c: env_spec 1.1 names P22 'chain-wide mean daily sales of the item', while the cover arithmetic of P34, D-0114 and D-0115 reads mu_bar as sales per item-store-day, which is how both sources state sales (vandonselaar2007ordering: median about 1.5 a day per SKU, an item-store; broekmeulen2019quantifying Table 1: medians over item-store combinations). A chain total over the train stores would make every pack about six times larger. env_spec 5.3 already defines an item-store's mu_bar over its listed days. No M5 data have been read.

## Options considered

(a) a chain total of daily sales over the train stores; (b) the mean over the train stores' item-store-days, every calendar day counted; (c) the mean over the train stores' listed item-store-days (days the item has a price at that store), in the train years

## Decision

(c). env_spec P22: mu_bar_i is the item's mean daily sales per store: total sales over the train stores' listed item-store-days in the train years, divided by the number of those days. 'Chain-wide' means pooled over stores, not summed. P34's unit becomes days of mean item-store sales per case.

## Why

A case is a store's order unit, so its cover must be measured in one store's sales, as both sources measure it; (a) would make every pack about six times too large. (b) would count days before an item is listed as zero sales and shrink mu_bar for items introduced late. (c) matches env_spec 5.3's listed-day convention, so one quantity carries one meaning.

## How we would know it was wrong

T2.4 finds that listed days cannot be identified for the train stores, or T2.5a's cover report shows packs that disagree with the per-store reading.
