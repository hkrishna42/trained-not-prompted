# D-0422: The price label's share is labelled episodes over episodes, and in the table per arm NS_h and raw profit have their own numbers of pairs and NS_h its own list of pairs without a score

- Date: 2026-12-28T12:56:08Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats' review of T3.7d (event 3955), minors 1 and 2. 5.5 asks for the share of an arm's episodes, and D2 kept it so; the code gave the mean over the pairs of each pair's share. A row said 7 pairs beside two figures that rest on 8, and a pair without a hindsight episode stood in no list, although 5.4 wants each pair left out listed with its reason.

## Options considered

For the share: (a) labelled over episodes, with the bootstrap interval of that ratio; (b) the mean over the pairs, and a word that says so. For the pairs: (c) one number for the row; (d) one for each of the three figures, and a list that says which score each row is about.

## Decision

(a) and (d). The ratio is drawn with 7.3's resamples of pairs and of training seeds. The reasons in the list are 7.1's words. Under 5.4's fallback, and once a decision has taken NS_h away, the list has no rows for NS_h. Rows D50 and D51 of docs/review_responses/T3.7d-expected.md.

## Why

(a) is what the text says. The two shares differ only where an episode of ppo is missing, by 0.001 in the case worked by hand (0.506 and 0.507), so neither leans. (c) lets a reader take a mean over 8 pairs for one over 7.

## How we would know it was wrong

The share printed for an arm is not the number labelled over the number of its episodes in the same row, or a pair that is in no NS_h stands in no list.
