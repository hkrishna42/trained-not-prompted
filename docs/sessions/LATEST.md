Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T17:31:55Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 76/142 done. Ledger: 5333 events.
In flight:
  T2.8 [in_progress] baseline-engineer: Reference policies and the sanity ladder
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
  T3.7f [in_progress] stats-analyst: The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a [in_progress] stats-analyst: The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
  T2.9d [in_progress] test-engineer: The simulator attack's programs: the end-game probe with its controls, the extreme policies and the search, on constructed stores
  T3.6a [in_progress] stats-analyst: The verdict program for T3.6's tuning loops: the heuristic's attempts 6 to 30, pto and ppo
  T4.4a [in_progress] llm-engineer: The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T4.2e [in_progress] llm-engineer: A reply under another model's name: the client and the runner follow protocol v1.11.0
  T0.11 [in_progress] sim-engineer: The harness patch that lets a finished official run stand after a change that Hari has signed: prepared, tested and reviewed, for Hari to apply
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.9e sim-engineer       The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
  T2.10b stats-analyst      The later count on simulated sales whose weeks hang together
Last handover (2026-12-29T17:31:48Z by lead):
  T2.6e: the calibration report was made again with D-0581's check in it (R-20261229-172633-197003; the check R-20261229-171332-cc2735), cleared by the integrity-auditor (events 5319, 5325), committed at bc82c1a9, and round 2 is filed by both reviewers; calibration-analyst was told to close the task. T2.9e: D-0600 fixes what D-0310 left open, before any run under T2.9; test-engineer a9f98a39c9e86b2fe brings the tests in line. T2.8: D-0601 takes sku_days out of the second analysis; baseline-engineer changes the code. Sixth amendment: closed text at 508fda2c; prof-rl (5327) and integrity-auditor (5329) asked for narrower words in A11.5 and A5.1; the joined passage is in the scratch file rec/a115
  NEXT: Read the tests' result of mg-25 (counts against ids.txt); if all pass, merge 0b035595 and then 2dd8a05e, tell stats-analyst a21f49a7f7e70c9db (T3.7f), and have run-operator make the runs from main. Then the two answers on A11.5, the final hashes, the pages to main as files, and the words for Hari.
  RISKS: The words for Hari at 508fda2c carry old hashes and must not be signed. T2.8's run waits for the auditor's look at the changed lines. The folders on docs/ops/kept_out_runs.txt stay out of git, so never git add -A.
Reviews not yet passed:
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
