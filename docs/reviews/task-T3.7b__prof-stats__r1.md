<!-- task:T3.7b | reviewer: prof-stats | verdict: revise | 2026-12-28T01:20:57Z | S-0445 -->
## Evidence checked

**The text.** The amended protocol in t37c-check3-ab, sha256 5fd9ab90... (checked; the package names the same). Read for this review: section 1 (H1, H3, H4, H5), 5.4, 7.1 to 7.8, 8.1, 8.3 to 8.6, 10.3 to 10.5, 13.2 and 13.4. It is not in force until Hari approves it.

**The code.** `analysis/confirm.py` and `analysis/records.py`, both whole. `git diff 8c74152 HEAD -- analysis` is empty, so I read the code that the four runs used.

**Expected answers** (`docs/review_responses/T3.7b-expected.md`). Sections 1 to 7, with long table cells cut off, most of 9, and all of 10. `git log`: 3b6986e (section 10, no code) comes before 3b6825b and a651c62, so cases (a) to (g) were written before their code.

**Tests.** `second_implementation.py`, `test_condition.py` and `arms.py` whole. Of `test_confirm.py` and `test_results.py` the names, and in the second `test_all_five_families`.

**Runs.** The stdout logs of R-20261228-010226-76cade (285 passed, 1 skipped), R-20261228-010332-c97947 (147,436 tests, 0 cases differ), R-20261228-010652-6d5853 (103,308 tests, 0 differ) and R-20261228-010953-e18209 (17 planted faults, noticed by 3 to 649 cases). They match event 3059, which was filed before them.

**Recounted by me in awk, without the analysis code.** All agree with the expected answers:
- the interquartile mean on 12 equal differences 299/4096, and on nine 46/512 (binomial count);
- 10.4 (a) 3135/4096; (b) 3693/4096; (e) 3109/16384 and 12245/16384, with the interval 0.010 to 0.1725 on the nominal scale;
- 10.7 (a) 1494/4096.

That covers the corrected answers of weakness 4 that are numbers, except the two that depend on a rerun I would have had to code (section 9: `NS_h` in case (e), and H5 with one of seven pairs lost). I followed those two by reading only.

**Not done, and not read.**
- I ran none of the analysis code. The guard refused my one attempt to call Python on it, since board members have a read-only list (Q-030). My verdict on the code rests on reading, on the four registered runs and on hand counts.
- Not read: `test_records.py`, `conftest.py`, `test_second_implementation.py`, the bodies of most tests in `test_confirm.py` and `test_results.py`, and part of `constructed.py`.

## Findings

- [blocking] **B1. H3's verdict is given for the family, and the protocol gives it for each comparison.** Section 1: H3 is "**Supported** for a comparison if the one-sided 'improves' test rejects at `α`". 7.5 says the same of a single comparison ("A comparison whose test cannot be made, or does not reject, is not supported"), and `α = 0.025/k` is the price paid for judging each by itself. `rest()` calls `standing()`, which calls `verdict()`, and that asks for a lead in every comparison, as H1, H2 and H5 do. So if the playbook helps and the policy file does not, the file `result.json`, the first row of H3 in `confirmatory.csv` and the claim `H3.verdict` all say "not supported: model-a-1 is ahead". That denies a confirmatory result that the design established. The words are ambiguous too: C3.1 and C3.2 have the same second arm, so if both fail the verdict reads "model-a-1 ... and model-a-1 ...".
  - The wrong answer is also in the expected answers (section 9, "H3 is not supported") and in `test_results.py` line 304, so no test and no second implementation can show it. It is not among the 22 readings of 10.15.
  - **Asked for:** a verdict for each comparison, joined in 7.5's order. "Descriptive" stays a verdict on the family, as now. H1, H2 and H5 stay as they are.
  - **Cases with their answers.** (i) The case of section 9 (C3.1 at 0.100, `up` = 1/256; C3.2 at -0.100, `down` = 1/256): "C3.1 supported; C3.2 not supported: model-a-1 is ahead". (ii) Both reject: "C3.1 supported; C3.2 supported". (iii) C3.2 without a pair left: "C3.1 supported; C3.2 not supported: no pair left". (iv) Six pairs planned, or `h3_descriptive`: as now.

