<!-- task:T2.4 | reviewer: prof-stats | verdict: pass | 2026-12-28T21:38:55Z | S-0445 -->
## Evidence checked

Read-only throughout. No test, no program of the lab and no file under a blobs folder was opened or run.

- **The report under review**, fifth version, R-20261228-212232-ace782, as a line-by-line difference against the second version (R-20261228-163232-bbca51, which I read whole in round 1). I read sections 1, 2 (its new text), 4, 5, 6, 7, 8, 9, 10, 11 and 12 as they now stand.
- **The answers**: `docs/review_responses/T2.4-round1.md`; sections 12 and 13 of `T2.4-expected.md`; D-0492, D-0497, D-0500; events 4494, 4526, 4544, 4767, 4768, 4820; the round 2 section of the package; the link page.
- **env_spec 5.2 at 1.8.0**: the new sentence, its conditions, the words on the lean and on both treatments. I held the quoted text against them clause by clause.
- **The new figures against their records, by jq.** The package says that nobody had done this. All that I compared agree:
  - R-20261228-151524-51529e (the fit): 39,715 days, 49.6% and 79.3%; residual correlations 0.118, 0.068, 0.039; 21.7% suspect, 0.3% set aside for price; 4 loadings at 0; the four leading scores, 0.00063 apart; sources 11/0/33/2/4 and 8/0/19/2/21; `beta_d` and `rho` of both open departments under both treatments; upper ends 1.27, 1.36, 1.48 and 9 of 11 set by 1.96 s; the two rows by class (4, 5, 2 and 11, 10, 18).
  - R-20261228-210137-6df9ae (the counts): 28 of 39, 24 of 33, 0 of the 24 on their department, more than half `data` in both fits.
  - R-20261228-161108-4a0754 (nine sets): every new row of `erratic` and `erratic-stockouts` (shares flagged, errors with standard errors and root mean squares, `beta_d`, sources, the truth); the plain sizes of the two sets with gaps; the shares flagged in all sets.
  - R-20261228-122536-557ff5 (the study): items on their own prices 92.2%, standard error 0.4 points, 549 departments, z 1.24.
  - R-20261228-124619-500c8e (full-size): -0.018, -0.006, -0.011.
- **By hand**: 39,715 of 54,000 is 73.5%. At most 0.0035 x 300 x 1,553 = 1,631 days set aside for price, so at least 88.6% of the 14,285 are suspect; printed as about 88%. In `fit.py` the price share leaves out days that are already suspect, and the holdout mask is listed, inside the price range and not suspect, so the bound is right. 39 less 28 is 11 with an `s_i` above 0.5, since no SKU is `weak`. ln(1.48) / 1.96 = 0.20.
- **The item rule** of section 2 against protocol 3.4 and `m5.py`: agrees.
- **No second look at the sales.** The ledger has no run of `analysis.calibration.fit` on `data/raw/m5` after event 4291. Between commits 95bc1597 and a744f6fb nothing changed under `analysis/calibration`, `configs/calibration`, `configs/params` or `src/storegym`; only the two report programs did. I read both changes.
- `./h freeze verify`: protocol v4, fit v1 and realism v1 intact. `./h check`: 17 of 17 PASS.
- Two commands were refused. One was a combined command that began with git show and held a hash command on the report. I left it: C4 of `./h check` covers the hash, and I ran the harmless parts again on their own. The other was my first filing of this report: the harness took the labels of round 1's answered findings for open ones. I changed those labels and this line, and no judgement.

## Findings

**Round 1, all answered in the report itself:**

- Finding 1, blocking in round 1 (coverage "of the held-out days"): fixed. Sections 1 and 4 name the scored days, their share, how the others were picked, and what the figures cannot say.
- Finding 2, blocking in round 1 (the sentence contradicted by 28 of 39): fixed at the root. The new words are true of this fit in every clause that I could check, and the report says that they were written with the counts known. They lean against us, which is the right direction for a sentence changed after the read.
- Findings 3 to 7, major in round 1: fixed. Dependence between days, with its limits; the two very erratic sets in every table, with the admission that they had been left out; the suspect-day rule with both reasons why it flags too many; no standard error for the holdout, and why; 92.2% and the 0 of 24 where the reader needs them.
- The minor ones, a to d: fixed.

**On what is left out.** The missing split by class and the count of all 33 on their department hide no result: the two rows env_spec asks for are there, and the count that decides which caveat applies is given. The split has a decision and a promised row in the deviations table, and T7.1a's acceptance covers promised rows.

**New. None of these holds up the pass:**

- [minor] Section 6.1 says "Most of the 11 `data` SKUs are `data` in both fits" and does not say that the number is withheld. "Most" is softer than the number in the public second version. Say that the count is left out under D-0497, so that nobody reads the word as our summary of the evidence. Section 10, to which the head sends the reader, does not list the counts withheld by this program either.
- [minor] Section 1 opens with the 82.5% as the check that failed. It does not say there that none of the 11 drawn SKUs and none of the 24 precise ones rests on its department. The lead drew the wrong conclusion from that same figure (event 4433), and a reader of section 1 alone will too. One clause would do.
- [minor] Section 4 gives the departures of the holdout but does not say which way they go. The mean residual is -0.045, the mean squared one 1.137 (1.005 on the full-size simulated set), and the tenths fall from 11.2% to 8.7% before the last. So on the scored days sales came out somewhat lower and more spread out than predicted. Coverage near 50% and 80% does not show that. I could have asked for this in round 1 and did not.
- [minor] Sections 1 and 11 still list the question to Hari as open. He answered it (events 4767, 4768). Say so when the report is next written.
- [minor] The postponed description of the runs without a sale lives in events 4494 and 4526 only. I found no task that carries it. Give it one, or a decision that drops it, before the paper leans on section 5.

**On the brief.** The package is neutral, points to its sources and names its own weaknesses, including that nobody had compared the new figures. The coordinator's message hinted at no verdict.

## Questions

None that must be answered before the pass. My five of round 1 are answered:

1. Suspect or price: bounded, at least about 88% suspect. Correct, and honest about what the record cannot say.
2. Resting on their department: 0 of the 24 precise ones.
3. Dependence: agreed that the study cannot show it and that the clustered errors show only the part within a week. The proposed check (distances that are no multiple of 7, blocks of 13 weeks, first on a simulated set with dependence) is the right one for the postponed description.
4. The sentence is replaced, signed and in force.
5. The description is postponed, not dropped, and the report says that it was not made.

## Verdict

pass. The acceptance text is met. A count model with price, weekday, events, SNAP days and trend is fitted on a stated store and SKU rule. Suspected stockouts and extra zeros are handled explicitly, with both treatments shown. The time-split holdout reports interval calibration and residual checks and says which days it covers. Weak identification of price is in the first lines, and so is the less comfortable fact that for 28 SKUs our assumed band overrides a precise estimate. The page holds program-made figures only, and those that I compared agree with their records.

I would put my name to it as the account of how the demand model was fitted. What that covers: the report does not show that dropping the suspect days is right, and says so; it does not show a causal price response, and says so; and its standard errors are probably too small by an amount nobody has measured, which it also says. Any pricing result in the paper rests on an assumption for 39 of 50 SKUs and has to carry that sentence.

The pass is for the fifth version, R-20261228-212232-ace782. It does not cover section 9, the check on the written worlds, which is T2.6e's and stands before G2. When the report is written again with it, the changed parts need a review, and the minors above can go in then.
