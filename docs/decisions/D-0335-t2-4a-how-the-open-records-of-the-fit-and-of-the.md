# D-0335: T2.4a: how the open records of the fit and of the world check leave small groups out (D-0329)

- Date: 2026-12-28T02:54:25Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0329 keeps every value of a group with one to four chosen items out of the open record, and nothing left out may be found by subtraction. The records of fit.py and worldcheck.py hold many tables, and several add up to totals that are printed: items, days, sources, drawn SKUs, perishable SKUs. Event 3188 adds two counts of drawn SKUs for protocol 8.2. D-0315 (5) had the questions for Hari worked out from the open record alone, which no longer has every group.

## Options considered

(1) Where the rule stands: (a) a limit in every function that makes a table; (b) one function over the finished record that looks for tables with a number of items from one to four. (2) A table by class or by department that adds up to a printed total: (a) close the small group and the next smallest; (b) give no group's values as soon as one is small. (3) The number of drawn SKUs by department in the world check, beside a small department: (a) close every department's row; (b) never print that number; (c) leave out that number only. (4) The counts by source inside a shelf-life class where a source has one to four SKUs: (a) close them; (b) keep them, because the group is the class. (5) The questions for Hari: (a) from the open record, as in D-0315 (5); (b) from the whole record. (6) 8.2's number of drawn SKUs that rest on their department, if one to four of them are `weak` (or `data`): (a) print it, so that the difference to the `data` number gives the small group's; (b) leave the sum out and say only whether it is more than half; (c) leave out the `data` number. (7) The drawn SKUs in departments with omega at its floor, if one small department is all that is left: (a) print; (b) leave out.

## Decision

(1b), (2b), (3c), (4b), (5b), (6b), (7b). A run in which fewer than five items are chosen in all stops, because no number of it could be published. The whole record is blobs/result_with_small_groups.json, for every run. What stays open for a small group: its name, its number of items, and the yes or no answers that are worked out from all items. (5b) replaces point 5 of D-0315; its reason still holds, because the whole record has no count of a test store. (6) and (7) are the lead's answer of 28 December, and X9 of T2.9b's fifth version gets a sentence for them.

## Why

(1b) puts the rule in one place, and a table added later falls under it if it states its number of items. (2b) is simpler than (2a) and loses nothing with 50 items, where no class is small. (3c) keeps the numbers of the other departments, which 5.2 asks for. (4b): protocol 13.1 asks for this very table, and D-0329 lets a group's number of items stand. (5a) could miss a question that small groups decide. (6b) keeps the number that 5.2's fourth fixed sentence needs and the answer that 8.2's sentence needs. A yes or no over all items can, exactly at its limit, tell what one item does; that is the price of asking the question at all.

## How we would know it was wrong

A number of the open record equals one that a closed file holds for a single item (other than a quantile, a median or an end of a group of five or more, event 2914), a number left out can be worked out from those printed, or a report needs a table that one small class has closed.
