Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T19:02:48Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 79/142 done. Ledger: 5415 events.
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
Last handover (2026-12-29T18:49:31Z by lead):
  T3.14a: round 2's repair merged at 2ad64acf, two runs from main as expected (138 passed; 115 of 115), round 3 asked (bb7a898a); prof-stats has filed, prof-rl not. T4.4a: round 2 filed by both; the author (a2aa4af7513646c30) makes the printout clearer (7b4f9177, not to be merged before its final report). T2.9 step 2: both naive runs ended, the two oracle runs go on (R-20261229-182848-57973b, R-20261229-182857-d694fb; run-operator a302e6c3ee73ed137). T3.6a (01d36397) and T3.7f (e6aca535) are being tested together on the copy mg-30 (background shell b4o6gfjkq, output mg-30-out).
  NEXT: When prof-rl has filed on T3.14a: send the author a20211d23402b1712 both reports of round 3 (prof-stats: a run of experiments.ppo.run with a final seed closes the line whatever its arm; two conditions for D-0606's exception on the index; the stop message). Then as in the last handover: merge after mg-30's result, T0.11 to its author after test-engineer's report, steps 3 and 4 of T2.9 by red-team a
  RISKS: The folders of T2.9's step 2 stay closed; no merge that touches src/storegym, naive.py, oracle.py, refdp.py, refmodel.py, evaluate.py or uv.lock before step 3 has ended. The amendment waits for Hari. Never git add -A.
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T0.11 integrity-auditor: revise (docs/reviews/task-T0.11__integrity-auditor__r1.md)
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C4-runs: results/R-20261229-190236-0b23df is not a registered run
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
