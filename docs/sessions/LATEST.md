Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T20:43:40Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 64/137 done. Ledger: 4763 events.
In flight:
  T2.4 [in_progress] calibration-analyst: Fit and stress the demand model
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T3.3e [in_progress] stats-analyst: The programs of the first pilot: the keep rule, the report on its first runs, the count of cases that were expected to pay, and the check that the shifts bite
  T2.9c [in_progress] protocol-author: The text's gaps on tuning attempts, settled before the first official run
Runs without an end for more than a day (if nothing of one runs any more: ./h run close <ID> --actor <who> --reason ...):
  R-20261226-031953-e97e17 smoke t3.3c-review-scratch, started 2026-12-26T03:19:53Z
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.7f stats-analyst      The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.5b llm-engineer       The days that were played stand: the runner keeps them, and a retry plays them from file
Last handover (2026-12-28T20:37:23Z by lead):
  T2.9d's time run ended with exit 0 and is committed. main is pushed at 802d710b06d964e2909050f506332f1eb395f325 and again with this commit. Nothing else changed since the last handover.
  NEXT: As in the handover before this one, whose point (5) is done: T2.9d is final at 033200323809d02d1ad6b5381e5dd5fe89808b30 and gets a scratch merge with all tests, then the merge. No agent is running. Hari decides on the model of this session; the weekly limit for all models stood at 88 per cent at 20:33 UTC and resets on 2 January 2027 at 08:00 UTC, so agents are started one at a time and only for w
  RISKS: Never git add -A here: three untracked run folders must stay out of git for good. Never push --all, --mirror or --tags: 1f0f2df8 and the branch of abac7734da7f554e8 stay private. The agents named above live in this session only; in a new session fresh agents take the packages. Scratch copies and bri
Reviews not yet passed:
  task:T2.4 prof-stats: revise (docs/reviews/task-T2.4__prof-stats__r1.md)
  task:T3.5c test-engineer: revise (docs/reviews/task-T3.5c__test-engineer__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r1.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
Waiting on Hari:
  Q-043 How may the paper speak about prices? (env_spec 5.2's threshold, D-0036, D-0074. Wanted before any method plays a store made from the recorded sales, so before 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
