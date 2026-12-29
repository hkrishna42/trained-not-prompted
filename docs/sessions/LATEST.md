Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T15:48:46Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5145 events.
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
Last handover (2026-12-29T15:40:36Z by lead):
  Seven branches are read, scanned (gitleaks, trip words) and joined in the scratch copy mg-22, none merged yet: T3.14a 64793a0b39ebe6d6c6a27839b5ee801c625a3f72, T4.4a 8055573afbd330bbfe12a551508fcd6e6c84f9a2, T2.8's count (D-0561) 5a564eb830f615c25be9144a9e6509796694ccc1, T2.9d's text 8d9b57d75fb174ca43d2c3230c5275b3214b7fc9, T2.6e 563a6a4729eddb6dc876f69ffa385445a05513ac, T3.6a 95a1ba70bde9840705869557c9fc8f3ae4b0540f, T2.10's page 3015260a40df177f2f925a182574d59eb02cf67d. Tests on joined copies: tests/calibration 673 of 673, analysis/tests 1625 of 1625 (with T3.14a only), tests/redteam 143, cost rule 299, ladder and cover split 36, learning curves 70, loop 56, pilot runs and keep 350, slow 
  NEXT: (1) When run-operator a5895b9336367dbd1 reports T2.8's run 4: the lead looks at result.json, the integrity-auditor ad31f08be94e54aab at the capacity groups before the commit. (2) Then merge the seven branches one at a time, compare the tree with mg-22, ./h check, freeze verify, push. (3) Runs from main by run-operator: cover_split (T2.8-expected.md, section 7), analysis.open_check and then calibra
  RISKS: For the reviewers: prof-rl on T4.4a's S1 (calls repeated after an outage are left out of a day's cost, the less careful reading), on D-0557's two readings and on the load rule of T3.5; prof-stats on the long runs without a sale in T2.10 (27.2 to 31.6 percent of recorded days in groups 2 to 5 against
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
