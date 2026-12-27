<!-- task:T1.11 | reviewer: prof-stats | verdict: revise | 2026-12-27T20:00:26Z | S-0445 -->
## Evidence checked
Scope: the reopened point of B1 (B1.9, B1.12, B3.5, the reasons, the decision text, the changelog row) as it stands on main at 8feb8bf. Code marks are left out of the wordings below; set them as in the draft.

Read: the package; git diff 4634171^1 4634171 on the draft and final-to-2.diff, both in full; ledger events 2769 and 2792; D-0300; in the amended protocol (t111-amended-2) 5.1, 10.1's list and the whole of 13.5's store realism point; and at d5ac461 experiments/arms/heuristic.py, experiments/tests/plain_hstar.py and the tests from the plain version's comparison to the end of test_heuristic.py.

Read-only checks by me: ./h check shows no FAIL; the two frozen documents are unchanged since be73a69; the amended env_spec equals the copy of round 4's last text. B1.12 holds the words of event 2769 with the pointer to event 2792 added, and nothing outside the three named blocks and the changelog row changed in the amended protocol.

Also read: commit aa99f5a, which placed the last sentences of round 4. They stand as events 2555 to 2560 agreed them, in the order prof-rl set.

Not checked: no run, no test and not the quote script. That the exception is rare in a store of 50 is the author's finding from scratch searches; I have no figure of my own.

## Findings
- [major] e_c can be computed in two ways, and one of them makes the printed sentence untrue. 13.5 counts the unstocked SKU-days 'the case rule did not refuse'. 10.1 reads them from the flag refused, which is false also when no case pays but a second look is due (plain_hstar.py, decide: refused = not (pays or look)). Such a day can be unstocked, since a second look orders nothing either when the reorder point is 0 or less. By 13.5's words it is refused and not in e_c; by 10.1's flag it is in e_c. With the flag, 'on all but e_c of those SKU-days its rule expected no case to pay' is wrong, because on that day the rule did expect no case to pay. The word 'such' adds to it: it follows a sentence about days on which a case pays. The count should be what the sentence says: days on which a case was expected to pay. The plain version already gives this without a change to its code: its method case, called with that morning's estimate, returns what a case earns. Words: W1 and W2.

- [major] There is no rule for a day on which the arm and the plain version differ. e_c then has no value, and whoever makes the count would have to choose one after seeing the pilot. Words: the end of W2 and of W1.

- [minor] The printed sentence can be misread. U_c is a share and e_c a count, with no total between them, so a reader cannot tell whether 'all but 40' is nearly all or nearly none. 'All but' also suggests that the exceptions are few, whatever e_c is. W1 gives both counts and is true at every value of e_c.

WORDS

W1, 13.5 (B1.12). Replace from 'So e_c, the number of such SKU-days' to 'its rule expected no case to pay."', the last sentence before 'For naive and oracle', with:
'So e_c, the number of the class's unstocked SKU-days on which a case was expected to pay, is counted on the same 30 episodes before printing (10.1). If e_c is above 0, the clause reads instead: "It left <c> items unstocked on <U_c> of SKU-days (<u_c> SKU-days). On <e_c> of these its rule expected a case to pay, and on the others it expected none to." Here u_c is the count behind U_c. If 10.1 reports no e_c, the clause reads: "It left <c> items unstocked on <U_c> of SKU-days", and the paper says that no reason is given because the count could not be made.'

W2, 10.1 (B1.9). (a) 'the number of unstocked SKU-days that the case rule did not refuse (e_c, 13.5)' becomes 'the number of unstocked SKU-days on which a case was expected to pay (e_c, 13.5)'. (b) Replace from 'What the case rule refused is read from' to 'no second look is due).' with:
'The unstocked SKU-days are those that unstocked_sku_days_by_class counts (5.1). Whether a case was expected to pay is read from the plain second version of the class (experiments/tests/plain_hstar.py), with attempt 0's theta, started afresh in each episode and played beside the arm, which needs observations only: its method case, at that morning's estimate, gives more than 0. A day on which no case pays but a second look is due is not in e_c. On every SKU-day the two must ask for the same price and, after the cap Q_max, the same order. If they differ anywhere, no e_c is reported and the difference is; the count is made again only after a decision names the cause.'
The sentence on replayed episodes stays.

W3, the draft's own text, 'What stands there now': 'e_c, the unstocked SKU-days it did not refuse' becomes 'e_c, the unstocked SKU-days on which a case was expected to pay'.

W1 and W2 change what prof-or's words count, so prof-or should agree to them. T3.1's test may stay as it is: it asserts the stricter condition.

## Questions
Answers to the package's questions to me:
1. Is e_c defined so that it can be computed one way only? No: a second-look day and a day of difference each leave a choice. With W2, yes.
2. Can the printed sentence be read wrongly? Yes. W1 settles it.
3. Is 'more than half' acceptable? Yes. It is what 'usual' means, it was written before any pilot episode, and it sits in the decision's Wrong if, where it selects no sentence. With W1 the printed words are right on either side of it.

On weakness 3: with W2, e_c is exact and no longer an upper count. Weaknesses 1 and 2 are put to the other reviewers and I leave them there.

## Verdict
revise, for this one point of B1. The change goes the right way: a reason that was not always true is now counted before it is printed, on the same episodes, and it touches no hypothesis. But the count is defined in two ways and has no rule for one case, and both are cheap to close before the pilot exists. With W1 to W3 in word for word my pass holds, and I will confirm it by a note that names the commit. My passes on every other item of T1.11 stand at 8feb8bf, with the limit on B2 as before: it comes back if T3.3's round 2 changes the planner.
