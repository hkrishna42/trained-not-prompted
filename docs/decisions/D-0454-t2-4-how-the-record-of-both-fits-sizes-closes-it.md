# D-0454: T2.4: how the record of both fits' sizes closes its small groups, and what it shows of D-0445's trigger all the same

- Date: 2026-12-28T15:02:05Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0445 (points 2, 3 and 7) wants both fits' plain sizes, the ratio of c, the ratio of the means, three pairs of shares and the trigger's answer 'through fit.published'. fit.published closes one small group alone, unless the table is called by_class, by_dept or by_rests_on (then all rows close) or by_kind (then the whole table). The rows by units a day and by D-0445's three groups are new names. One to four items in such a row are likely: few of the 50 SKUs sell 4 a day or more, and few fast perishables may have a ratio of 1.10. No recorded sale has been read.

## Options considered

Rows of quantiles: (a) a small row closes alone; (b) all rows close with it. Shares: (c) a share closes if one to four items are in it, or outside it, or are what two open shares leave over; (d) all three shares close together. The answers (does the trigger fire, do the faster perishables pass a limit by themselves, are more of them fast than slow): (e) always shown; (f) closed with the shares. Where it is made: (g) in analysis/fitted_dispersions.py, one program and one record for all sizes; (h) in a program of its own.

## Decision

(a), (c), (e) and (g). The record gives no number of item-stores by row. The share of the faster perishables names a third kind, the perishables with a ratio below 1.10, because their share is what the other two leave of 1. Under the negative binomial the plain size is k itself, so the record has both fits' plain sizes whatever the family.

## Why

(a): quantiles do not add up, so a closed row cannot be worked out from the open ones; numbers of item-stores would, so they are left out. (b) would lose the slow rows, which D-0445 is about, whenever few items sell fast. (d) would lose the trigger's two shares whenever one to four fast perishables have a ratio of 1.10. (e) follows D-0439: a trigger that cannot be read is none, and each answer is a yes or a no and no item's value. (g): prof-stats asked for it there (event 4186, 2d (i)).

## How we would know it was wrong

a value of a closed row can be worked out from what stands open, or the integrity-auditor rules that one of the three answers is a figure of a small group; then that answer goes to the lead only.
