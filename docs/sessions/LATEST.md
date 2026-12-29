Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:57:31Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 76/141 done. Ledger: 5267 events.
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
Last handover (2026-12-29T16:56:10Z by lead):
  T2.10: the page after round 2 is merged (89e294c5), cleared by the integrity-auditor (event 5253); round 3 is with prof-or a04f7e4df83277b5a and prof-stats ad54cd327b526fba3, words only. T2.8 round 1: test-engineer recomputed the ladder and it holds; blocking is that run 4 gives no figure on the short covers. D-0585 (count different items over all worlds), D-0586 (corrects D-0537's reason) and D-0587 (the printing form of event 5250) are recorded; baseline-engineer add7ba4ea5e42bd37 repairs. The amendment draft v1.12.0 is on main as a new file (853af168's page, cleared by event 5247), package docs/review_packages/amendment-v1.12.md. Filed as notes on T2.9: integrity-auditor (event 5254) and 
  NEXT: (1) When prof-stats and prof-rl have filed on the amendment: all four notes with rulings to protocol-author a2a2bf4cf076dbac4; decide prof-or's proposal on A8 (a clause in protocol section 1, H4, on the order target that grows with the lead time) and the auditor's on policy-as-code in A1.2. (2) When R-20261229-163755-676dcb has ended: RUN_37 and OUT_37 in docs/review_packages/T3.7e.md, commit, req
  RISKS: The three runs that are going (R-20261229-163755-676dcb, R-20261229-164922-ae3427, R-20261229-164936-2c9e2d): only the first reads the main checkout's code. The new analysis of T2.8 needs the auditor's look before its first commit. The amendment branch of protocol-author stays unmerged. Nothing afte
Reviews not yet passed:
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T2.6e prof-stats: revise (docs/reviews/task-T2.6e__prof-stats__r1.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
