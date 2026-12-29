Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T17:11:50Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 76/142 done. Ledger: 5290 events.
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
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.9e sim-engineer       The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
  T2.10b stats-analyst      The later count on simulated sales whose weeks hang together
  T0.11 sim-engineer       The harness patch that lets a finished official run stand after a change that Hari has signed: prepared, tested and reviewed, for Hari to apply
Last handover (2026-12-29T16:58:34Z by lead):
  T2.10 is done (round 3 passed by prof-or and prof-stats; closed by stats-analyst). T3.6a round 1: both reviewers ask for changes and found the same blocking case, attempt 0 run again late; both reports with rulings are with stats-analyst aa412bd39481d5bb5. The sixth amendment: four notes on T2.9 (events 5254, 5256, 5258, 5264), nobody refuses an item in substance; protocol-author a2a2bf4cf076dbac4 writes the third version with a new item A11 (an official run ended by a fault of the lab's own). D-0589: no amendment and no lift of a shared freeze while a model's campaign runs or is unread. T3.7f is at 3f62772c9bfb9a8f7e9d231576ff99bfb6abfdea, not merged; stats-analyst a21f49a7f7e70c9db waits f
  NEXT: (1) When R-20261229-163755-676dcb has ended: RUN_37 and OUT_37 in docs/review_packages/T3.7e.md with both runs, commit, request round 3, integrity-auditor affff3555a477e554; only then merge code. (2) T3.14a (a20211d23402b1712, last commit 4e803be3), then T4.4a (a2aa4af7513646c30, 2dd8a05e): wait for their final reports, joined copy mg-24, tests read before the merge, then T3.7f. (3) The third vers
  RISKS: Two minor points on docs/realism_report.md go in with T2.6e's new report (event 5262). T2.8's new analysis and T2.6e's new records need the auditor's look before their first commit. Nothing after 3011c5cc is pushed. Load is about 20. Five run folders stay out of git: never git add -A.
Reviews not yet passed:
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
  task:T2.6e prof-stats: revise (docs/reviews/task-T2.6e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
