# D-0405: T2.10a's count stopped on a program error before any fit: rates.py is repaired and the count starts again with new seeds

- Date: 2026-12-28T10:02:07Z
- Actor: lead
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The count of 600 simulated sets (R-20261228-094231-6176fa, started 09:42 UTC at 2ca03a0c5335db1f64560ab0b1c4cce3eb348f73) ended at 09:59 UTC with exit 1: ValueError, ('FOODS_1_006', 'SIM_TX_1') is not in list, analysis/realism/rates.py line 124, in make(). As the lead reads it, an item that sold on fewer than a tenth of its days was left out by m5.choose_items, as protocol 3.4 wants, and the loop over the set's stockouts looked it up all the same. 200 nb and 21 zinb sets had been made and sized; no fit, no verdict, no mark. run-operator read the log with its numbers masked; the folder holds only stdout.log. Event 3837 fixed beforehand that a change of rates.py after this count means a new count with new seeds under a decision, and section 4 of T2.10a-definitions.md says the same of a repair.

## Options considered

(a) Repair rates.py and start again with the same seeds, because nobody has seen a figure. (b) Repair it and start again with new seeds, as event 3837 and the definitions say. (c) Catch the error for each set and count such a set as one without a result. (d) Change the sets so that no item can be left out.

## Decision

(b). The repair passes over the stockouts of an item that is not among the chosen ones, with a test that is red without it, and repairs any other place where the same cause can stop the program. Each of the three first seeds of the count moves up by 3,000 (20273001, 20274001, 20275001); nothing else in rates.json changes. The first part of the program is tried on the old seeds first, as scratch. prof-stats reads the change before the new count starts. The report names both counts, the first as stopped before any fit.

## Why

The old seeds would do no harm, but the rule was fixed beforehand, and keeping to it costs nothing and leaves no question open. It also frees the old seeds for trials of the repaired program on the very set that failed. (c) would hide a fault of the program as a missing result. (d) would take out of the test a case that the real sales have too: protocol 3.4 leaves items out. The shift by 3,000 is the smallest round step that meets neither the old seeds nor the development seeds, and it is named here so that nobody chooses seeds.

## How we would know it was wrong

The new count stops again for a cause that the trial on the old seeds should have shown; or the repaired program gives another result than the old one on a set in which no item is left out.
