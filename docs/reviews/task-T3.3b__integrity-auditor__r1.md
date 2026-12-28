<!-- task:T3.3b | reviewer: integrity-auditor | verdict: revise | 2026-12-28T04:53:12Z | S-0445 -->
## Evidence checked
Reviewed: branch t3.3b-by-sku at dd24c54, and the same functions in t42d at 3666716, against protocol 5.1 in t37c-check3-ab (sha256 5fd9ab90, recomputed). I read whole: the change of experiments/evaluate.py and of the tests since c065f84, compare_t33b.py, the expected page, the list of 20 breaks as filed in its run, D-0289, D-0291, D-0308, D-0322, and notes 3208 and 3210. I confirmed that ed86c38 and dd24c54 differ in the expected page only and have the same runner (9589c387).

Harness: ./h check --deep has 16 PASS and no FAIL. No untriaged HIGH tripwire. I waived nothing.

Trace: the output files of the five cited runs have the hashes in the ledger. R-20261228-013147-0ee580 is recorded as failed, with 19 of 20, and its log shows one break that ended in an error, as the package says. The comparison run records the runner hashes 449b7d01 and 7526f94f; the second is that of the merged runner 3d37249.

Reproduced in a scratch clone of my own (aud-r1-t33b, amended protocol put in, interpreter of rl-engineer-T3.4, whose storegym equals the branch's src):
- the tests of run 1 on the branch alone: 192 passed, 5 failed. All five are test_estimation_fallbacks_are_written_for_the_heuristic_only, the test of the field that T3.1 removes. With test-engineer's cf54dfd merged in my clone, tests/runner gives 38 passed, so the three groups have the 208 of the expected page;
- the comparison of run 2, against c065f84: exit 0, 17 runs, 33 episodes, 0 differences;
- the play of run 3, outside the harness: the line by SKU is as section 4 prints it, and the record's digest is 1e7f2e4c, the same as the one I recomputed from the filed R-20261225-065335-f2d560;
- four breaks of my own on t42d's form of this code: the file written for basestock too, heuristic writing none, static_profit in dev runs, and the hash taken from the parsed world. All four are caught.

By reading: the line is written and its file closed before the record is written, so a record cannot stand without its line. The five arms of 5.1 write the file in every kind of run, and no other arm does.

Not done: a rerun of the author's 20 breaks and of the reader's check R-20261228-015103-3e2853; Linux. The guard refused one inline script of mine because it named the ledger folder; I did not rephrase it.

## Findings
- [blocking] The acceptance asks for a comparison from main and for the merge. Neither can exist yet: V17 and W19 wait for Hari, and T3.1 is in review. The three runs of the expected page are open. This is known and stated in the package. I found nothing in the code that has to change.
- [major] Nothing keeps the new file out of a public repository. by_sku.jsonl holds each item's profit. On stores built from M5, D-0307 keeps such files out of git. The .gitignore of main and of the branch excludes blobs/ under results/ but not by_sku.jsonl, and the lab's closing step is git add -A. No store has been built from M5 yet, so nothing has leaked. The package names Q-039, but no task or gate stops a run on an M5 store before it is answered. The trajectories of official runs, which are by SKU and day, are not excluded either; they are older than this task.
- [minor] The package gives 208 passing tests without saying that they were run on a trial merge. On the branch alone five fail until cf54dfd is merged, and cf54dfd is not on main. The expected page has it as a condition (section 2, item 2); a reader of the package alone would be misled.
- [minor] The record is out of step with the work: T3.3b stands as todo, while five registered runs and this review are filed under it. A ledger note of 00:38 said that the work would make no registered run before its dependencies close.
- [minor] The ledger gives main's commits for these runs, while they tested a trial merge (d111dd1) that is on no branch. The runs from main will not have this problem.
- [minor] The 20 breaks are kept only in a run's folder, and the expected page has no such run from main. T4.2d's list, which will be on main, covers the order of the two files but not the content of the line by SKU.
- [minor] The package says which verdict would be the honest one if nothing is found, and gives the lead's own conclusion. I set both aside.

## Questions
1. What stops a run on a store built from M5 before by_sku.jsonl, and the trajectories, are kept out of git? Name the task or the gate.
2. Will cf54dfd be merged with T3.1, and does the merge list say so?
3. Will the breaks of the line by SKU be kept where they can be run again before T4.4 freezes the file?

## Verdict
revise. The code meets the text of 5.1 that it has to meet, and my own comparison, play and breaks agree with the author's reports. I found no fabrication and no record that changes in any way but the three that were decided. What is missing is the merge, the three runs from main, and a written answer on what keeps figures of single items out of the public repository. With these I would pass it.
