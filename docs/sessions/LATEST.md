Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T23:33:26Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 68/139 done. Ledger: 4937 events.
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
Last handover (2026-12-28T23:33:23Z by lead):
  T3.5b's part D is complete from main (twelve runs, all as expected; T3.5c's run 4 gave the same 20 checkpoints). Both reviews of T3.5b are filed: integrity-auditor revise (4929, corrected in 4930) and prof-rl revise (4934). Each found ways in which a model could be asked again for days with a reply on file. The lead checked Past.attempt() against the first finding by reading, and settled all points in D-0539; T3.7f's acceptance follows it. T3.3e's round 2 (21dfe356) is merged as e20408e7: on a joined copy 1553 and 215 tests passed, the tree on main equals that copy, freezes intact. Its one run from main R-20261228-232619-005133 shows 349 passed as expected. Round 3 of its review is requested
  NEXT: (1) test-engineer (agent a2c0419526f83581e, sonnet, own worktree) writes part 1 of the brief rec/brief-t35b-r2.md in the scratchpad: read its branch, then start a fresh llm-engineer with part 2 in a new worktree with that branch merged. Then merge, the affected runs from main by run-operator, a section Round 2 on top of docs/review_packages/T3.5b.md, and both reviewers again (prof-rl ad36846d5a9fb
  RISKS: D-0538 waits for Hari and holds only if no arm has played a world of the study before the approval: no T2.8 and no pilot run until then, and none that a choice rests on goes through the runner before T3.5b has passed. Protocol 7.1's sentence on a run without an episodes.jsonl is untrue of one case; 
Reviews not yet passed:
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r2.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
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
