Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T00:06:23Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 69/139 done. Ledger: 4962 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.6a [in_progress] test-engineer: Break the world generator's drawing of r for an edge SKU (env_spec 16 item 19, deferred by D-0186 and D-0188)
  T2.6b [in_progress] sim-engineer: Count the (world, seed) pairs P07 refuses at Q_max = 64, per family, before the test worlds are sealed
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
  T3.5b [in_progress] llm-engineer: The days that were played stand: the runner keeps them, and a retry plays them from file
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
Ready to start (dependencies met):
  T2.10 stats-analyst      Realism report: simulated against held-out data
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.7c sim-engineer       The end-of-episode summary tells its counts in bands, so that no model learns an episode's length from it
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-28T23:51:05Z by lead):
  As in the handover of 23:47 UTC, with these changes. R-20261228-234654-ed8dcc from main (1ad7ca25) shows 350 passed for T3.3e's two test files, as expected (349 and the new test); it is committed. stats-analyst (a002848f828b69979) read the closing evidence, had one sentence corrected, and closes T3.3e with rec/t33e-evidence.txt in the scratchpad. A note on T2.6e explains the two runs of naive marked worlds=dev of the morning of 28 December: both played a constructed store of 25 December, not a world of the study.
  NEXT: (1) Check that T3.3e is done (./h task show T3.3e). (2) When test-engineer (a2c0419526f83581e) reports part 1 of rec/brief-t35b-r2.md: read its branch, start a fresh llm-engineer with part 2 in a new worktree with that branch merged; then merge, the affected runs from main, and both reviewers again (prof-rl ad36846d5a9fb05b2, integrity-auditor ae54f14723681966e). (3) When Hari has signed docs/ops/
  RISKS: D-0538 waits for Hari: no T2.8 and no pilot run on the study's worlds until then, and none before T3.5b has passed its review. No commit title or note names a verdict before every reviewer of the round has filed (a slip of the lead with T3.3e is on record). Still open for later: T3.5c's added case f
Reviews not yet passed:
  task:T3.5b integrity-auditor: revise (docs/reviews/task-T3.5b__integrity-auditor__r1.md)
  task:T3.5b prof-rl: revise (docs/reviews/task-T3.5b__prof-rl__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
