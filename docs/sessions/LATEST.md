Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T04:37:01Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 73/139 done. Ledger: 5062 events.
In flight:
  T2.8 [in_progress] baseline-engineer: Reference policies and the sanity ladder
  T2.6b [in_progress] sim-engineer: Count the (world, seed) pairs P07 refuses at Q_max = 64, per family, before the test worlds are sealed
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T2.6e [in_progress] calibration-analyst: The check of env_spec 5.2 before G2, on the written worlds
Ready to start (dependencies met):
  T2.10 stats-analyst      Realism report: simulated against held-out data
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.3a baseline-engineer  Phase 2 pilot: how much room the store leaves
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a stats-analyst      The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T3.6a stats-analyst      The verdict program for T3.6's tuning loops: the heuristic's attempts 6 to 30, pto and ppo
  T4.4a llm-engineer       The cost rule's second use: before each prompt attempt as a warning, and once more after the last model arm is frozen
  T4.2e llm-engineer       A reply under another model's name: the client and the runner follow protocol v1.11.0
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
Last handover (2026-12-29T04:35:19Z by baseline-engineer):
  T2.8: replay() built in ladder.py as D-0548 rules; 17 tests in test_ladder.py pass on constructed records and stores; ruff clean; page sections 2, 3, 6 up to date; block lifted. No world opened, no run made. The guard refused one inline edit script that held the text results/ (a temporary folder name in a test); the same source edits were made with the Edit tool.
  NEXT: Lead merges; test-engineer reviews; after Hari approves the worlds, run-operator makes runs 1 to 4 from main.
  RISKS: Replay exactness is shown on constructed stores only; it is for run 4 to show it on train worlds.
Reviews not yet passed:
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
