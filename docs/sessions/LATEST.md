Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T03:33:59Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 71/139 done. Ledger: 5026 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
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
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-29T03:33:55Z by lead):
  T3.5b, round 2, is merged (4df4815939a2f29cac0a9900f1b23b4dc1562323, pushed) and back with both reviewers. After D-0544 test-engineer found two more ways to a second draw where files are gone; a table over all combinations (tests/runner/test_gone_files.py, 372 rows) had 12 red rows of those two kinds, closed in 6035b25673f9b8b152162321af5e3fde4e0ea281. D-0545: which files show a played day, and D-0542 (c) for arms that call a model only; D-0546: the same for T3.7f. Before the merge, on a joined copy outside the ledger: tests/runner 391, experiments/tests 1056 passed; a first try failed widely because the lead's environment held the simulator from before T2.7c (note on T3.5b). Six registered 
  NEXT: (1) Wait for prof-rl (ad36846d5a9fb05b2) and integrity-auditor (ae54f14723681966e) on T3.5b, round 2, and for run-operator (a5895b9336367dbd1) with 1d, 5, 6 and breaks_t33b.py made again (rec/brief-t35b-runs3.md); put those IDs into a note on T3.5b, look at the folders, commit them by name. No verdict in a note or commit title before both have filed. (2) If both pass: llm-engineer closes T3.5b (a 
  RISKS: D-0538 waits for Hari: no run on the study's worlds until then. Known limits of the runner stand in the package: a lost file of the days of a broken episode of an arm that calls no model shows only to the auditor; a model's run of which every sign is removed before its end is recorded counts as no a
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
