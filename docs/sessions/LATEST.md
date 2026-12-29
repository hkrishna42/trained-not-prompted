Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T04:23:14Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 72/139 done. Ledger: 5051 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: Prepared, not run (docs/review_responses/T2.8-expected.md on branch worktree-agent-add7ba4ea5e42bd37
  T2.6b [in_progress] sim-engineer: Count the (world, seed) pairs P07 refuses at Q_max = 64, per family, before the test worlds are sealed
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
Ready to start (dependencies met):
  T2.10 stats-analyst      Realism report: simulated against held-out data
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.3a baseline-engineer  Phase 2 pilot: how much room the store leaves
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T4.2e llm-engineer       A reply under another model's name: the client and the runner follow protocol v1.11.0
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-29T04:22:30Z by baseline-engineer):
  T2.8 prepared: ladder.py now refuses a run that did not play all it was asked and has capacity_groups (not wired into main); T2.8-expected.md written before any run. 11 tests in test_ladder.py pass on constructed records; ruff clean. No world opened, no run made.
  NEXT: Lead rules the five items in T2.8-expected.md, then merge; build the chosen input for capacity_groups; runs after Hari approves the worlds.
  RISKS: No run keeps basestock's per-SKU figures, so the T2.6b part of the acceptance cannot be met yet. Task text says dev worlds, protocol 4.2 says train.
Reviews not yet passed:
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
