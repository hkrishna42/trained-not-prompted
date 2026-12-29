<!-- task:T2.10 | reviewer: prof-or | verdict: pass | 2026-12-29T16:55:47Z | S-0445 -->
## Evidence checked
- Round 3 of my review. Read: the package's new top; `docs/review_responses/T2.10-round2.md`; the whole difference of `docs/realism_report.md` and `T2.10-round1.md` between 778e5e84 and HEAD (7ed0eb58). `git diff --stat` over `analysis/realism` and the definitions is empty for that span. `./h check` shows no line but PASS.
- **Which interval a link belongs to:** `analysis/realism/compare.py` (`zero_days` takes the larger of the two links) and `report.py`, line 507 (`open_link` gives the link after the rule where the look over all days is withheld). So 0.151 belongs to the interval shown for zero days in group 1, and for groups 2 and 5 the open files do not say whose 0.664 and 0.872 are. The page has this right.
- **The widening, worked out again for both looks** from the printed digits (my arithmetic in my scratch copy, not citable):

| Row and interval | Link used | Widened interval |
|---|---|---|
| zero days, group 5, shown | 0.872 | -0.050 to 0.018 |
| zero days, group 5, over all days | 0.872 | -0.233 to -0.011 |
| zero days, group 2, shown | 0.664 | -0.033 to 0.039 |
| zero days, group 2, over all days | 0.664 | -0.265 to -0.151 |
| high days, group 4 | 0.467 | -0.004 to 0.014 |

  Each statement of section 4 on what could change follows from these.
- **Section 1.1's sources:** protocol 8.6 prints the mean price relative to list and the share above list as the page says; the calibration report's sections 5 and 6.1 were searched for the lean.
- Not opened: `blobs/`, worlds, the tracker entry, prof-stats' reports of rounds 2 and 3. Of its round 2 report I know what the author's response quotes. Not done: pytest; the out-of-stock source itself, known to me through the scout's record (event 5228).

**A correction of my own first report.** It said that zero days in group 1 have no printed link, and it widened the shown interval of group 5 by 0.872 as if that link were its own. The first is wrong: the table prints 0.151, and only the other look's link is withheld. The second assumed something that the open files do not say. My round 2 report then called the page's quotation of it right, which repeated the mistake. The page now has it right. My conclusion from round 1, that G2 need not wait for T2.10b, does not rest on either point.

**Round 2's findings.**
- 1, blocking: repaired. Section 1.3 makes the comparison in the right unit, gives the bound, says which reading it speaks against and lists its limits. It calls it a bound and no verdict. "Unlikely" is the right strength.
- 2, 3 and 4: taken.
- Question 1, which items the audits covered: answered with "not known", and the page says so.

**The caution taken back (1.1).** The page says that this came after the result was known, which texts in force still say it the old way, and that the correction is a draft without Hari's approval. It keeps the part that holds: a lead earned by cutting prices on these items is too large in the simulator, the trained policies' included. That is as open as I would ask for.

## Findings
- [minor] 1. Section 1.1 names section 5 of the calibration report for the lean towards H1 and H2, and section 6.1 only for the value of active pricing. Section 6.1 also says "the lean is towards H1 and H2" if the arms that price most are the trained policies. Name both sections.
- [minor] 2. The package says that the calibration report's sentences on the lean are being changed in T2.6e's repair. When a new version of that report is out, this page's pointer to R-20261229-162503-6037e9 and its list of "texts in force" are out of date in the same step. Whoever merges that repair, or Hari's approval of D-0580, should change the two places here with it. That needs no new round from me if nothing else moves.

## Questions
None that holds up this pass.

## Verdict
pass. The page says plainly where the simulator is unlike the recorded sales, and that now includes the gap that the rules give no verdict. It says why the price row was to be expected, signs only what can be signed, and is open about the caution that it withdraws. Its limits are on the page: held-out days that also chose the model, intervals that leave out links between weeks, and long runs whose cause the data cannot give. G2 can pass on this report without T2.10b, which stays due before G3, and T2.4d should still be made.
