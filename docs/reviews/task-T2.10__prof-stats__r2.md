<!-- task:T2.10 | reviewer: prof-stats | verdict: revise | 2026-12-29T16:48:58Z | S-0445 -->
## Evidence checked
**The conflict, as in round 1.** The role of prof-stats had a hand in T2.10a's rules (events 3132, 3156, 3366, 3591, 3804, 4249; D-0374) and passed the fit under this report (event 4824). By D-0577 I hold verdicts against the frozen rules and figures against their runs. The sentence on the quarters is prof-or's. Two findings below touch prof-or's questions (the long runs, the price row's lean). I raise only what the numbers and sentences there say.

**Opened.** The package; `T2.10-round1.md`; the whole page, and what was taken out since 57d54e36; events 5122, 5228, 5234; D-0160, D-0374, D-0429, D-0580; `T2.10a-definitions.md`, 1.5, 2.4 and the rules on what is open; `result.json`, the table and the claims of R-20261229-143456-038866; `compare.py` and `report.py` where the links are made and printed; env_spec 5.2 and L4; protocol 8.1; the calibration report R-20261229-162503-6037e9, sections 4, 5, 6.1, 6.5 and 9. In prof-or's first report I searched for the lines on the links. I have not opened its report of this round.

**What did not move.** `git diff --stat 57d54e36 HEAD` shows no change in the code, the definitions or the two runs. Six freezes intact, `./h check` without a FAIL. The verdicts and compared numbers are those that I checked in round 1.

**The new figures.** Each one in the author's list that I looked up agrees with its source: -1.25, 2.22 and 2.86, 0.56 and 0.44, -1.99 to 0.00 and -1.44 to -0.30, 37 as 33 and 4, 0.333, +0.260, 12.0 and 1.1 to 1.6 percent, 54,000 and 14,285, 72.6, 91.3 and 91.4 percent, the rules behind the limits. For the 8 percent I read the scout's record (event 5228) and not the guide itself. "About a quarter of the limit" and 45 of 200 are in the run's own words on the price row.

**The new argument on price.** Right as far as it goes. With the book margin held, a response weaker than the simulator's makes a cut worth less in the real store and a rise worth more. I worked D-0580's example out again (margin 0.45): 0.91 and 0.69 at 0.80 of list, 0.99 and 1.11 at 1.10. So the old sentence was false for rises.

**Round 1.** Both major findings are answered. Section 7 names what is frozen, as `./h freeze verify` lists it. Section 6 says what the coverage leaves out. The four minor ones are in.

**Not checked.** `blobs/`; the Gruen and Corsten guide; T7.1's note. No test was run, since no code changed.

## Findings
- [major] **Section 4 puts links between weeks on intervals that they may not belong to.** Each zero-days row has two looks, after the rule and over all days, and each look has a link of its own. The row prints the *larger* of the two (definitions 1.5; `compare.py`, `zero_days`), and the open files do not say which look it is.
  - *Group 1.* The page says that this row "cannot be placed, because the number for its link is withheld". The table prints a link for it, 0.151. That is the link of the interval on the page, -0.007 to 0.014. What is withheld is the link of the look over all days, and that one is above 0.4. So the interval shown for group 1 has a weak link.
  - *Groups 2 and 5.* 0.664 and 0.872 may likewise be the links of the look over all days. The page widens the interval after the rule by 0.872 and concludes that the row "would stand at its limit" and that "a difference is there" would go. That holds only if 0.872 is the link of that look. If it is the other look's, the widening belongs to -0.151 to -0.093, where only too many zero days count, and the verdict stays by the same rough rule.
  - "The first to doubt" is therefore an upper bound and not a finding. The arithmetic for high days in group 4 is sound, since that row has one link. The five of 17, and the count that is due, stand.
  - I read these links in round 1 and did not see this.
- [major] **Section 1.3 gives a wrong reason for not comparing the 8 percent with the long runs.** It says that one is a share of items at one moment and the other a share of days, "so the two are not to be compared as they stand". A share of items missing at a moment, averaged over moments, *is* the share of item-days missing. The units agree.
  - What differs is something else: which items and stores were audited, that an audit counts items meant to be on the shelf, and that the 8 percent holds outages of every length.
  - The comparison speaks against the reading that suits the simulator. If all long runs were empty shelves, 27 to 32 percent of the item-days in these groups would be missing, more than three times the usual rate, before any short outage is counted. If the usual rate held here, most of these days would be something else. That "if" cannot be checked, so the conclusion "it cannot tell how many" may stay. But the reader has to be given the comparison with its true limits, and not be told that there is none.
- [major] **The lean on H1 and H2: the reason is good enough, the disclosure is not.** This is the weakness that the package asks about.
  - The page now contradicts texts in force and does not say so. env_spec 5.2's fixed sentence for the paper and L4 say that the stronger response "raises the value of active pricing"; L4 adds "in the direction of H1 and H2 if those are the learned policies". The calibration report says the same in 6.1, the very section that this page cites. D-0580 is a draft and waits for Hari.
  - The page has to say that these texts say otherwise, that a change is proposed, and that the caution was taken back after this row's result was known.
  - One signed part is left too vague. "An arm that earns by cutting prices" can be our trained policy. As far as a lead in the simulator is earned by price cuts on these items, it is too large. That holds without knowing the net, and it is the sentence that keeps the caution alive.
- [minor] The end of section 6 says that sales were "on average lower" than predicted. The figure behind it is a mean of errors each divided by its day's own spread (-0.045). In group 2 recorded sales lie above the simulated ones. "Measured in each day's own spread" would be exact.
- [minor] 1.3 says that no verified figure on long gaps was found. The cited guide has figures on duration, which the lab set aside because its text and its figure disagree (event 5228). One clause on the page would show that they were seen and why they are not used.

## Questions
1. Which look do 0.664 and 0.872 belong to? If the integrity-auditor lets the answer out as a yes or no ("is the link of the look after the rule above 0.4?"), the page can say it. If not, what will it say in place of the widened interval for group 5?
2. How will 1.3 state the comparison with the 8 percent, and its limits?
3. Where will the page say that env_spec 5.2, L4 and the calibration report now say otherwise?

## Verdict
revise. The verdicts stand, the figures agree with their runs, and all my findings of round 1 are met. The page is plainer about where the simulator fails than it was. The three major points are in sentences that are new or that I missed before. One uses a number for an interval that it may not describe, and says that a number is withheld which the table prints. One turns away, for a reason that does not hold, a comparison that goes against us. One takes back a caution against our own hypotheses without saying that the texts in force still carry it. All three are changes of words, with no run and no new look at the sales; the first may need one yes or no from the closed file. With them I expect to pass my part.
