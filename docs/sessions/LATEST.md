Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T17:12:38Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 76/142 done. Ledger: 5292 events.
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
Last handover (2026-12-29T17:12:26Z by lead):
  The hold on merging is over: R-20261229-162524-bd29e9 (353 passed) and R-20261229-163755-676dcb (1357 passed) cover all of analysis/tests on main. T3.7e round 3 is requested, with integrity-auditor affff3555a477e554. T2.6e: the repair is at a5ffeb2d06068f6e8f848882c0705d49488f12d6 on branch t26e, prof-stats confirmed D-0581's limit (event 5269), the integrity-auditor cleared text and program (5274, 5276, 5279); its tests run on the joined copy mg-24. The sixth amendment: second looks filed (5282, 5285, 5286 with 5287, 5288; 5281 clears the pages for main); protocol-author a2a2bf4cf076dbac4 writes the final version from my rulings. D-0593 supersedes D-0589: the harness that lets a finished ru
  NEXT: (1) Read the result of tests/calibration on mg-24 (scratchpad/mg-24-cal), then merge a5ffeb2d into main and have run-operator a250b2c990fa84423 start analysis.draw_spread once, with nothing heavy beside it and never ended from outside; its record goes to integrity-auditor ad31f08be94e54aab before the first commit; then the calibration report's run, docs/calibration_report.md, docs/realism_report.m
  RISKS: Hari has a real choice in the amendment (A11: does a model lose an episode to a bug in the lab's code around it) and may decline T0.11. The draw_spread run must not take clearly longer than its fixed wait; if it does, push nothing and ask the auditor. Load is about 30, so everything is slow. Five ru
Reviews not yet passed:
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
