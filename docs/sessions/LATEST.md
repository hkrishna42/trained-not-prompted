Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T00:25:54Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 70/139 done. Ledger: 4974 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.6b [in_progress] sim-engineer: Count the (world, seed) pairs P07 refuses at Q_max = 64, per family, before the test worlds are sealed
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
  T3.5b [in_progress] llm-engineer: The days that were played stand: the runner keeps them, and a retry plays them from file
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T2.7c [in_progress] sim-engineer: The end-of-episode summary tells its counts in bands, so that no model learns an episode's length from it
Ready to start (dependencies met):
  T2.10 stats-analyst      Realism report: simulated against held-out data
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-29T00:09:43Z by lead):
  Since the handover of 23:51 UTC. T2.6a: test-engineer's branch b8b52bad is merged as 44e5bec7 (tests and one page only; 496 of 496 in tests/worlds on a joined copy before the merge). Two registered runs from main, clean, exit 0, as the page expected: R-20261229-000320-cce6f8 (17 planted faults, 17 caught, 0 red without a break) and R-20261229-000430-ad92ee (496 passed). prof-or passes it (docs/reviews/task-T2.6a__prof-or__r1.md, three minor findings). test-engineer (a69eca7eac3d24aeb) was asked to close it. The lead looked at the review's count of 24 distinct contents among the sealed worlds: content_sha256 leaves out the shift, the variants and the regime (scripts/worlds.py, content_sha256)
  NEXT: (1) Check that T2.6a is done (./h task show T2.6a). (2) When llm-engineer (ae8a2e2840925a911) reports: read its branch, scan it (gitleaks, trip words), test it on a joined copy (rec/parttests2.sh for tests/runner, experiments/tests), merge, have run-operator make the affected runs of docs/review_packages/T3.5b.md again from main, put Round 2 on top of the package, and send both reviewers back (pro
  RISKS: D-0538 waits for Hari: no T2.8 and no pilot run on the study's worlds until then, and none before T3.5b has passed its review. The new tests of T3.5b have only been seen failing; their expected values have met no repaired code. llm-engineer looks first whether the protocol allows a further run of a 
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
