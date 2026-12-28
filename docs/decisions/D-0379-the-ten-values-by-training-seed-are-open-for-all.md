# D-0379: The ten values by training seed are open for all sources or for none, and a row without them says on how many seeds the sign is the mean's

- Date: 2026-12-28T07:15:19Z
- Actor: lead
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0378

## Context

D-0378 holds back the ten values by training seed for a group of fewer than ten SKUs, with a sentence that says so. The integrity-auditor read it (event 3654) and found two things. First, the plain limit of ten items is not enough for these values: with sources of 30, 9 and 1 items the values of the 30 are open, and so are the store's ten values and each source's share of the gap; by subtraction that gives, seed by seed, nearly the sum of the two closed ones, and nearly the other's own values if one of them has little of the gap. This is the case that led to all or none for S11 and S13 (event 3501, point 2b). Second, on prof-stats' question of event 3644: the number of training seeds on which the difference has the sign of its mean may be printed whatever the number of items.

## Options considered

(a) Keep D-0378: each group for itself, from ten items on. (b) All sources or none for the ten values, and the sentence alone where they are missing. (c) All sources or none, and in every row without the values the sentence and the count of seeds whose difference has the sign of the mean (pick). (d) Hold back the ten values by source always.

## Decision

(c). The ten values by training seed of a result by source (S10) are printed for every source or for none: for none as soon as a source that has items has fewer than ten. Those of S14 are printed only if the items that S14 leaves out are none or at least ten, by the rule on subtraction of T3.7e's page. In each row without them stands: "the ten values by training seed are held back, because the group has fewer than ten items", or, for a larger group, "because those of a group with fewer than ten items would follow from them". Beside it stands on how many of the ten training seeds the difference has the sign of its mean, under the auditor's conditions (a) to (e) in event 3654. The full values stay in the closed file. The count is named in the page that Hari signs, and no file with a figure of a small group enters the public repository before that signature.

## Why

A value that anyone can work out by subtraction is not held back. The count costs nothing that the mean and its interval do not already give away, and without it a reader could not see that a result by source hangs on a few training seeds, which leans towards us (events 3644 and 3654). (d) would hide values that are harmless in the usual case of three sources of ten items or more.

## How we would know it was wrong

In the trial on a constructed store that Q-042 promises, the counts narrow down an item's parameters noticeably more than the means and intervals alone, or the values of a closed source can still be found from what is open.
