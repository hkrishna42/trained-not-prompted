Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T18:32:39Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 79/142 done. Ledger: 5399 events.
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
Last handover (2026-12-29T18:15:51Z by lead):
  T2.9d is closed (round 2 passed by prof-stats and red-team). T2.9 has begun with a fresh red-team agent (a3af836ee993fc8bc): section 1 of brief_T2.9.md, then step 1, then the commands for steps 2 to 4 in the scratchpad; attack's seed and split are fixed by a note on T2.9 and in the brief. T3.14a round 2: prof-stats passes with a major, prof-rl asks for a revision on the same point; the author (a20211d23402b1712) closes the CURVES line for a training of any kind and writes one decision for all repairs. T0.11 is merged as documents only (58aba810) and with two fresh reviewers: integrity-auditor a11bafbc0ef0a1d52, test-engineer a584f72aecc0b1d2f. D-0605 keeps P39 at 21 days.
  NEXT: When red-team reports step 1: send run-operator the four commands of step 2 (nobody opens those folders, nothing of T2.9 goes into git before the integrity-auditor's look). When a core is free: the three attack runs. Look for Hari's note on the amendment (task T2.9). T4.4a at 2dd8a05e waits for its author's run of the whole experiments/tests.
  RISKS: Between steps 2 and 3 of T2.9 nothing is merged that changes src/storegym, naive.py, oracle.py, refdp.py, refmodel.py, evaluate.py or uv.lock: T4.2e waits. The computer is loaded, so times are longer than measured. The amendment is not in force until Hari has signed. Never git add -A.
Reviews not yet passed:
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T0.11 integrity-auditor: revise (docs/reviews/task-T0.11__integrity-auditor__r1.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r2.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
