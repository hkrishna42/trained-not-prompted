Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T22:55:53Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 68/139 done. Ledger: 4912 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.6b [in_progress] sim-engineer: Count the (world, seed) pairs P07 refuses at Q_max = 64, per family, before the test worlds are sealed
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
  T3.5b [in_progress] llm-engineer: The days that were played stand: the runner keeps them, and a retry plays them from file
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T3.3e [in_progress] stats-analyst: The programs of the first pilot: the keep rule, the report on its first runs, the count of cases that were expected to pay, and the check that the shifts bite
Ready to start (dependencies met):
  T2.10 stats-analyst      Realism report: simulated against held-out data
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6a test-engineer      Break the world generator's drawing of r for an edge SKU (env_spec 16 item 19, deferred by D-0186 and D-0188)
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.7c sim-engineer       The end-of-episode summary tells its counts in bands, so that no model learns an episode's length from it
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-28T22:48:53Z by lead):
  T2.6e's check of env_spec 5.2 on the 42 open worlds (R-20261228-223052-a00cd1) fired: 33% corners among the data SKU-worlds, limit 10%. Its folder stays out of git (event 4894, on the keep-out list); D-0535 says how the open record is made later. D-0534's calculation (analysis/corner_limits.py, R-20261228-223953-c54bf3) and the count of P07's bound (scripts/p07_count.py, R-20261228-224022-f85174) were read, tested (664 calibration tests, 492 tests of the worlds, main equal to the tested copy), merged (a66014d1, 161e4c7a) and run once each from main. Their figures are not yet cleared for git and stand only in the two uncommitted folders and in the uncommitted page docs/review_responses/T2.6e-
  NEXT: (1) The fresh integrity-auditor (agent ad31f08be94e54aab) says by note whether the two run folders and the options page may go into git; commit them by name only then. (2) prof-or (agent ab28813e97eca5356) files advice by note on the options page; then prof-stats (a46e339e88cd5132c or fresh) gets the same page without prof-or's note; then ONE question to Hari with a recommendation. No world is wri
  RISKS: Every run that reads the worlds waits (T2.8, T2.10 and others), since the worlds may be written again; T2.6's two passes would not carry over. D-0534's calculation has no second program beside it. Three files were merged for each of two programs while part D ran; no existing file changed, and run-op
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
