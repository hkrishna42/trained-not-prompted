Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T21:40:29Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 66/139 done. Ledger: 4831 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.5a [in_progress] calibration-analyst: P42 share check: perishable SKUs unprofitable at list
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
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-28T21:33:20Z by lead):
  T2.4's report program is merged (ab01d33b; all of tests/calibration 652 of 652 on the joined copy, outside the ledger) and the report's fifth version is made: R-20261228-212232-ace782 at a744f6fb, with the counts R-20261228-210137-6df9ae. Neither is in git: a fresh integrity-auditor reads both and the two changed pages (docs/calibration_report.md, docs/review_packages/T2.4.md) now. T3.5c's runs 7 and 9 equal the first round's (cmp and diff of the page print nothing), run 2 caught 115 of 115. prof-stats' second round on T3.3e is revise (event 4807), all findings accepted: test-engineer's tests 02cddd89 and stats-analyst's fixes 21dfe356 are written, read by the lead, clean in gitleaks, not me
  NEXT: (1) Auditor (agent a039c05dd106696e1): if both records may be committed, commit them with the two pages (in the package replace @AUDIT by the note's event number and words), push, ./h review request for T2.4, send prof-stats (a context other than the rulings', ac460ee06afa4d368 did round 1). (2) Read scratchpad/mg-7-ana.log and the output of the test of tests/test_keep.py; when run-operator (agent
  RISKS: Never git add -A. The lead's sentence in T3.3e's package that keep.py already followed v1.11.0 was wrong; it is corrected with round 3. No code is merged while run-operator's part D runs. No more than two agents at once until 2 January 2027.
Reviews not yet passed:
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r2.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
