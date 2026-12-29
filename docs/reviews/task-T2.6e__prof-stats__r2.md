<!-- task:T2.6e | reviewer: prof-stats | verdict: pass | 2026-12-29T17:30:09Z | S-0445 -->
## Evidence checked
**What this role had to do with it.** I confirmed the limit of D-0581 and its calculation before the run (event 5269), and proposed most of the words that the report now has on it. An earlier context advised keeping the draw limit (event 4917) and had changes put into the deviation's text (event 4919), and another passed T2.4. So I am no fresh eye on the limit or on that paragraph; prof-or reviews apart from me. I have not opened the tracker entry or prof-or's report of this round.

**Opened.** The package; `T2.6e-round1.md`; the whole difference between R-20261229-162503-6037e9 and R-20261229-172633-197003; `docs/calibration_report.md`; the record and log of R-20261229-171332-cc2735; the change of `analysis/draw_spread.py` and its tests since 68ee1fcf; events 5232, 5274, 5276, 5319, 5325; D-0534, D-0581; the change of `docs/realism_report.md` since T2.10's round 3. `./h check` has no FAIL and six freezes are intact.

**The run on the spread.** The ledger has one start of `analysis.draw_spread` (event 5293), after my note, from a clean checkout, exit 0. The calculation is the one I confirmed: the only changes to the program are the fixed end time and its reason. The seed, the 40,000 sets and the 36 worlds are as written beforehand. The answer is yes, with 0.041 expected and 0.045 found, about a tenth more. That lies well inside the range that I worked out for invented inputs (about 0.77 to 1.23 of the expected figure). I cannot check the range itself: it is in no open file.

**My three major findings of round 1.** Met.
- *The mark in section 1.* There, with the date and that the result was known. The author searched the whole report for others and found three more. I tried five unmarked sentences against the program as it stood before the read, and all five were in it.
- *The spread of the draws.* It now stands beside what it is to be checked against, and the report says what the check cannot show.
- *The 11 `data` SKUs in section 1.* The other half is there: intervals a little too narrow, and standard errors probably too small.

**The minor ones.** All taken. The figures in the new sentences agree with their runs: 30.4%, 33.1%, 462, 2.1 points, 0.041, and 0.20 from ln(1.48)/1.96.

**env_spec 5.2's list.** As in round 1, every item is there or its absence is explained. D-0564: still agreed.

**The realism report.** The passage in 1.1 has "in money", and what it says of the calibration report's sections 5 and 6.1 is true of the new version. My pass on T2.10 holds for it.

**Not checked.** `blobs/` and the worlds; the 692 tests, which are the lead's scratch run and which I did not repeat, since the computer is full; the planted faults.

## Findings
- [minor] Section 9, on the corners: "They are not independent ..., so the true standard error is larger." That does not follow. The shared score raises it, but the 11 SKUs have different chances of a corner, and that lowers it. With invented SKUs and loadings of 0.05 to 0.14 I get the same standard error as under independence, to within 0.05 points; only with loadings near 0.4 is it larger, and then by about a tenth. My words in round 1 invited the sentence. "The true standard error may differ a little either way" would hold.
- [minor] The same passage: "The agreement speaks for each SKU's own spread and truncation." It cannot speak for the truncation. With 1.2% of the mass cut off, the expected share would move by about a point or less without it, which is below the standard error of 2.1. That every draw lies inside the limit is checked elsewhere, when the worlds are written.
- [minor] Section 6.1 no longer says that the lean is towards H1 and H2, and does not say that earlier versions did. The old quoted words stand beside the remark, and the remark has its date, so nothing is hidden. One clause ("earlier versions of this report said here that the lean is towards H1 and H2") would make the withdrawal visible in this report too, as it is in the realism report. "D-0580 drafts the correction" could add that Hari has not approved it.
- [minor] Section 4: "That does not show that total units were lower. Coverage near its nominal value does not show that." The second "that" now points at the total units and not at the departures. Swap the two sentences.
- [minor] Section 9, on SKUs at an edge: "its elasticity is the one that its list price was set for". It is the cost that is set so that the list price is best (env_spec 5.2, step 3). I had used the same loose words in round 1.

## Questions
None that must be answered before the pass. The five points can go in when the report is next written; none is worth a run of its own.

## Verdict
pass. The check of env_spec 5.2 was run on the 36 train and 6 dev worlds with the frozen code. It fired, the report says so in its first section and in section 9, and the deviation stands there with its reason, its size and its lean. Every item asked for is given or its absence explained. The one check on the draws that could have failed was fixed beforehand, run once, and passed.

What the pass does not cover: the check on the spread is coarse, as the report says, and cannot show whether the small loadings were applied. The standard errors behind the draws are probably too small by an amount nobody has measured. The two checks fixed for later must be in the protocol before T3.7f codes them and before any official run.
