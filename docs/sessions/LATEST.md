Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T04:19:58Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 72/139 done. Ledger: 5047 events.
In flight:
  T2.8 [in_progress] baseline-engineer: Reference policies and the sanity ladder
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
Last handover (2026-12-29T04:19:55Z by lead):
  T3.5b is closed (event 5044, by llm-engineer; answers to the second reviews in docs/review_responses/T3.5b-round2.md, read by the lead) and pushed: origin/main is f91665422f7b652cdaa3f6d35c41825005d5e7a6. Note on T4.2e: the lead names a model's episodes before any shared freeze is lifted. T2.8 is being prepared, without its runs: baseline-engineer builds the report program and its tests on constructed stores and writes the page with the pass rule before any run; nobody opens worlds/ until Hari has signed.
  NEXT: (1) run-operator (a5895b9336367dbd1) makes T3.5c's runs 1, 2 and 4 from main (expected 219 passed, 116 of 116, the 20 checkpoints of R-20261228-171750-ac5d7c): look at the folders, commit, then rl-engineer closes T3.5c and files T3.5's first decision with prof-rl's points (note 4947). If a count or a checkpoint differs, prof-rl a0cef9c2fe599f4a0 sees it first. (2) baseline-engineer (add7ba4ea5e42b
  RISKS: D-0538 waits for Hari: no run on the study's worlds until then. No official run of an arm that calls a model before T4.2e is closed, and none played on from file before the integrity-auditor's check of its note is filed; code enforces neither, the task list holds the first through T4.3 and T5.5. No 
Reviews not yet passed:
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-044 D-0497's last clause: by event 4820, point 5, something about one unnamed item can be worked out from the public record of the fit (R-20261228-151524-51529e). I
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
