Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T03:33:25Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 71/139 done. Ledger: 5024 events.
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
Last handover (2026-12-29T01:12:17Z by lead):
  Since the last handover. T2.7c is done (closed by sim-engineer, evidence names D-0543). T3.5b, round 2, part 2: llm-engineer (ae8a2e2840925a911) reports commit 21492ee7d8d34dcd8728d5503530dcf30af019d6; only experiments/evaluate.py changes in the code. Its runs, in its own worktree, clean: R-20261229-002513-3879e7 657 passed, R-20261229-002510-e56778 36 of 36 new or moved faults caught, R-20261229-003556-fc36aa dev and smoke runs before against after, R-20261229-004120-c27d4b official training in the throwaway lab, R-20261229-002449-df1185 the cost of the flush (4.5 ms a day at the median, 0.86 s an episode of 180 days); R-20261229-002434-e37443 failed on an import before it measured anything
  NEXT: (1) When llm-engineer (ae8a2e2840925a911) reports the new hash: read the added lines, scan (gitleaks, trip words), test on a joined copy with main (rec/parttests2.sh for tests/runner, parttests.sh for experiments/tests), ruff, merge, check, freeze verify. (2) run-operator (a250b2c990fa84423) makes the runs of section 11 of docs/review_responses/T3.5b-expected.md from main: 1a, 1b, 1c, 2, 3 and 7. 
  RISKS: D-0538 waits for Hari: no T2.8 and no pilot run on the study's worlds until then, and none before T3.5b has passed its review. For an arm that calls no model, a lost file of the days of a broken episode leaves no sign in the folder; only the auditor's check of the note catches it (p4). The 115 older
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
