# D-0587: T2.8: in what form the ladder's analysis prints the short covers

- Date: 2026-12-29T16:50:39Z
- Actor: lead
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0585 lets the analysis print a group of short covers with five or more different items, and the total under a rule on what is left. The integrity-auditor cleared it before the run with three changes (event 5250). Nobody has seen a value of a group.

## Options considered

(a) D-0585 as it stands, with all digits; (b) the auditor's form

## Decision

(b), in addition to D-0585. A class that opens prints its number of items, sku_days and lost_units as whole numbers, lost_share in per cent with one decimal, and share_bound in whole per cent, with the words 'less than 1' below 1 per cent, also if it is none. The total prints sku_days, lost_units and lost_share in the same digits under D-0585's rule, and no share_bound as long as any class is closed. result.json, the log and the report hold the rounded figures and no others, nothing by world, seed or item, and no word on the stores or windows. The program decides by its own count, which may be larger than cover_split.py's. Tests on constructed rows: a closed class beside an open one, where the total has no share_bound, and a share below 1 per cent. The auditor sees the record before its first commit.

## Why

Nothing that P39 needs is lost: whether capacity binds on more or less than 1 per cent of the days is enough to judge D_cap, and the open table by whole class bounds the total.

## How we would know it was wrong

the G2 board needs a finer share than whole per cent to judge P39
