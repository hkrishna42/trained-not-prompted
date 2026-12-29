Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:22:06Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5196 events.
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
Last handover (2026-12-29T16:13:50Z by lead):
  Eight branches are merged and pushed (origin/main 8a264c20). analysis/tests in the joined copy: 1709 of 1710; the one failure depends on the order of its file and is repaired on the branch of T2.10 (2472ca6d1510424e29318cf63bf4293687556488, not merged yet). Runs from main, all exit 0: open check record R-20261229-160750-76852d and the count of short covers R-20261229-160821-9bf361 (both cleared by the integrity-auditor and committed), slow_tail R-20261229-160845-397ad6 (42, 26, 35 of 200 as expected), T2.9d 143 passed R-20261229-160756-b104a3, T3.14a 70 passed R-20261229-160854-481a00 and 60 of 60 faults R-20261229-160909-00eaab, T4.4a 299 passed R-20261229-161151-ae0669, the calibration rep
  NEXT: (1) Nothing is pushed until the integrity-auditor has answered whether the public weekday rows of the realism run, together with R-20261229-160821-9bf361, narrow anything down; if they do, that record is changed before any push. (2) After its look at R-20261229-161143-2f5e48: commit the folder, put the new link and hash into docs/calibration_report.md, write T2.6e's package, request prof-stats and
  RISKS: The merge of the eight branches was made in the same command that showed the failed test; its cause was found before the push. T2.8: one class has five cases, each another item; the reviewer is asked whether the wording can stand on that. An early scratch estimate says that the end-game probe may fi
Reviews not yet passed:
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
