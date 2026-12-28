# D-0500: The sources of the elasticity are not split by shelf-life class in any new text: two rows, data and all others

- Date: 2026-12-28T17:33:49Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Section 6.1 of the calibration report, in every version so far, gives for each source of the elasticity its SKUs by shelf-life class, and the open record of the fit (R-20261228-151524-51529e, public) has the same tables. Two sources hold fewer than five SKUs. The integrity-auditor ruled in event 4570 that such a row may hold its size only, that the row of the inelastic edge closes with it because the rest could be worked out, and which places of the open record fall under D-0497. env_spec 5.2 asks for one row for P11 and one for P27, each with its SKUs by class; protocol 13.1 asks for every source by class.

## Options considered

(a) Keep the table, because the numbers are public already. (b) Close the rows of the small sources only; then they follow from the other rows and the class sizes. (c) Two rows by class, data and all other SKUs together, and the five sources with their sizes only.

## Decision

(c), as event 4570 has it. A row by class is printed if both rows have five SKUs or more. Section 9's column 'Above zero' gives the number over all SKUs and not by class. The tables by class in the fit's open record, and the further place that event 4570 names, belong to the departure that D-0497 records: the frozen code is not changed, the record is not called back, no new text repeats them, and Hari is told with the next batch. The check on the worlds (T2.6e) runs frozen code that copies these same numbers; its record may hold them, since they are public already, and no text repeats them. That 13.1's split by class is not reported for every source becomes a row of the deviations table (T7.1a); only Hari can open it.

## Why

The numbers name no sale, price or fitted value, but they narrow down which items are meant, and a rule that stops at what is already public would end with the next record. (b) hides nothing. env_spec's own two rows say what a reader needs: how many SKUs of each class have an elasticity from the data.

## How we would know it was wrong

Somebody works out the class of an item of a small source from the new report alone, or a reviewer shows that a claim cannot be judged without the split of every source.
