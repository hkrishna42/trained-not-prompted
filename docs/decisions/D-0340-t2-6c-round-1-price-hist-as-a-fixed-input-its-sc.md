# D-0340: T2.6c round 1: price_hist as a fixed input, its scope, and the rows of the operating file that are held to the code

- Date: 2026-12-28T03:03:02Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats' first review: where a department allows the list price only, every price of the history is 1.0 for every action sequence, and the list of fixed inputs left that out (major). Rows P01, P08, P21 and P37 could change in both files and nothing would follow them (minor).

## Options considered

Scope of price_hist and price_range: (a) position, always; (b) every position, if all departments should end with one range. Rows: (a) compare those whose number the shared code has typed in; (b) also those that say a rule or a nominal value in words, P06, P27 and P50 to P54.

## Decision

Scope (a), with all H columns and the value 1.0 at such SKUs and none at the others. Rows (a): P01, P02, P08, P21 and P37 must be what m5.py and rules.py have, or the inputs are refused.

## Why

Protocol 4.3 says that inputs which depend on the data, and the histories, are never in C under the shared layout, and an allowed range comes from the data. A layout by position gets what it needs from the entry. P06 cannot mislead a world, since check_world refuses any grid but storegym's; P27 is what rules.source_of does, and check_inputs holds every SKU to that; P50 to P54 are the shifts' nominal values, and a world without a shift has none.

## How we would know it was wrong

prof-rl reads 4.3 so that a range which all departments share belongs in C, or a change of P06's or P27's text is meant to change a world and does not.
