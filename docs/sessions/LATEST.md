Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T21:46:47Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 67/139 done. Ledger: 4846 events.
In flight:
  T2.6 [in_progress] sim-engineer: Define train, dev, test and shift worlds
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.5b [in_progress] llm-engineer: The days that were played stand: the runner keeps them, and a retry plays them from file
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T3.3e [in_progress] stats-analyst: The programs of the first pilot: the keep rule, the report on its first runs, the count of cases that were expected to pay, and the check that the shifts bite
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.7c sim-engineer       The end-of-episode summary tells its counts in bands, so that no model learns an episode's length from it
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-28T21:46:45Z by lead):
  T2.6 is started (event 4841). sim-engineer held its acceptance and its row in protocol 10.10 against what will show each thing (event 4843) and found two gaps, closed by D-0529: prof-rl is added as reviewer of the list of fixed inputs, and test-engineer writes tests/worlds/test_study_index.py, which reads the study's own worlds/index.json and is red until the index is committed. No world is written yet. Run 1a of part D, R-20261228-212233-2de633, is still going, no failure in its log so far. The rest stands as in the handover before this one.
  NEXT: (1) When run-operator (agent a0b672f3eeff40f52) reports scratchpad/run-env-t26 filled, the integrity-auditor (agent a039c05dd106696e1) gets scratchpad/rec/brief-audit-t26.md, part 1. After its YES the lead files the note with the conditions line by line and sends the go for the one command of docs/ops/merge_day/brief_T2.6.md, section 2. Nothing is committed on main from the filling until that run 
  RISKS: Nobody opens or hashes blobs/world-secret.txt or anything under worlds/sealed. Never a second writing without a decision. Never git add -A. A line in .gitignore for the three run folders that stay out is Hari's to add and goes into the next batch, with Q-044.
Reviews not yet passed:
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r2.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
