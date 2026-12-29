Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T00:47:08Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 70/139 done. Ledger: 4995 events.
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
Last handover (2026-12-29T00:37:06Z by lead):
  Since the handover of 00:10 UTC. T2.6a is done (closed by test-engineer at 00:09:26 UTC). T2.7c, the summary's five counts as bands: tests by test-engineer (a00bf2c030673bb07), code by sim-engineer (a4e23baa746125241, who started the task), merged as b669fd65 and bd5b104c from 08b2f1f6 and 71cf5fec. Before the merge, on a joined copy and outside the ledger: tests/sim 1069, tests/worlds 496, tests/calibration 667 passed, 11 of 11 deliberate breaks caught, ruff clean; main equals the tested copy; every freeze intact, check without FAIL. tests/sim/same_bytes_t27c.py holds the output files of the generator and of the fit against those of 765c862e on constructed inputs (event 2888, point 7). run-
  NEXT: (1) When run-operator reports the five runs of T2.7c: hold them against docs/review_responses/T2.7c-expected.md, commit their folders by name, write docs/review_packages/T2.7c.md and request the review: prof-rl and a test-engineer who did not write the tests. The package names test-engineer's doubt that soldout_share, a whole per cent of days, may narrow down a short episode's length. (2) When llm
  RISKS: D-0538 waits for Hari: no T2.8 and no pilot run on the study's worlds until then, and none before T3.5b has passed its review. The same-bytes check of T2.7c covers one small constructed case of each program. main is not pushed since 6c473541. Never git add -A: four run folders on docs/ops/kept_out_r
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
