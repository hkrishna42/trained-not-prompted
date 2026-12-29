Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T14:59:58Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 75/141 done. Ledger: 5132 events.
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
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T4.2e llm-engineer       A reply under another model's name: the client and the runner follow protocol v1.11.0
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.9e sim-engineer       The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
Last handover (2026-12-29T14:41:00Z by lead):
  Hari's approval (event 5098) is recorded, Q-044 answered, the hold on the study's worlds lifted. T2.10's one read of the recorded sales is made under D-0558: R-20261229-143456-038866, exit 0, clean; integrity-auditor's looks before and after say yes (events 5107, 5108, 5122), also on single items; its open files are committed. Held out: 4 rows unlike the data (daily sales in volume groups 1, 4 and 5; price response of the items set at the low edge), 10 within the limit, 5 not settled. The cause of the four is not known. T2.6b passed (event 5112) and is closed (event 5120); its major finding is answered in docs/review_responses/T2.6b-round1.md, and D-0561 orders a count that splits the short 
  NEXT: (1) T2.8: run-operator a5895b9336367dbd1 has runs 1 to 3 going (first: R-20261229-143020-5a4d0d), then run 4; until they have ended nothing is merged under src, experiments, tests, scripts or configs. Then the lead looks at run 4's result.json, the integrity-auditor at the capacity groups before the commit, and test-engineer reviews. (2) When the joined copy's tests have passed and T2.8's runs hav
  RISKS: The simulator is not changed because of T2.10: a change after this look is a deviation. No text says that demand tripled in the SKUs with a short cover before D-0561's count. The decision on train-v1 has to name exactly one official run of naive and one of oracle, or T3.14a's program stops (note on 
Reviews not yet passed:
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r2.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
