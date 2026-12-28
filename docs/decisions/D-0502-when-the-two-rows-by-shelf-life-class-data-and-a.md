# D-0502: When the two rows by shelf-life class, data and all others, are left out of the calibration report

- Date: 2026-12-28T17:37:34Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0500 prints the two rows if both have five SKUs or more, and the lead asks for a test that no small source's split can be worked out from the page. With both rows open, a class with few others still tells something: if all others lay in one class, so would every SKU of a source of one to four. The 50% test's rows by class give the same numbers of others.

## Options considered

(a) Only D-0500's condition. (b) Also leave the rows out if all others lie in one class, the only case in which a split is fully known. (c) Also leave them out if a class has fewer others than the largest source of one to four has SKUs. In (b) and (c) the 50% test then keeps its row over all SKUs only.

## Decision

(c). The rows by class need five SKUs or more in each row and, in every class, at least as many others as the largest source of one to four has SKUs.

## Why

Under (c) any number of a small source's SKUs, from none to all, can still lie in any class, which is the plain reading of 'cannot be worked out'. (b) would let a reader rule classes out. (c) cannot close the rows of the present fit: 11 of its SKUs are data and the smallest class has 15 SKUs, so every class has at least 4 others, and its largest small source has 4 SKUs.

## How we would know it was wrong

From the page alone somebody can rule out a number of a small source's SKUs in a class, or the rows are missing in the report on the present fit.
