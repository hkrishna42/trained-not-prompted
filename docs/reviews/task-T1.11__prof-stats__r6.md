<!-- task:T1.11 | reviewer: prof-stats | verdict: pass | 2026-12-27T20:15:17Z | S-0445 -->
## Evidence checked
Scope: the reopened point of B1 as it stands at 7adba29 (B1.9, B1.12, B3.5, C4.3's clause, B1's reasons, the decision text, the changelog row). Code marks are left out of the wording below.

Read: 2-to-3.diff and git diff 8feb8bf 7adba29 on the draft, both in full; events 2593, 2802 and 2805; 10.4's closing lines in the amended copy (t111-amended-3). The code was read in round 5 (plain_hstar.py and heuristic.py at d5ac461) and not again.

Read-only checks by me: ./h check shows no FAIL; the draft is the same on main now as at 7adba29; both frozen documents are unchanged since be73a69; the amended env_spec did not change. Not checked: no run and no test. The quote check (162 blocks) is the lead's.

## Findings
My round 5 findings are settled.
- The count: e_c is now the unstocked SKU-days on which a case was expected to pay, in 10.1 and 13.5 alike, and a second-look day is left out in so many words. The printed sentence says what is counted.
- A day on which the two versions differ: no e_c is reported, the difference is, and a new count needs a decision that names the cause. The integrity-auditor's rule for a row that differs stands in the same sentence and agrees with mine. 13.5 has a wording for the case without a count, so nobody chooses one after seeing the pilot.
- The printed sentence: it gives both counts and is true at every value of e_c.

W1 is word for word. W2 and the auditor's words are joined without loss to either. W3 is in. Prof-or's example for cheap items is more exact than the old one. C4.3's clause makes 10.4 and 10.1 agree, and the replay writes no new score and is no tuning attempt.

- [minor] 10.1 (B1.9), the author's doubt: right, and the fault is in my words. case returns a pair, the price index and what one case earns. Replace 'its method case, at that morning's estimate, gives more than 0.' with 'the second value that its method case returns at that morning's estimate, what one case earns, is more than 0.' The meaning is already fixed by the words before it, 'whether a case was expected to pay', so this does not hold the pass. Taken word for word, it need not come back to me.

## Questions
None.

## Verdict
pass. e_c can be computed one way only, every outcome of the count has its fixed sentence, and all of it is written before any pilot episode exists. It touches no hypothesis. My passes on the other items of T1.11 stand at 7adba29; my limit on B2 is met, since T3.3's round 2 passed with the planner unchanged (event 2593). Nothing enters the documents before Hari has approved the items reserved for him.
