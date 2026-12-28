Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T20:44:55Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 64/137 done. Ledger: 4764 events.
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
Last handover (2026-12-28T20:44:52Z by lead):
  Hari ran the one command at 20:36 UTC (event 4716): tree 2689fd627abc over 254 files and the words are those the reviewers passed, compared by the lead; the sixteen files are committed as 6c946602, 82 self-tests passed on a clone of it, 17 checks pass. The supplement is in force: protocol v1.10.0, env_spec 1.7.0, freeze protocol v3 (note 4721). The 22 questions are answered, T0.10 and T2.9b are closed, T2.9c is started, docs/HARNESS.md follows, thirteen tasks are amended under D-0521. Steps 1 to 6 of docs/ops/harness_patch/after_the_signature.md are done but for the worktrees, which merge main before their next ./h. Hari's word: stay on Opus 5.6 and be sparing with subagents until the weekly
  NEXT: (1) Read the integrity-auditor's note under T2.9c on docs/ops/next_signature_words.txt (agent aa944661e758eb25c); change the words if asked, commit, then send Hari one message with one command. (2) Read the scratch tests of T3.5b's final branch 5dcc2e6d on the signed harness (scratch copy mg-5, tests/runner and experiments/tests); if green, merge it with --no-ff, ./h check, push. (3) One run-opera
  RISKS: Never git add -A: the three run folders in docs/ops/kept_out_runs.txt stay out for good. Never push --all, --mirror or --tags. T3.5b has not been tried on the signed harness before these tests. docs/calibration_report.md and docs/review_packages/T2.4.md are changed and uncommitted on purpose: they n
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
