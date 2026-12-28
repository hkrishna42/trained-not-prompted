Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T21:02:36Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 65/138 done. Ledger: 4785 events.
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
Last handover (2026-12-28T21:02:33Z by lead):
  Hari signed T2.9c (event 4767): sixteen points, Q-043 (a), models A MiniMax M4 and B GLM-5.4, their late naming (D-0522). Both reviewers passed the signed version (4770, 4771), the page is placed and frozen: protocol v1.11.0, env_spec 1.8.0, freeze protocol v4 (4773, 4774); T2.9c is closed (4776). T3.5b, the runner, is merged as 0d83ea54 after 334 + 1056 tests passed on a copy under the signed harness. T4.2e is new: the rule on a reply under another model's name, which T3.5b does not have; T4.3 waits for it (D-0523). Pushed up to 0d83ea54.
  NEXT: (1) llm-engineer (agent ad2bc7c2b536a387c) files a note under T3.5b: NOTHING TO CHANGE or CHANGE FIRST. If nothing, tell run-operator (agent a0b672f3eeff40f52) to make part D of docs/ops/merge_day/next_runs.md after its parts A.1, B and C. (2) Start one calibration-analyst in a worktree of its own with the brief scratchpad/rec/brief-t24-v5.md: the report program follows the new sentence of env_spe
  RISKS: Never git add -A: three run folders stay out for good, and A.1's folder until the auditor has read it. Two modified pages of T2.4 stay uncommitted until they are rewritten. protocol-author closed T2.9c counting the deviations lines on the page as the acceptance's line; T7.1a still owes them in docs/
Reviews not yet passed:
  task:T2.4 prof-stats: revise (docs/reviews/task-T2.4__prof-stats__r1.md)
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r1.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
