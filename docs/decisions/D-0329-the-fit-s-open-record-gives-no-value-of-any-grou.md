# D-0329: The fit's open record gives no value of any group with fewer than five chosen items, the allowed price levels of its department included

- Date: 2026-12-28T01:45:07Z
- Actor: lead
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The integrity-auditor's first review of T2.4a, blocking finding: with one chosen item in a department, the open result.json has that item's own elasticity, standard error, price bounds and shares under the department's name. It breaks D-0307, event 2914 and D-0314, and its test looks at three helper functions only. The item rule sets no minimum per department, so nobody can rule the case out before M5 is read. protocol 10.10 (E6.5) also has T2.4 report the allowed price levels by department, and the auditor asks whether that coarse list may stand for a small one.

## Options considered

(a) Leave out every value of such a group, the price levels too: the group's name and its number of items stay, the rest goes to a closed file of the run. (b) Leave out the fitted values but print the price levels. (c) Print everything and have Hari allow it under Q-020 before the read. (d) Change the item rule so that every department has at least five items.

## Decision

(a) for every group in the open record of fit.py and worldcheck.py: departments, sources, classes and candidates. The full record stands in a closed file under the run's blobs folder. A count or a sum that is left out may not be found by subtracting what is printed from a printed total. T2.4's report names the price levels of the departments with five items or more, and says how many departments it leaves out.

## Why

The lowest allowed level of a department with one item is that item's lowest price ratio, rounded to the grid, so (b) still publishes a number of a single item. (c) would make the paper wait for Hari and widen what they allowed in event 701. (d) changes the item rule of the signed text for the sake of a report. The simulator reads the levels from the closed parameter file, so nothing that is played changes.

## How we would know it was wrong

A number of the open record equals one that a closed file holds for a single item, or the paper needs the price levels of a small department. Then Hari decides with Q-040.
