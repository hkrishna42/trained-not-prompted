Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:46:18Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5238 events.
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
Last handover (2026-12-29T16:37:35Z by lead):
  T2.10 round 1: prof-or and prof-stats both ask for changes of text, no verdict or figure that they compared is faulted, no new run. The findings and the lead's rulings are with stats-analyst a1f46e131af982887 (answers in docs/review_responses/T2.10-round1.md). Main point: the price row's lean is signed for cuts and reversed for rises, so the net is unknown. T2.9d round 1: red-team passes with one major, prof-stats asks for changes; test-engineer aaa03ae7abceca77b repairs. T2.6e: prof-or has filed, prof-stats ad54cd327b526fba3 not yet. T3.6a: prof-rl has filed, test-engineer a5452263ab34b2802 not yet. The amendment is drafted on a page (D-0579, protocol-author a2a2bf4cf076dbac4), and the one-
  NEXT: (1) When test-engineer a5452263ab34b2802 has filed T3.6a: send both reports to stats-analyst aa412bd39481d5bb5 with rulings; prof-rl's blocking point is a late second run of attempt 0. (2) When run-operator a250b2c990fa84423 reports runs 11a and 11b: fill in RUN_37 and OUT_37 in docs/review_packages/T3.7e.md, commit, request round 3, send it to integrity-auditor affff3555a477e554. (3) Read, scan a
  RISKS: The new text of docs/realism_report.md needs the integrity-auditor's look before it reaches main. T2.4d stays on the list (note of today). The amendment needs reviews and Hari's signature, together with T2.9e's change if the end-game probe fires. Not pushed: everything after 3011c5cc. Five run folde
Reviews not yet passed:
  task:T2.10 prof-or: revise (docs/reviews/task-T2.10__prof-or__r1.md)
  task:T2.10 prof-stats: revise (docs/reviews/task-T2.10__prof-stats__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T2.6e prof-stats: revise (docs/reviews/task-T2.6e__prof-stats__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