- [major] **M1. A slope is barred in a rerun also where only one arm lost episodes.** 7.6: "A rerun that fills in the lost episodes **of both arms** does not give back a slope ... that the main analysis lost by this condition". The reason (events 3010 and 3011) is that two arms' losses can cancel. `curve()` has `barred=gone if h.fill else ()`, whichever arms lost something. With one arm's losses nothing can cancel, and the general rule applies: a yes that rests on episodes nobody played stands in the results only. The code prints nothing. The second implementation bars in the same way (line 318), so the comparison of the two cannot show it.
  - **Case.** `x` = 0, 1, 2, `D` = 1, the heuristic at 0.5, C2.1 supported at 0.10. 14 pairs, `ppo` ahead by 0.04, 0.01 and -0.02, so every slope is -0.03. `ppo` loses one seed at level 0 on the first pair to its own error; its nine others average 0.54 there, and its lowest NS at level 0 is -0.66. On the last three pairs all ten seeds are lost at level 2 to a machine; its lowest NS there is 0.48. The heuristic loses nothing.
  - **"Declines", `α` = 0.0028.** Main analysis: 1/2048 as it is, 12/2048 with the condition, so no decline. Score 0: 1/16384, and 12/16384 with the condition. Lowest NS: 15/16384. Both reruns therefore give the decline after the condition. With `ppo`'s own episode alone it is 12/2048 again, so the abstract has nothing.
  - **Right answer, in the results only:** the sentence "This depends on ..." names missing episodes scored 0 and missing episodes scored at the arm's lowest result, with a decline and H4b supported (section 1, condition 2), and "Episodes filled in: 31 (machine-lost 30, programming-error 1)." The interquartile mean may add its own part.
  - **Asked for:** bar a slope only if both arms have an episode that the rerun fills in, in both implementations, with this case as a test. If stats-analyst reads the sentence otherwise, a written answer will do, but then the text has to say so. Case (e) of event 3011 must stay as it is.

- [minor] **m1. What rounding leaves of zero** (weakness 1). The tolerance is sound for a store's profits. In a hand check on 200,000 random draws for each size, a filled-in episode came back with an error of at most 3.8e-13 of the two scores at a profit near 1,000,000 and a gap near 1,000, and 3.8e-12 at a gap near 100. The limit is 1e-12, so it is passed only where the profit is some thousands of times the gap, and there only for two scores that are exactly equal. Without filling in, ten equal seeds against one arm leave about 1e-16. Setting such a residue to zero goes further than 7.2's words, which speak of ties. Please record it, or add to 7.2: "What rounding leaves of a difference or a slope that is zero, at most 1e-12 of the scores it comes from, counts as zero."

- [minor] **m2. The text needs a clause for each of the two questions.** Words below. Neither is a reason to reopen the four texts before Hari signs. If no further version is made, a decision record can hold both.

**The 22 readings of 10.15.** I object to none. H2 without a pair left may be refused. Taking H4b's condition 1 from the main analysis where the nominal comparison lacks that rerun is right, since nothing is missing there and the number is the same. H3 and H5 without a sentence of their own is right for the sentences; B1 is about the verdict.

**The two questions of 10.14**
1. **Yes, a decision under 10.4 is needed as well.** 10.5 speaks of episodes that were not played. This one was played once and failed, and something may have been seen or be on file. 10.4 is the rule for that. Stop 4 stays open until a decision names the episode, and the cause in the closing note is that of the last attempt. Event 3057's plan for T3.7's brief is right. Words, in 10.5 after "the missing ones are reported as not run.": "An episode that had already failed once also needs 10.4's decision on leaving out its retry."
2. **No rerun is right.** The fill at 0 would test the other arm against a score that nobody played on any pair, and no lowest NS exists. "There is no result against ..." should stand alone. But 7.1 says "Every confirmatory comparison with a missing episode", so the text needs the exception. Words, at the end of that passage: "A comparison or family-direction without a pair left has no result, and these two are not made for it."

## Questions

1. B1: was H3's verdict taken over from H1's and H2's rule, or was there a reason to judge the family as a whole?
2. M1: do you read "of both arms" as a condition on the data or as a description of the rerun?
3. Is there any other place where an expected answer and the code share a reading of section 1 that 10.15 does not list? Please go through section 1's "Supported" and "Counts against" lines for each of H1 to H5, one by one, and say what you find.

## Verdict

revise. The tests, intervals, reruns, equivalence, the condition on an arm's own errors and the order of evidence hold wherever I could check them, and every count that I redid by hand agrees. One confirmatory family gets the wrong verdict: H3 is judged as a whole where the protocol judges each comparison, and the expected answer has the same mistake, so the 285 tests pass over it. After the freeze this would be an amendment. M1 is a smaller departure from the letter of 7.6 that hides a sentence in the results. Both are small repairs. For the next round I need the new cases with their answers written before the code, the changed lines, and a run of the suite and of the second implementation from main.
