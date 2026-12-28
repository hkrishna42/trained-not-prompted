<!-- task:T4.2d | reviewer: prof-rl | verdict: pass | 2026-12-28T07:11:41Z | S-0445 -->
## Evidence checked
Round 2, on main. The code is merge 9b3a2be, with parents 1951e45 and 516e122. git diff 9b3a2be HEAD and git diff 5cfa320 HEAD over experiments/, src/ and tests/ show nothing, so what I read is what the four runs played.

Read: the package's round 2 section; docs/review_responses/T4.2d-round1.md; the expected page at 516e122; git diff 3666716 516e122 of evaluate.py, access.py, the breaks and comparison scripts and the runner's and static check's tests; D-0345, D-0348, D-0371, D-0377; the events cited, 3637 and 3638 among them; env_spec 14.5 as now in force; tasks T3.3a, T3.5, T3.5a, T3.5b and the notes filed under them.

The code since round 1: experiments/evaluate.py changed in its docstrings only. src/storegym/access.py refuses more.

The four runs, each at commit 5cfa320, a clean tree by the record, exit 0, against the page written before them:
- R-20261228-065208-709fa3, tests: 609 passed, as the page and event 3593 say. The test that failed in round 1 for want of the new protocol text is among them.
- R-20261228-064758-e3393c, comparison: 9 arms, 17 episodes, step 1 empty for all nine, seed rule changes pto and random only. The before commit is the merge's first parent. The three runner digests are the page's.
- R-20261228-065211-cf5b56, breaks: 67 of 67 caught, none survived, 38 selections pass unchanged. I read which test failed for each. The runner digest is the same dc9e15bc as in the comparison.
- R-20261228-065157-67f117, one run through the harness. I compared its record with R-20261225-065335-f2d560 myself, field by field with jq: 50 SKUs, 180 days, only the run ID and the campaign differ, and the six fields that stand in one record alone are those the page leaves out. arm_process.jsonl holds the command, parent command, five variables, file hash and first-message hash that the page names, and nothing that names the episode.

The ledger's run_start events for this task: twelve runs, eight of the author's and four of run-operator's. Each of the four commands was run once from main; there is no discarded or repeated run among them.
./h check: 16 PASS, no FAIL. ./h run list --kind official: none, so the test seal is unused.
Order of tests and code by git log: test-engineer's first tests bf042b2 precede the code 1b5d4d0.
R-20261228-044836-e7ba78: 10 of 10 PPO episodes of 50 SKUs and 180 days give the same profit and counts through the runner as beside the simulator.

Not run: no test of my own. The guard refused a scratch clone and a single test file with the prepared interpreter, and I tried no other way. I rely on the registered runs and on reading. The digests of files are the runs' own and were not recomputed by me.

A correction to my round 1 report: it says equality was shown on worlds of 21 to 35 days. The PPO test's world has 10 days.

## Findings
Nothing stands against a pass. My round 1 findings, by their order there:
- Finding 1, the four runs from main: closed. They exist and match the page.
- Finding 2, PPO's dev checkpoints beside the simulator: answered. D-0345 point 2 sends every scored dev episode of PPO through the runner from T3.5's first run, names rl-engineer, and lets nothing from crosscheck.evaluate() choose anything or be printed. Notes 3316 and 3386 carry it into the briefs of T3.5a and T3.5. The cost was measured, and it counts against ppo in E. T4.2d needs no more, since T3.5 has not started.
- Finding 3, the alias _os: closed. It is on the list as a whole word, with a test. By D-0348 the new list refuses 59 of the 63 working routes that the search found, and names the four left to the reading. The author also found two holes that I had missed: the import of the runner itself, and a declared encoding that hides every name. Both are refused and tested.
- Findings 4 to 8: answered. The table of arm seeds is on the audit's list (3387, 3614). The start list is now held by a copy written out in a test, with breaks for -P, the bytecode variable and the src path.
- My four questions are answered with evidence. The recount of PPO's inputs has an owner, a scope that includes S8 and a consequence (D-0345, 3541). The clip flags are filed for the paper (3491).

What remains, none of it a condition of this pass:
- [minor] VECLIB_MAXIMUM_THREADS has no owner on record. The package says that T3.5a sets it. I found no ledger event after 3570 that names the variable, and neither T3.5a's acceptance nor its notes have it. Please file it under T3.5a. It should be in force before the first scored dev run, because pto solves linear systems and PPO multiplies matrices.
- [minor] T3.3a is not made to wait for T3.5a in the task list. D-0371 wants the refusal of stale compiled files on main before T3.3a, but T3.3a depends on T3.1 and T3.3 only, and its notes name T4.2d and not T3.5a. Please add a note there.
- [minor] The runner takes missing and negative counts from an arm's process (event 3637, C2). A model arm that loses its counts is recorded with 0 fallback days, which flatters it. No score reads them, official runs are recounted from the call log, and 3638 gives the repair to T3.5b before T4.4. T3.5b's acceptance does not mention it, so its reviewers should be pointed to 3638. Until then no fallback count of a model arm should be quoted from a record.
- [minor] Acceptance (3) says that test-engineer's tests come first. That holds for the arm files and conditions the acceptance names. Seven further conditions got their tests from the author after the code, and the round 1 tests also came after it. This is disclosed commit by commit, and test-engineer took each of the 19 conditions held by the author's tests alone out of the runner and saw them turn red (3637). I accept that as the check by a second person.
- [minor] The page asks for the runs one at a time. The tests and the breaks overlapped by about eight minutes. Both work on copies or temporary folders, and I see no way that this changed an outcome.

## Questions
None that has to be answered before this pass. For T3.5b, which I also review: does its acceptance take in the three repairs of event 3638, or do they stay in the brief alone?

## Verdict
pass. All six parts of the acceptance are met, with the disclosed limit on who wrote some tests and when. The arm's process gets what the text allows and nothing else, now tested on every message of two episodes for four kinds of arm. Records are equal to the last digit for every arm file that exists, before the seed rule is switched on. The four runs came out as fixed beforehand, at one commit and without repeats. Both majors of round 1 are answered, one by a decision and one by code with tests. This pass covers T4.2d's part of the runner only. It does not vouch for T3.5a, T3.5b or T4.6, which change the same file before T4.4, nor for any scored run made before the refusal of stale compiled files and the thread variable are in.
