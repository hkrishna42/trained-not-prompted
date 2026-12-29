Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T18:05:55Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 78/142 done. Ledger: 5368 events.
In flight:
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.7f [in_progress] stats-analyst: The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a [in_progress] stats-analyst: The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
  T2.9d [in_progress] test-engineer: The simulator attack's programs: the end-game probe with its controls, the extreme policies and the search, on constructed stores
  T3.6a [in_progress] stats-analyst: The verdict program for T3.6's tuning loops: the heuristic's attempts 6 to 30, pto and ppo
  T4.4a [in_progress] llm-engineer: The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T4.2e [in_progress] llm-engineer: A reply under another model's name: the client and the runner follow protocol v1.11.0
  T0.11 [in_progress] sim-engineer: The harness patch that lets a finished official run stand after a change that Hari has signed: prepared, tested and reviewed, for Hari to apply
Ready to start (dependencies met):
  T2.9 red-team           Break the simulator before a learner does
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.9e sim-engineer       The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
  T2.10b stats-analyst      The later count on simulated sales whose weeks hang together
Last handover (2026-12-29T18:05:48Z by lead):
  T2.8 is done (round 2 passed; R-20261229-174552-ed945c; P39 stays by D-0605). T3.14a merged at 5b92e4d7 after 1758 of 1758 analysis tests on the joined copy; run-operator makes its two smoke runs from main (section 10 of its page). T2.9d's repairs merged at ebc00cc3 (187 of 187 on the joined copy; same code as the author's runs at 784bfe71); round 2 asked of red-team and prof-stats, package at 758e3c68. C4's finding on R-20261229-164936-2c9e2d is waived by the integrity-auditor (events 5357, 5358); the rule for stopping a run is in the agents' common rules. T3.7f goes on with its merge of main. T4.4a (2dd8a05e) passed its 363 tests joined with main and waits for its author's run of the whole
  NEXT: Take the reports as they come: T3.14a's two runs, then its round 2; T2.9d's two reviews, then a note that fixes T2.9's seeds and number of attack runs, then brief_T2.9.md from section 1. Look for Hari's note on the amendment (task T2.9).
  RISKS: The amendment is not in force until Hari has signed. Section 1 of brief_T2.9.md has points to be shown one by one, U1 and U4 among them. T4.2e, which changes evaluate.py, must not be merged between steps 2 and 3 of T2.9. Never git add -A.
Reviews not yet passed:
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
