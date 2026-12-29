Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:37:12Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5220 events.
In flight:
  T2.8 [in_progress] baseline-engineer: Reference policies and the sanity ladder
  T2.10 [in_progress] stats-analyst: Realism report: simulated against held-out data
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
  T3.7f [in_progress] stats-analyst: The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a [in_progress] stats-analyst: The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
  T2.9d [in_progress] test-engineer: The simulator attack's programs: the end-game probe with its controls, the extreme policies and the search, on constructed stores
  T3.6a [in_progress] stats-analyst: The verdict program for T3.6's tuning loops: the heuristic's attempts 6 to 30, pto and ppo
  T4.4a [in_progress] llm-engineer: The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T4.2e [in_progress] llm-engineer: A reply under another model's name: the client and the runner follow protocol v1.11.0
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.9e sim-engineer       The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
Last handover (2026-12-29T16:31:24Z by lead):
  Merged into main: T2.6e's removed column and T2.10's page and test (2a613090; equal to the tested copy mg-23). The calibration report was made again, R-20261229-162503-6037e9, cleared by the integrity-auditor and committed; docs/calibration_report.md links to it. T3.6a's runs from main: 406 passed R-20261229-161126-919aa6, old modes unchanged R-20261229-161822-c6e12c, 66 of 66 faults R-20261229-162521-36c9aa. D-0577 adds prof-or to T2.10, because prof-stats' role had a hand in T2.10a's rules. Five tasks are under review: T2.8 (test-engineer a3f634ce39e841df7), T2.9d (red-team a2716f39d530674a4; prof-stats has filed), T2.10 and then T2.6e (prof-or a04f7e4df83277b5a, prof-stats ad54cd327b526fb
  NEXT: (1) When run-operator a250b2c990fa84423 reports runs 11a (R-20261229-162524-bd29e9) and 11b: fill in RUN_37 and OUT_37 in docs/review_packages/T3.7e.md with both runs, commit, request T3.7e round 3 and send it to integrity-auditor affff3555a477e554. (2) When red-team has filed T2.9d: both reports to test-engineer aaa03ae7abceca77b. (3) Nothing is merged under src, experiments, analysis, tests, scr
  RISKS: The report's run names commit 2a613090 in the ledger and 56c79d31 in result.json, because the lead committed while it started; no code differs. Do not commit in the main checkout while a run starts. Open for Hari later in one signature: the amendment, and T2.9e's change if the end-game probe fires. 
Reviews not yet passed:
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T2.10 prof-or: revise (docs/reviews/task-T2.10__prof-or__r1.md)
  task:T2.10 prof-stats: revise (docs/reviews/task-T2.10__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
