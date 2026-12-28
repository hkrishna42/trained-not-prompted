<!-- task:T3.7d | reviewer: prof-stats | verdict: pass | 2026-12-28T14:41:10Z | S-0445 -->
## Evidence checked

Round 2, main at abc87adfabef1be8fb937e116b506a6af0205e31. All inputs are constructed; no score of any arm was read.

- READ WHOLE: docs/review_packages/T3.7d.md; docs/review_responses/T3.7d-round1.md; the diff 2821c8e..HEAD of analysis/confirm.py, analysis/describe.py, test_inputs.py, test_describe.py, test_pilot.py, test_confirm.py, test_bound.py and test_one_run.py; D-0420 to D-0424 and the note that completes D-0423 (event 4089).
- READ IN PART: the round-2 changes of T3.7d-expected.md (one stretch of section 8 was cut in my output) and row 69 of 12.9 in T3.7b-expected.md; in describe.py the helpers, per_arm, profile, seconds, count, price_labels, S8, S9, dev_table and framing; in confirm.py the class Curve, draws, bootstrap, warning, point_rows, tables_of, not_available.
- AGAINST THE TEXT: docs/RESEARCH_PROTOCOL.md 7.3, 7.4, 7.5, 8.4, 8.5, the start of 8.7, the start of 10.3, 13.5 up to the spoilage sentences, and 5.5's label.
- RUNS, from the ledger and the logs: R-20261228-141145-de24bb (1313 passed), R-20261228-141145-801a03 (165420 compared, 0 differ), R-20261228-141840-a598ee (115308 compared, 0 differ), R-20261228-142356-2a113e (18 lines, none NO, lowest 5, 7 and 7). All four: kind smoke, clean, exit 0; the first three at 11e88718, the fourth at 671156ab. git diff --stat of src, experiments, analysis, scripts, configs and tests from the merge 102b9b72 to either commit is empty. Up to HEAD only scripts/ops/pushcheck.sh differs. analysis/products.py is the same at 2821c8e and b79743d6.
- ./h check: C0 to C15 all PASS.
- ORDER, from git log: page 5930a7c4; then tests before code three times (65fe002c, 73177b45; 705c3080, a60950de; f5571e2b, 75a86f59) and once more for P42 (6220f0d5, 68f5fa8b). Later corrections of the page are declared at its head.
- BY HAND, equal to the page: the ratio with a lost training seed (1/3; a resample gives 1, 1/2, 1/3, 0 with 3/16, 1/8, 1/4, 3/8, and 1/16 has no episode); the price label's 40/79 = 0.506 against 0.507, and its interval 0.200 to 0.800 from 11/1024 and 56/1024; NS_h of heuristic without pair 0, 46/150 = 0.307, and under the fallback 323/7 of 150 = 0.308.

NOT RUN. The guard refused the scratch clone that the coordinator had suggested (git clone is not on my read-only list). I did not repeat it by another route, so I ran no test and no case of my own. I would have run S9 with naive compared and no ppo episode compared, S9 with ppo on no list, and a curve on seeds 0 to 9 beside C2.1's row in the second list. I judged these by reading the code and the tests that build the first two. The 87 planted faults are the author's report; I did not check them. I did not review T3.7e's part here, and no sentence has been set in type.

THE FINDINGS OF EVENT 3955. All are answered in page, test and code.
- Blocking 1: each row of the profile has its set's warning (profile, beside).
- Blocking 2: costs names each of the three variants of which the statement cannot be said, and gives no statement if none is left. The test that had asserted the fault now asserts the repair.
- Major 1: no_episode, name_the_absent and the last lines of seconds. Major 2: intervals_of_describe with its note. Major 3: T7.2a, with section 16's table of places to work from; it is not built, and that is said.
- Minors 1 to 5 as the answer file says. Question 5 turned up two more intervals without the warning, and a test now holds the list of all interval columns.

## Findings

RULINGS

- D46: SIGNED WITH A CHANGE OF WORDS, see the first minor.
- D47: SIGNED, with the label of the second minor.
- D48: SIGNED.
- D49, the name, the key and the note: SIGNED. Its four points:
  - Point 1: NO. The level without shift is one interval and counts once. 8.4 says that the two scales are the same at j = 0. It also says that with seeds 0 to 9 A_0 is C2.1's own statistic unless a pair is left out. Then the 95% interval at level 0 is the same in all nine curves, and it is already counted as difference_95 of C2.1 (against pto, of C2.2) in the second list. The list as written would add 9 x 2 x 2 = 36 for two intervals that are in N already. With seeds 0 to 4 it would add 36 where there are two. The page's own rule, that a row of two tables counts once, was not applied here.
  - Point 2: YES. 8.5 reads that interval against zero, on both scales.
  - Point 3: YES. 7.5 counts every printed interval and exempts the second seed from the count of tests alone.
  - Point 4: YES for a copy whose episodes differ from those under the last note. An unchanged copy is the same interval printed again and does not count.
  - THE RULE FOR T7.2 in one sentence: the same statistic of the same comparison, on the same episodes, at the same level and with the same random signs, counts once wherever it stands; everything else that is printed with the null value zero counts. This makes E29 of event 3453 (N counts what is printed) precise and does not change its other cases.
  - The reason given, that a smaller N leans towards us, is only half true. N stands beside secondary results against us as well, and an N that is too large makes those look like chance. The aim is the right number and not the larger one.
  - An interval without bounds does not count: SIGNED, as in event 4047.
- D50: SIGNED. D51: SIGNED. D52: SIGNED, in the abstract too; if the abstract is too long, the interval and its warning are cut together or not at all. D53: SIGNED.

FINDINGS

- [minor] D46's fourth reason can print a false sentence. NOT_SAID, unchecked, says of the variant: none of its episodes could be compared with one without the change. The check of the play also compares naive, and in test_no_episode_has_a_counterpart naive's episodes on P31 still have their counterparts, so the table of the play would have naive compared beside a sentence that says none was. It should read: none of the trained policies' episodes there could be compared with one without the change. The same reason and section 10's third sentence also stand where ppo is on no list for the variant (test_a_variant_that_the_policies_did_not_play). There nothing was played, and the reason should be: the trained policies have no episode of it on the campaign's list. The figures do not move.
- [minor] The rows of D47 for pac-A and pac-B say S1, S2 and S1. S3 is every arm that calls a model against every arm that does not (7.5), so it loses the same arm, and the row should name S3 too.
- [minor] Section 5 of the page, D49 and D-0421 have to follow the rulings above, and the heads of section 17 and of 12.9 still say that nobody has ruled on D46 to D53.

I found no blocking and no major point. Nothing in the package or in the message that asked for this review hinted at a verdict.

## Questions

None that has to be answered before this verdict. Two conditions, for the lead to put on file:

1. For T3.7a, before the freeze: the two changes of words above are in the page, a test and the code, in that order. I will look for them there.
2. For T7.2's brief: N is added up by the one-sentence rule under D49, and a test has a curve on seeds 0 to 9, where level 0 adds nothing to N, and one on seeds 0 to 4, where it adds one interval for each of the two arms.

T3.3e is about to change where framing takes e_c from (event 4159). That change is outside this verdict. The refusal of an e_c above the unstocked days has to survive it.

## Verdict

pass. The acceptance is met: the summaries, lists and sentences that the task names are there with expected answers written first, the runs from main show what was announced, and both blocking points of round 1 are repaired where they arose, with tests that fail on the old code by the author's record. What is left is wording in two rare cases and the count that T7.2 will add up, which no code of this task computes. This pass rests on reading, hand calculation and the registered runs, and not on tests that I ran myself.
