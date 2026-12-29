Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T16:11:26Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5171 events.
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
Last handover (2026-12-29T16:00:07Z by lead):
  T2.8's ladder is made: R-20261229-143020-5a4d0d (random), R-20261229-150810-e748ed (naive), R-20261229-153217-934c2a (basestock), R-20261229-154813-15cd02 (ladder), all exit 0 and clean. ladder_holds true, 36 of 36 worlds in order, 180 replayed, capacity-clip share 0.00011 against the limit of 0.05; every short_cover group is closed (numbers of items only). The integrity-auditor cleared the files (event 5146) and they are committed; by_sku.jsonl stays here. Eight branches are read and scanned and wait for the merge, seven named in the last handover, with T2.8's count now at 199d8dec8ed349176d75fb9626cffe660e0beca3, and T3.7e round 3 at 153d14b00f064036ca0f99f5829878ae7691ae3d (D-0562, D-0563
  NEXT: (1) When the analysis tests on mg-22 have passed: merge the eight branches one at a time, compare main with mg-22 after joining 199d8dec there too, ./h check, freeze verify, push. (2) Runs from main by run-operator: cover_split (T2.8-expected.md, section 7), open_check and then calibration_report (T2.6e), slow_tail (T2.10), one test run for each of T2.9d, T3.7e, T3.14a, T3.6a (three commands), T4.
  RISKS: The episodes.jsonl of any later run on the study's worlds goes into git only after a look of its own (event 5146 and the lead's note on T2.8); this is settled for the official runs before T3.12. T2.8 is not reviewed yet, and P39 is judged only with D-0561's count. The ladder says that sensible play 
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
