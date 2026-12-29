<!-- task:T2.6e | reviewer: prof-or | verdict: pass | 2026-12-29T17:29:34Z | S-0445 -->
## Evidence checked
- **Conflicts, named first.** Two parts of this round follow words of my own. The remarks on the lean in sections 5 and 6.1 come from my finding 1 in T2.10's first review. The deviation text was agreed to by an earlier context of my role (event 4920). prof-stats asked for the check of the draws and confirmed its limit; I had no part in that and looked at it afresh.
- **Read:** round 2 of the package; `docs/review_responses/T2.6e-round1.md`; D-0581; the whole difference between the reports of R-20261229-162503-6037e9 and R-20261229-172633-197003; `analysis/draw_spread.py`; the record of R-20261229-171332-cc2735; ledger events 5232, 5262, 5269, 5274, 5276, 5319 and 5325, as far as the lines that I printed go; the change of `docs/realism_report.md` and `docs/calibration_report.md` between 2c5017c0 and bc82c1a9.
- **What did not move.** The paragraph on the deviation and every table but the list of runs are the same in both versions. Between 2a613090 and 2c5017c0 nothing changed in `analysis/calibration`, `src/storegym`, `open_check.py`, `static_gain.py`, `corner_limits.py`, the deviation page, env_spec or the protocol. `./h check` shows no line but PASS.
- **The order of the check of the draws.** prof-stats confirmed the limit in event 5269; the run started at event 5293. The ledger has one start of this program.
- **Its figures, by my own arithmetic** (normal case, not citable): 95% of such figures over 36 worlds lie between 0.767 and 1.233 times the true one. For 0.041 that is about 0.031 to 0.051, and 0.045 lies inside. A draw half as wide passes about 1 in 100,000 times, one narrower by a fifth 0.61. That is what the report says.
- **The corners.** The square root of 0.304 x 0.696 / 462 is 2.1 points, so 33.1% lies about 1.3 such errors above 30.4%.
- **Not opened:** `blobs/`, the worlds, the closed run's `result.json`, the tracker entry, prof-stats' reports on this task. **Not run:** any test, because the computer is full. The package's 692 passed tests are the lead's unregistered run, and I did not verify them.

**Round 1's findings.** 2 (39 items against the table) and 3 (what the quantiles run over) are answered by the new sentence under the table on the static gain, and it is right: each quantile is over SKU-worlds, as a share of that SKU's own static profit at list, and the figures for a store have another base. 1, 4 and 5 are recorded for T7.1 and T7.1a (event 5226). Both questions are answered.

**The remarks on the lean.** They say what I found: at the same book margin a response that is too strong makes price cuts worth more and price rises worth less, and the net is not known. The old words stay as quotations with a dated remark beside each. The report's own sentence in 6.1 is corrected, and it keeps the warning that the weaker levels do not reach the fitted response with the days kept.

**`docs/realism_report.md`, section 1.1: yes, it still says what I passed.** Both minor points of my third round are taken. "Too large in money" is a better statement than the one I passed: the gap between the naive rule and the reference planner can grow with the same fault, so on the normalised scale the sign of such a lead's error is not settled. The passage still says that the caution was taken back after the result was known, and that Hari has not approved the correction.

## Findings
- [minor] 1. The remarks in sections 5 and 6.1 say that D-0580 "drafts the correction". They do not say that env_spec still holds the old words and that Hari has not approved the new ones. Section 6.1 introduces the quoted words as what the paper says, so a reader of this report alone cannot tell which text is in force. `realism_report.md` says it plainly. When D-0580 is approved or refused, the remarks need the same update as that page, and event 5262 names only that page.
- [minor] 2. Section 4 now has "That does not show that total units were lower. Coverage near its nominal value does not show that." The last "that" pointed to the departures and now seems to point to total units. Name the departures.
- [minor] 3. "The agreement speaks for each SKU's own spread and truncation": the share is pooled over the 11 SKUs, so faults of single SKUs could cancel. "For the SKUs' own spreads and truncation, taken together" would be exact.

## Questions
None that holds up this pass.

## Verdict
pass. The new version answers round 1 without moving a figure that stood before. The row on the spread of the draws now has a check that could have failed, with its limit fixed and confirmed before the run, and the report is frank that the check is coarse and what it cannot see. The deviation and the static gain stand as I passed them. The remarks on the lean are right, and section 1.1 of the realism report still says what I passed. The three minors are words for the next time the report is written and are no reason to make it again now.
