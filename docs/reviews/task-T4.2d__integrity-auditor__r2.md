<!-- task:T4.2d | reviewer: integrity-auditor | verdict: pass | 2026-12-28T07:12:07Z | S-0445 -->
## Evidence checked
Read: the round 2 section of the package, docs/review_responses/T4.2d-round1.md, the expected page on main, D-0345, D-0348, D-0369, D-0371, D-0376, and events 3465, 3466, 3495, 3500, 3509, 3565, 3570, 3579, 3593, 3619, 3637, 3638. Of the code: the whole difference of experiments/evaluate.py and src/storegym/access.py between 3666716, which I read in round 1, and main, and that of tests/runner/test_arm_process.py and breaks_t42d.py. evaluate.py differs in docstrings only. I did not open prof-rl's report.

Harness: ./h check --deep has 16 PASS and no FAIL (3,639 events). ./h scan --all shows no unwaived HIGH tripwire; I waived nothing. origin/main is an ancestor of main.

Order of work (acceptance 6): the merge 9b3a2be has 1951e45 as first parent. T3.1's c065f84, the approved text (3c53c21, freeze event 3509) and T3.3b's merge b7f8f40 are in that parent. The kit cefb9c6 and the commit 1b5d4d0 are on main. The two documents have the digests of the page. T3.3a and T4.4 are not started, and the ledger has no official run.

The four runs from main, each at 5cfa320 with a clean tree; every output file has the hash in the ledger:
- R-20261228-065208-709fa3, the tests: 609 passed, the number written down before it in event 3593.
- R-20261228-064758-e3393c, the comparison: 9 arms, 17 episodes, 0 differences of step 1; pto and random changed by the seed rule and no other arm. The three runner digests are those of the page, and I recomputed the first and the last.
- R-20261228-065211-cf5b56, the breaks: 67 of 67 caught. The hashes it records of the runner and three test files are those of main.
- R-20261228-065157-67f117, one run: I recomputed the digest 1e7f2e4c, the line on the arm's process and the 0 of the last command. All as on the page.

My own runs, in a new clone of main with an interpreter whose storegym equals its src: seven breaks of what the arm is given, against the new tests. (1) true unit costs in info and (2) the day in info, the two that survived in round 1; (3) one more field on the last morning only; (4) true unit costs in the observation; (5) the episode length in the first message; (6) the world ID beside a model arm's reply; (7) one harmless variable more. All seven are caught, each by the test made for it.

Not done: I did not rerun the four registered runs (I had reproduced the version of round 1), nor test-engineer's 49 breaks, nor the search behind D-0348. Linux was not tried.

## Findings
My findings of round 1:
- The missing test (blocking): closed. The tests are test-engineer's. They compare every message of every day with a second simulator and hold arguments and variables to a list of their own, not to the runner's.
- The merge and the runs (blocking): closed, as above.
- train_seed for any arm (major): answered. The fault stands, is written on the page, and T3.5a's recorded acceptance has the refusal. No run in the ledger has used the argument.
- The arm's own word (major): answered. The page's list is complete, and the docstring says that the replay does not vouch for the report or the bound. D-0345 names who counts again; for the counts that is me, in T3.10, T6.1a and T4.9.
- Whose tests, and when (major): answered, commit by commit. Acceptance (3) is met for the red team's arms and the three new ones. For the conditions of 0b5b48d the author's tests came after the code. That is a deviation from the letter; it is disclosed, and test-engineer has read these tests, taken each of the 19 conditions out and seen the right test turn red (event 3637). I accept it on that ground.
- The limit of 14.5 (major): answered. The ledger's path and /proc are on the page and on the list for my reading at each freeze. Official scored episodes stay on the lab's Mac unless a decision says otherwise.
- The option -P (event 3379): closed, with a test and a break.

Open, none of them a condition of this task:
- [minor] Several promises that this pass leans on stand in notes and decisions, not in the recorded acceptance of the task that has to keep them: for T3.5a the refusal of stale compiled files (D-0371) and the thread variable (event 3570); for T3.5b the refusal of missing and negative counts and the repair of two tests (event 3638). I review both tasks and will hold them to these.
- [minor] The retry after a signal still gives an arm a second draw. That is the text in force, and the gap I reported in event 3565. T3.5b has to be on main before any official run that plays an episode, as its acceptance says.
- [minor] The page says that the runs are made one at a time. Runs 1 and 3 overlapped for about eight minutes, and all four commands name a separate Python environment that the page does not have. Neither changes an outcome here.
- [minor] The breaks script calls a break caught on any failing test and does not keep the reason. test-engineer read the reasons for all 67 by hand; the next reader would have to do it again.

## Questions
None that has to be answered before this pass. For T3.5a and T3.5b: will the points of the first minor finding be in their packages, each with its test?

## Verdict
pass. The acceptance is met on main: the arm has a process of its own, and tests now fail if it is given anything beyond what 14.5 lists. The records equal the earlier runner's at the same seed, and the four registered runs give what was written down before them. My blocking findings are closed by evidence that I checked, and the majors are answered in writing. The pass is for T4.2d's own part of the runner. It does not cover what T3.5a, T3.5b and T4.6 will change in the same file before T4.4, nor any official run made before those are on main.
