Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T22:23:00Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 68/139 done. Ledger: 4884 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.5b [in_progress] llm-engineer: The days that were played stand: the runner keeps them, and a retry plays them from file
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T3.3e [in_progress] stats-analyst: The programs of the first pilot: the keep rule, the report on its first runs, the count of cases that were expected to pay, and the check that the shifts bite
Ready to start (dependencies met):
  T2.10 stats-analyst      Realism report: simulated against held-out data
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6a test-engineer      Break the world generator's drawing of r for an edge SKU (env_spec 16 item 19, deferred by D-0186 and D-0188)
  T2.6b sim-engineer       Count the (world, seed) pairs P07 refuses at Q_max = 64, per family, before the test worlds are sealed
  T2.6e calibration-analyst The check of env_spec 5.2 before G2, on the written worlds
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.7c sim-engineer       The end-of-episode summary tells its counts in bands, so that no model learns an episode's length from it
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-28T22:18:26Z by lead):
  T2.6: the study's worlds stand. R-20261228-220945-e7697a wrote 474 (30 shift levels, D-0530); the auditor looked before and after and clears the four open files for git (events 4851, 4863); the repeat by a second agent gives 478 of 478 equal files (R-20261228-221334-940773, event 4867); freezes open-worlds, test-worlds and worlds-gitignore; the index and the independent test are on main; all 463 tests of tests/worlds pass from main (R-20261228-221540-b98fcb). The review is requested from prof-stats and prof-rl, package docs/review_packages/T2.6.md. Runs 1a to 1d of T3.5b passed (334, 396, 279, 381; 279 and not 259, because T3.5c added 20 tests after the page was written; counted at both comm
  NEXT: (1) prof-stats (agent a46e339e88cd5132c) and prof-rl (agent a57ba54d4fe78cbef) on T2.6: after two passes sim-engineer (agent aeacecf54d68de3ff) closes it; findings go to docs/review_responses/T2.6-round1.md. (2) Then T2.6b, T2.6e and T2.6a, one after another, and T2.8 is unblocked. (3) run-operator (agent a0b672f3eeff40f52) goes on with part D and T3.5c's run 4; after its end merge 21dfe356 (teste
  RISKS: A second writing of the worlds is possible if T2.6b or T2.6e asks for it; it needs a decision and, for sealed worlds, Hari. The repeat is made once more right before G2, with an environment of its own. Nobody opens worlds/sealed or a run's blobs/. Never git add -A. Weekly usage was at 90% at 21:48 U
Reviews not yet passed:
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r2.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
