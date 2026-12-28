# D-0437: T3.7e: three more figures of a small group that D-0419 (2) reaches: a ring of comparisons, an interval on six pairs, the mean of the pairs' own shares

- Date: 2026-12-28T13:40:14Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Completes D-0419 and does not replace it. D-0419 (2) opens a row of a group of fewer than ten items only if its pairs come from at least two stores and no figure on the pairs of one store follows from the rows beside it. Working the page's cases out by hand, before any code of this round, I found three figures that this sentence reaches and that neither review names (events 4047 and 4054); the lead agreed on 28 December. (1) A RING. H1 on two models and C5.2 on the same two are four differences between four arms. Worked on constructed profits of the weak source (page, section 3): llm-B's NS less llm-A's is 0.36 + 0.02 u less 0.20 on pair u, and sft-small lost pair u = 3. The four open figures are 0.210 and -0.040 on eight pairs, 0.300 and 0.046 on seven, and 8 x (0.210 + 0.040) - 7 x (0.300 - 0.046) = 0.222; the value on that one pair is 0.220. A curve with three equally spaced levels that lost a pair is the same case, since its middle level has no weight in the slope. (2) SIX PAIRS. 7.2's 95% interval on six pairs ends at the smallest and at the largest pair's own value, by its construction (2^6 = 64 patterns, 0.025 x 64 = 1.6). P_LLM has six pairs after 9.6's last cut. (3) TWO SHARES IN ONE ROW. 5.4 prints beside a pooled share of the gap the mean over pairs of the pair's own share, and D by pair is public. In section 1's campaign D is 200 on each pair of one store and 400 on each of the other. The share 0.533 and the mean 0.463 of the plans of kind exact then give its gap in each store: 202 and 1077 from the printed digits, 200 and 1080 in truth. No arm has a score yet.

## Options considered

For (1): (a) a rule for each case that somebody finds; (b) hold back every small row of a comparison that lost a pair; (c) one check, by the rank of the rows' weights, before a further row is opened. For (2): (a) leave the interval, since nobody knows whose values the ends are; (b) hold the row back; (c) the estimate with its digits and the interval in words. For (3): (a) leave both figures, since in the study D differs from pair to pair and there are three stores, so that the parts follow only roughly, and only where two stores have much the same D; (b) hold the pooled share back; (c) hold the mean over pairs back and say in words on which side of the pooled share it lies; (d) a check by rank with the pairs' D as weights, which finds the constructed store and not a store that is nearly like it.

## Decision

(1c), (2c) and (3c), for a group of fewer than ten items in an open file; the closed file keeps every figure. (1) Before a further row of such a source is opened in S10, the code asks whether a figure on the pairs of one store alone would follow from it and the rows that are open already, its share of the gap included; if so the row is held back with its number of pairs. The order in which rows are opened is fixed on the page beforehand and no figure decides it: that of 7.5's table of confirmatory comparisons, so H2, H1, H3, H4 and H5, the models in the order of the configuration's list, the family-directions in 8.1's order, and for each the slope before the outermost level. A source with a gap in one store alone and the curve with three levels come out of the same check. (2) On six pairs the estimate keeps its digits and the interval is given in words, as D-0419 (1) does it for the second estimate; S14's row is held back as a whole there. From seven pairs on nobody can tell whose value an end is. (3) For a kind of plan, s_loss and s_3 the open row has the pooled share, which 5.4's sentences take, and says whether the mean of the pairs' own shares is larger or smaller. This departs from 5.4 ('beside the share of the gap, the mean over pairs of the pair's own share') and goes into the same line of T7.1a's table of deviations as the count of plans without a markdown (D-0419 (3)).

## Why

(1) A rule for each case would need somebody to find each case, and the next one would be found by a reader; (b) would hide a whole split because one episode of 120 was lost. If no pair is lost, the check holds nothing back that has pairs in two stores. (2) An end that is one pair's value is a value by pair, which stays in whatever the number of items (Q-042); in words the reader still learns whether the result holds for the source. (3) The sentence of D-0419 and its test on a constructed store make no difference between a store where the parts follow exactly and one where they nearly do, and (d) would open the second kind without a word. The pooled share is the one that the paper's sentence uses.

## How we would know it was wrong

Somebody still works out a small group's value on the pairs of one store from the open files of a constructed store; or the check holds back a row in a campaign that lost no pair and in which the source has a gap in two stores; or the order in which rows are opened turns out to depend on a figure. If every source and kind of the study has ten items, none of the three takes effect.
