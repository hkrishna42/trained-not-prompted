Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T05:12:17Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 73/139 done. Ledger: 5070 events.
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
Last handover (2026-12-29T04:38:00Z by lead):
  Closed today: T3.5b (event 5044) and T3.5c (its runs 1, 2 and 4 again on the final runner: R-20261229-041623-05bb19 219 passed, R-20261229-042351-05bc07 116 of 116 faults caught, R-20261229-043130-60218a 20 checkpoints with the hashes of R-20261228-171750-ac5d7c). T2.8 is prepared and merged, no run made: experiments/ladder.py replays basestock's episodes for the short covers and stops at any difference (17 tests, joined copy), docs/review_responses/T2.8-expected.md has the commands and the pass rule. D-0548: train worlds, as protocol 4.2 says; the lead's brief and the task text had said dev worlds, and baseline-engineer found it. The draft of T3.5's first decision has prof-rl's points. Main
  NEXT: (1) Look for a new event signed by hari on T2.6e. When it is there: check its text, ./h question answer Q-044 with --signed, lift the hold by a note, then run-operator makes T2.8's runs 1 to 3 and run 4 from main (page T2.8-expected.md, section 2; environment run-env-t28-main filled from uv.lock at that commit), request T2.6b's review (fresh prof-or), D-0535's open record by calibration-analyst a3
  RISKS: D-0538 waits for Hari: no run on the study's worlds until then. No official run of an arm that calls a model before T4.2e is closed, and none played on from file before the integrity-auditor's check of its note is filed; code enforces neither, the task list holds the first through T4.3 and T5.5. Nev
Reviews not yet passed:
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
