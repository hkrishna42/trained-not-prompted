Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T21:45:31Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 67/139 done. Ledger: 4842 events.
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
Last handover (2026-12-28T21:45:29Z by lead):
  T2.5a is closed (events 4835, 4837): prof-or passed it, P42 stays, D-0528 places the small remarks (T3.8, T7.1). Every condition in section 1 of docs/ops/merge_day/brief_T2.6.md is met and was looked at again: freezes intact, generator and its inputs unchanged since the first fit's commit 3fcb5a32, data manifest verified, one draw of the secret part (D-0431), no unexplained open run. No world is written yet. T3.3e's fixes 21dfe356 pass on the joined copy mg-7 (97692e5d): 1553 of 1553 in analysis/tests, 215 of 215 in tests/test_keep.py, ruff clean, outside the ledger; not merged. Pushed up to 4cb28f6f.
  NEXT: (1) T2.6: sim-engineer (agent aeacecf54d68de3ff) opens the task and notes what shows each thing asked. run-operator (agent a0b672f3eeff40f52) fills scratchpad/run-env-t26 after run 1a of part D and reports it. Then the integrity-auditor (agent a039c05dd106696e1) gets scratchpad/rec/brief-audit-t26.md, part 1. After its YES the lead files the note with the conditions line by line, commits nothing u
  RISKS: Nobody opens or hashes blobs/world-secret.txt or anything under worlds/sealed. Never a second writing without a decision. Never git add -A. A line in .gitignore for the three run folders that stay out is Hari's to add and goes into the next batch, with Q-044.
Reviews not yet passed:
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r2.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
