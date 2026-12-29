Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T19:14:24Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 80/142 done. Ledger: 5422 events.
In flight:
  T2.9 [in_progress] red-team: Break the simulator before a learner does
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.7f [in_progress] stats-analyst: The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a [in_progress] stats-analyst: The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
  T3.6a [in_progress] stats-analyst: The verdict program for T3.6's tuning loops: the heuristic's attempts 6 to 30, pto and ppo
  T4.2e [in_progress] llm-engineer: A reply under another model's name: the client and the runner follow protocol v1.11.0
  T0.11 [in_progress] sim-engineer: The harness patch that lets a finished official run stand after a change that Hari has signed: prepared, tested and reviewed, for Hari to apply
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.9e sim-engineer       The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
  T2.10b stats-analyst      The later count on simulated sales whose weeks hang together
Last handover (2026-12-29T19:14:15Z by lead):
  T4.4a is done (runs R-20261229-190214-75592e, 374 passed, and R-20261229-190236-0b23df, 97 of 97 faults caught; the last repairs came after both passes and were read by the lead alone). Merged: T3.6a (dffc1f45) and T3.7f (c8241c07) after 1,999 of 1,999 analysis tests on the joined copy; T3.14a's last repair (599dab14, D-0608) after both reviewers passed round 3, 152 tests on the joined copy. Run-operator a250b2c990fa84423 makes T3.6a's three runs, then T3.14a's two (152 passed; 127 of 127). T3.7e: the repair for round 3 is ready at f7868375 (D-0607), read and scanned by the lead, being tested on the copy mg-33 (background shell bzmtl50bu, output mg-33-out; 9 of 40 parts, none failed). T3.7f'
  NEXT: On the run-operator's report: commit the run folders by name, write round 2 of docs/review_packages/T3.6a.md and ask prof-rl a159bed2695d2a6be and test-engineer a5452263ab34b2802; let a20211d23402b1712 close T3.14a. When mg-33 has passed: merge f7868375, runs of test_products.py (382 expected) and breaks_t37e.py from main, then round 4 with the integrity-auditor affff3555a477e554. T2.9: when both 
  RISKS: The folders of T2.9's step 2 stay closed and out of git; no merge that touches src/storegym, naive.py, oracle.py, refdp.py, refmodel.py, evaluate.py or uv.lock before step 3 has ended. Nothing after d06f6df3 is pushed. The amendment waits for Hari's note on T2.9. Never git add -A: some run folders m
Reviews not yet passed:
  task:T0.11 integrity-auditor: revise (docs/reviews/task-T0.11__integrity-auditor__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
