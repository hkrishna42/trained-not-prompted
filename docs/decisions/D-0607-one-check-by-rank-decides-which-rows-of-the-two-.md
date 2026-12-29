# D-0607: One check by rank decides which rows of the two lists of 5.4 stand

- Date: 2026-12-29T18:21:29Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The integrity-auditor showed in three reviews of T3.7e, each time on a constructed store, one more row of a small group that follows from open ones; the last (r3, finding 1) is a kind of plan with the class of what never spoils and a few perishables in it, at a level of d_L. The rules of D-0562, D-0563 and D-0565 for these lists were each written for one case. The protocol asks for both lists at every shift level (5.4, 8.4, D-0288, D-0350, D-0352), so no table can leave the open file for that reason alone.

## Options considered

(a) A further rule by hand for a kind that has the class in it. (b) All rows of small groups at the shift levels go to the closed file. (c) Before it writes a row the program asks by exact elimination whether the open rows whose relation is public (the store and its classes; the store, the class of what never spoils and the kinds; these two and s_loss; the store and s_3) add up to a figure of fewer than ten items on the pairs of one store, or for the means on any pairs. (d) The same with all rows of both lists in one system, as if a reader knew which items every group has.

## Decision

(c). It replaces the parts of D-0562, D-0563 and D-0565 that are about the lists of 5.4; what D-0562 says of S10 stands. A shelf-life class stands with its mean or not at all, since Q-042 does not name the classes. The mean of a kind, of s_loss or of s_3 goes into words where few items would follow from it. Order: the store, the classes, the kinds, each with most items first, then s_loss and s_3. No table leaves the open file.

## Why

(a) has missed a case three times. (b) goes against 5.4 even where no pair is lost. (d) was tried with an earlier draft on constructed stores of the size of the study, unregistered: with one lost pair it holds back the age-aware plans and s_loss at every level as well, for overlaps that no open file tells; the auditor lets those stand (r3, ruling 1). The rows are about the reference planner and naive and about no arm, so the choice favours none.

## How we would know it was wrong

A search over constructed stores, the one in test_products.py, the larger one in breaks_t37e.py or a reviewer s own, finds a figure of fewer than ten items that follows from open rows whose relation a reader can know; or on the runs of the study rows are held back only because more than ten rows were left to combine.
