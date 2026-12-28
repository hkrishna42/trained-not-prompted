# D-0346: T2.4a: the second count of the 50% test and the envelope's split stand in the tables whose small groups close them

- Date: 2026-12-28T05:12:27Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats' second opinion on s_i (event 3349) wants two more reports from T2.4 before G2: the 50% test counted again with the data SKUs that rest on their department as not data, over all and by class, and the elasticity envelope's ends with and without the drawn SKUs that rest on their department, with the part of protocol 8.2 that sets each width. The lead wants both as reporting only, under D-0329, with nothing that is left out to be found by subtraction, and wants the record's list of questions for Hari to say if the second count has another answer. The fit, s_i, the labels, the limits and every estimate stay.

## Options considered

(1) The second count: (a) the second share printed beside the first for every class; (b) a table of its own, whose groups are the data SKUs; (c) inside each class a group of its data SKUs. (2) The split: (a) only the ends without those SKUs, beside the envelope; (b) a table by what a SKU rests on, beside the envelope; (c) the same table beside the drawn SKUs' table by source. (3) The question for Hari: (a) yes if the test's one answer changes; (b) yes if any of its three answers (all, perishable, non-perishable) changes. (4) The other two signs that event 3349 names: (a) left to the reader of the record; (b) in the list too.

## Decision

(1c), (2c), (3b), (4b). If a class of five SKUs or more has one to four data SKUs, no class gives its second share. If one side of the split has one to four SKUs, neither side gives its ends; if data or weak has one to four, the split is left out with the sum. Which part sets a width stands for each SKU in the closed skus.json (envelope_set_by) and as numbers of SKUs in the open record; of equal widths the first part in 8.2's order is named. The list gets sources_counted_again and drawn_skus; the latter is also yes with one to four drawn SKUs, when D-0334 asks Hari anyway. None of it enters a label, a level, a draw or the parameter file.

## Why

(1a): the two shares together say how many of a class's one to four data SKUs rest on their department. (1b): it says how many data SKUs a class of one to four items has, which the table of sources leaves out. (2a): with one to four SKUs left out, an end that moves can be one of theirs. (2b): its numbers of SKUs give the sum that D-0329 has closed beside a small source. (3a) would not say that a second class passes the threshold. (4a): the lead reads the list to know what to ask, and one sign of three in it would look like all of them.

## How we would know it was wrong

A count or a width that is left out can be worked out from the open record after all (a test goes through every mix of 0, 3 or 5 SKUs by class and source); or the board needs the ends of a group of one to four SKUs at G2, which then are Hari's to release.
