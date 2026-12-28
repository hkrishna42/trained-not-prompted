Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T21:20:06Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 65/138 done. Ledger: 4806 events.
In flight:
  T2.4 [in_progress] calibration-analyst: Fit and stress the demand model
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.5b [in_progress] llm-engineer: The days that were played stand: the runner keeps them, and a retry plays them from file
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T3.3e [in_progress] stats-analyst: The programs of the first pilot: the keep rule, the report on its first runs, the count of cases that were expected to pay, and the check that the shifts bite
Runs without an end for more than a day (if nothing of one runs any more: ./h run close <ID> --actor <who> --reason ...):
  R-20261226-031953-e97e17 smoke t3.3c-review-scratch, started 2026-12-26T03:19:53Z
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.7c sim-engineer       The end-of-episode summary tells its counts in bands, so that no model learns an episode's length from it
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
Last handover (2026-12-28T21:20:04Z by lead):
  The report program of T2.4 has its fifth version, with env_spec 1.8.0's second sentence: 4b50581e059fb10f906a9393238ca5f2d86d2b5a on branch worktree-agent-a11820b3acddd2b56, not merged. The lead read the program's whole change; gitleaks and the trip words are clean; all of tests/calibration runs on the scratch copy mg-6 (4699d7e6). The counts need not be made again. Runs from main with exit 0: R-20261228-210137-6df9ae (A.1, the counts, not committed, nobody has read it), R-20261228-210138-aa1a45 (349 passed), R-20261228-210429-a0bc08 (1553 passed), R-20261228-210431-3db5b3 (218 passed), R-20261228-211338-f5c735 and R-20261228-211348-32fa26 (T3.5c's budgets); the last five are committed in 8c
  NEXT: (1) Read scratchpad/mg-6-cal.log: if all of tests/calibration passed, merge 4b50581e with --no-ff between two of run-operator's runs, compare with mg-6, ./h check, push; then run-operator makes A.2 of docs/ops/merge_day/next_runs.md with R-20261228-210137-6df9ae as RUN-1; then the integrity-auditor reads both records before they are committed; then the lead rewrites docs/calibration_report.md and 
  RISKS: Never git add -A: three run folders stay out for good, and R-20261228-210137-6df9ae until the auditor has read it. The packages of T3.3e and T3.7e say that the lead has compared keep.py with protocol 4.2 of v1.11.0 by reading only. No more than two agents at once until 2 January 2027.
Reviews not yet passed:
  task:T2.4 prof-stats: revise (docs/reviews/task-T2.4__prof-stats__r1.md)
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r1.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
