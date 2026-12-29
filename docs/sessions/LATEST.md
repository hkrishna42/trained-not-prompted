Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:54:03Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5254 events.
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
Last handover (2026-12-29T16:47:26Z by lead):
  T2.10's page is rewritten after round 1, cleared by the integrity-auditor (event 5234) and merged; round 2 is with prof-or a04f7e4df83277b5a and prof-stats ad54cd327b526fba3. T2.6e round 1: prof-or passes, prof-stats asks for changes; calibration-analyst a3c8b4f02b31a4a90 repairs. D-0581 (the expected spread of the draws, in the form of event 5232: the limit first, confirmed by prof-stats) and D-0582 (one pooled figure for the calendar effects beside H2) are recorded. The amendment page v1.12.0 is with protocol-author a2a2bf4cf076dbac4 for the changes of event 5233. T3.7f is built (dab903c8, 97 of 97 faults caught by the author's count), not merged: it waits for T3.14a, which changes the sam
  NEXT: (1) When R-20261229-163755-676dcb has ended (run-operator a250b2c990fa84423 reports): fill in RUN_37 and OUT_37 in docs/review_packages/T3.7e.md with both runs, commit, request T3.7e round 3, send it to integrity-auditor affff3555a477e554; only then merge code. (2) T3.14a (a20211d23402b1712) and T4.4a (a2aa4af7513646c30): joined copy mg-24, tests, merge T3.14a first, then tell stats-analyst a21f49
  RISKS: The branch of the amendment page is NOT merged: its commit b86042f6 holds words that the auditor refused. The finished page comes to main as a new file. No number of drawn SKUs by department stands anywhere (event 5232). Nothing after 3011c5cc is pushed. Load is about 24 on 10 cores: no further heav
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T2.10 prof-or: revise (docs/reviews/task-T2.10__prof-or__r2.md)
  task:T2.10 prof-stats: revise (docs/reviews/task-T2.10__prof-stats__r2.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
  task:T2.6e prof-stats: revise (docs/reviews/task-T2.6e__prof-stats__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
