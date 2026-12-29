# D-0601: The second analysis of the ladder prints no sku_days for any group of short covers

- Date: 2026-12-29T17:26:05Z
- Actor: lead
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0587 fixed the printed form of the short covers with sku_days in it. The author of T2.8 found, before any run, that sku_days divided by the 180 days is an exact number of cases, and that the public count run then gives the number of cases set aside. The integrity-auditor withdraws the clearance of this field (event 5315). Nobody has seen a value.

## Options considered

(a) leave sku_days out; (b) round it; (c) count only the cases of the count run

## Decision

(a): sku_days is printed for no class and not for the total, in the record, the log and every page. The rest of D-0587 stands. A test holds that no group has the field.

## Why

With so few cases rounding hides nothing, and another set of cases would change the question behind P39. The shares, the lost units and the number of items are enough for that question.

## How we would know it was wrong

the lost units and lost share that stay turn out to give the number of cases back in some other way; the auditor sees the record before its first commit
