# D-0380: The list of left-out pairs of a larger source is held back too if a small source's list would follow from it

- Date: 2026-12-28T07:20:06Z
- Actor: lead
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 7.5 has the pairs listed that a source of S10 leaves out because its gap is 0 or less, and those with a small gap. D-0372 holds that list back for a group of fewer than ten SKUs. T3.7e's page (section 10, on E36) goes one step further by the rule on subtraction (event 3501): with sources of 30, 12 and 8 items the list of the 12 is closed too, because together with the open list of the 30 and the store's own figures by pair it would give away much of the list of the 8. protocol-author found that neither D-0372 nor the supplement's Y8.1 says so (28 December, on T2.9b's supplement at affbaf05da2e0c961fb7bd797528fef05784868e).

## Options considered

(a) Leave the text and the decision as they are, with code that departs from them. (b) Open the larger group's list, as the plan's text asks. (c) Hold it back too, and say so in the plan and in the row (pick).

## Decision

(c). The list by pair of a source is held back if the source has fewer than ten SKUs, or if the list of such a source would follow from it, by the rule on subtraction on T3.7e's page. The row then gives the same two counts as in D-0372 (pairs left out for a gap of 0 or less, pairs with a small gap) and says that the list is held back because the one of a group with fewer than ten items would follow from it. The full list stays in the closed file. The supplement's Y8.1 says it, and T7.1's deviations table names this decision beside D-0372 and D-0379.

## Why

(a) is a silent departure from the plan. (b) undoes D-0372 by one subtraction. The two counts stay public in every case, so a reader still sees how many pairs a source's result leaves out.

## How we would know it was wrong

In the trial on a constructed store that Q-042 promises, the larger group's list turns out to say nothing about the small one's; then it can be opened again. Or no source of the study has fewer than ten items; then nothing is held back.
