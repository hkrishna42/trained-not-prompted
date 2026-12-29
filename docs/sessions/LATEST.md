Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T17:56:49Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 77/142 done. Ledger: 5356 events.
In flight:
  T2.8 [in_progress] baseline-engineer: Reference policies and the sanity ladder
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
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
Last handover (2026-12-29T17:56:40Z by lead):
  The sixth amendment is final and before Hari: page a3d114e1..., words docs/ops/merge_day/amendment-v1.12-words.txt (2ed8f03b...), on main at 80c12a4c; the lead rebuilt both documents and got the three hashes that the words name (protocol 13ef8ce1..., env_spec 04fae043...). It is not in force. T2.8: merged at b88511e0 (D-0601), second analysis R-20261229-174552-ed945c equal to the first in every shared metric, cleared by the auditor (event 5348), committed at 534952fc, round 2 with test-engineer. T2.9d: round 1 repaired at 0441c05e, read and scanned by the lead, its two test files run on the joined copy mg-27; the brief of T2.9 has the new sentences. T3.14a and T4.4a are still under test on m
  NEXT: Read the auditor's ruling on C4 and run ./h check; then the test results of mg-27 (T2.9d) and mg-25 (T3.14a, T4.4a), and merge one branch at a time. Look in the ledger for Hari's note on the amendment (task T2.9); if it is there, apply docs/ops/merge_day/README.md.
  RISKS: No task can be closed while C4 fails. If Hari wants the stricter line in A11, the page, both hashes and the words change. Between steps 2 and 3 of T2.9 nothing may be merged that changes the simulator, the two anchors' files or evaluate.py. Never git add -A.
Reviews not yet passed:
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C4-runs: R-20261229-164936-2c9e2d/stdout.log changed after the run
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
