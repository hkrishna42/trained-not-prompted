Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T18:33:05Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 79/142 done. Ledger: 5400 events.
In flight:
  T2.9 [in_progress] red-team: Break the simulator before a learner does
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.7f [in_progress] stats-analyst: The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a [in_progress] stats-analyst: The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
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
Last handover (2026-12-29T18:32:57Z by lead):
  T2.9: step 1 done (R-20261229-181807-6c55b2; events 5383, 5389); step 2 goes on with run-operator a302e6c3ee73ed137 (naive dev R-20261229-182147-3a786c ended; naive train R-20261229-182838-2b7724, oracle dev R-20261229-182848-57973b, oracle train R-20261229-182857-d694fb). Commands of steps 2 to 4 are in the scratchpad folder t29. T4.4a merged at f89dc69d, two runs from main as expected, round 2 asked of integrity-auditor and prof-rl (01bffaca). T0.11: integrity-auditor asks for a revision (three blocking); test-engineer has not filed. T3.14a's repair is written (D-0606), its planted faults still run. T3.6a (01d36397) and T3.7f (e6aca535) are read and scanned and are tested together on the c
  NEXT: When mg-30's tests have passed: merge 01d36397, then e6aca535, compare the tree, runs from main, T3.6a's round 2 and T3.7f's first review. When test-engineer has filed on T0.11: send both reports to sim-engineer ac6343410089ba62b. When the oracle's runs have ended: red-team a3af836ee993fc8bc starts steps 3 and 4.
  RISKS: The folders of T2.9's step 2 stay closed and nothing of T2.9 goes into git before the integrity-auditor's look. No merge that touches src/storegym, naive.py, oracle.py, refdp.py, refmodel.py, evaluate.py or uv.lock until step 3 has ended. After step 3 no commit before red-team's word on pairs_left. 
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r2.md)
  task:T0.11 integrity-auditor: revise (docs/reviews/task-T0.11__integrity-auditor__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
