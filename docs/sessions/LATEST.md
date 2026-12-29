Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T17:42:14Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 77/142 done. Ledger: 5345 events.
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
Last handover (2026-12-29T17:33:21Z by lead):
  T2.6e is done (events 5336, 5337; both round 2 reviews filed; minor findings noted on T7.1a, event 5334), committed at fb16d90a; origin/main is bc82c1a9. Sixth amendment: the joined passage of A11.5 is agreed by prof-rl with one more sentence (event 5335) and by the integrity-auditor up to that sentence (event 5332); protocol-author a2a2bf4cf076dbac4 writes the final commit on top of 508fda2c with that sentence, a clearer reference and a decision that supersedes D-0599. G2 still needs T2.8, T2.9d, T2.9 and the four board reviews. The tests of T3.14a and T4.4a on the joined copy mg-25 are still running.
  NEXT: Take the auditor's line on the added sentence and the author's final hashes; check them, bring the pages to main as files (never merge that branch), and put the one signing command before Hari. When mg-25's tests have ended, compare the counts with ids.txt and merge 0b035595, then 2dd8a05e.
  RISKS: No version of the words for Hari so far may be signed: the hashes change with the final commit. T2.8's run waits for the auditor's look at the changed lines. Never git add -A: kept-out run folders lie in results.
Reviews not yet passed:
  task:T2.9d prof-stats: revise (docs/reviews/task-T2.9d__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T3.14a prof-stats: revise (docs/reviews/task-T3.14a__prof-stats__r1.md)
  task:T3.14a prof-rl: revise (docs/reviews/task-T3.14a__prof-rl__r1.md)
  task:T2.8 test-engineer: revise (docs/reviews/task-T2.8__test-engineer__r1.md)
  task:T4.4a integrity-auditor: revise (docs/reviews/task-T4.4a__integrity-auditor__r1.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
