Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T22:17:49Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 67/139 done. Ledger: 4874 events.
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
Last handover (2026-12-28T22:12:15Z by lead):
  T2.6: the study's worlds are written, once, by R-20261228-220945-e7697a (exit 0, 20 s, from c0f18dae): 474 worlds, 30 shift levels, index sha256 e76640b25db67e04bc67e263ae4a884870b09d495b1f854c82ac7aceb58e0e66, all read back and accepted, the generator's six-point split test holds. The numbers are those that the lead wrote down before the run (event 4852, after the auditor's yes in event 4851). Frozen at once as open-worlds and test-worlds (events 4859, 4860). D-0530 records 8.2's extension: lead time +5 and +6, nothing else. The independent test on the index is at 3f69fb6ca6f2c49134f871f4d07b9e0758a4a85d, read by the lead, not merged; it has not run on the real index yet. Runs 1b, 1c and 1d
  NEXT: (1) The integrity-auditor (agent a039c05dd106696e1) reports on parts 2 and 3 and on the repeat's environment scratchpad/run-env-t26-repeat. (2) After a YES for the repeat, tell test-engineer (agent acb53b89dd82aa10d) to make step 2; expected is exit 0. (3) After a YES for the open files: item check, then commit worlds/index.json, worlds/.gitignore, the run's folder and the records by name; if a fi
  RISKS: Nothing of the writing is in git yet, and this handover is committed only after the repeat has ended, so that HEAD stays what the auditor saw. result.json holds the smallest and the largest truncated mass, each one SKU's figure; no decision names that exception to D-0307. Nobody opens worlds/sealed 
Reviews not yet passed:
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r2.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
