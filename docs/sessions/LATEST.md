Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:26:33Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5208 events.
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
Last handover (2026-12-29T16:22:23Z by lead):
  Round 1 is filed by all reviewers of T3.14a (prof-rl, prof-stats) and T4.4a (integrity-auditor, prof-rl); findings and the lead's rulings went to the authors (stats-analyst a20211d23402b1712, llm-engineer a2aa4af7513646c30), who repair and answer in docs/review_responses/<task>-round1.md. T2.9d: prof-stats has filed, red-team not yet; nothing goes to the author before that. T2.8: test-engineer at work. origin/main is 3011c5cc. The integrity-auditor cleared R-20261229-160821-9bf361 beside the public weekday rows; R-20261229-161143-2f5e48 (calibration report) stays out of git because of one wrong column. Two small branches are ready and tested together in the scratch copy mg-23 (a32e9dc1): T2.
  NEXT: (1) When run-operator a250b2c990fa84423 says that run 9 (compare_t36a, R-20261229-161822-c6e12c) has ended: merge 17d608dc and 2472ca6d one at a time, compare main with mg-23, ./h check, freeze verify, send run-operator the new commit. It then makes the calibration report's run again first and goes on with run 10 (breaks_t36a) and run 11 (analysis/tests for T3.7e); lane b is suspended until then. 
  RISKS: Reviewers' limits (scratchpad, rec/review-limits.md) were corrected twice; three reviewers opened the tracker entry before they had read them, and each says so in the report: it held no verdict. The T3.14a sentences change before any curve exists and need both reviewers' word. Seasonal, event and SN
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
