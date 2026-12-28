# D-0497: Counts of items inside a group of one to four SKUs are closed too; what is already public is named as a departure from D-0329

- Date: 2026-12-28T17:20:30Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

On 28 December the item check stopped the commit of T2.4's second counts record (R-20261228-171337-0134dd), because it gives a number inside a group of three SKUs. The integrity-auditor had cleared that record and the report's third version (event 4535) and withdrew it (event 4544): D-0409 and event 3917 let the number of items with a property stand within a group of five items or more, and of a group of one to four D-0329 leaves its name and its number of items and nothing else. The same ruling finds that the first counts record (R-20261228-160351-3886cc, D-0480, cleared in event 4432) and the second version of the report that prints it hold numbers of that kind for the two small sources, and a number of SKUs that are data in both fits from which such numbers follow by class. Both are in the public repository since this afternoon. The check did not see them, because it sees a small group only where its size stands under the key items in the same object.

## Options considered

(a) Keep the numbers and give the check a narrow rule for counts of items inside a small group. (b) New runs whose record and page hold no number of a property inside a group of one to four items; the two records of 17:13 UTC stay out of git; the older ones, which cannot be called back, are named here as a departure. (c) Rewrite the public history.

## Decision

(b), as the integrity-auditor ruled in event 4544. 1. The new counts record gives how many of the 24 precise SKUs at the inelastic edge rest on their department, as a count within that group of 24. How many of the 33 do is left out everywhere. 2. The new record and page do not repeat the older numbers of the two small sources, nor the number of SKUs that are data in both fits. They give 24 of the 33, 28 of the 39 outside the band, and in words that most of the 11 data SKUs are data in both. 3. R-20261228-171337-0134dd and R-20261228-171351-21c5f7 go on the list of runs whose folder never goes into git. The check and its list of runs that were looked at stay as they are. 4. THE DEPARTURE from D-0329, for the record: the first counts record and the second version of the report are public with counts of items inside groups of two and four SKUs, and event 4539, my note, says in words two numbers that point 1 no longer lets stand together. The auditor finds in them no sale, price, date, unit total or fitted value and no item's name; they keep to Hari's answer in event 701 and to D-0307. Hari is told with the next batch. 5. Every text that is still to be written keeps to points 1 and 2, item U22 of T2.9c's page included. 6. D-0480 and D-0493 stand but for these numbers. A record with counts of items is looked at by eye for groups of one to four, whatever its keys are called.

## Why

The rule is the lab's own and was there first. The number that caused the stop is not needed: prof-stats asked for which SKUs the caveat holds, and the count within the 24 answers that. A rule of the check that is loosened on the day it stops its author would be worth nothing. The fault was shared: D-0480 said that such counts may stand, the lead ordered them and accepted the auditor's word without holding them against D-0329, and the auditor cleared them. Rewriting history is forbidden, and it would not call back what others may have copied.

## How we would know it was wrong

Somebody works out a sale, a price, a date, a unit total or a fitted value of one item from the counts that are already public, or the new record and page let one of the closed counts be found by subtraction. Then Hari decides what is taken down.
