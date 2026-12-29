Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T00:47:41Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 70/139 done. Ledger: 4998 events.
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
Last handover (2026-12-29T00:47:39Z by lead):
  Since the last handover. T2.7c: the five registered runs from main at bd5b104c came out as the page expected (R-20261229-003053-568156 1069 passed, R-20261229-003338-129b3c 496, R-20261229-003515-d233d4 667, R-20261229-003640-4ce60d 11 of 11 breaks caught, R-20261229-003830-632cce 157 and 11 files with none different). Package docs/review_packages/T2.7c.md; both reviews are filed and pass (prof-rl aad890e2fb7d56d5b, test-engineer a4758f3dd0edc14ed), minor findings only. D-0543 carries their points for the practice arm into T4.5's acceptance. Two slips of the lead are on record in notes on T2.7c: the package named a command that prints other reviewers' verdicts, and the title of commit 17cbd7
  NEXT: (1) Check that T2.7c is done (./h task show T2.7c) and that its evidence names D-0543. (2) When llm-engineer (ae8a2e2840925a911) reports T3.5b's part 2: read its branch and D-0542, ask about the run R-20261229-002434-e37443 that failed if the report does not say, scan, test on a joined copy (rec/parttests2.sh for tests/runner, experiments/tests), merge, affected runs from main, Round 2 on top of d
  RISKS: D-0538 waits for Hari: no T2.8 and no pilot run on the study's worlds until then, and none before T3.5b has passed its review. The second reviewer of T2.7c saw the first one's verdict line before judging and says so in the report. No test plays the summary at 50 SKUs and 180 days; both reviewers tri
Reviews not yet passed:
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
  task:T3.5b integrity-auditor: revise (docs/reviews/task-T3.5b__integrity-auditor__r1.md)
  task:T3.5b prof-rl: revise (docs/reviews/task-T3.5b__prof-rl__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
