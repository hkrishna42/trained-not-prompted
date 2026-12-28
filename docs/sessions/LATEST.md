Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-28T17:12:27Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 62/136 done. Ledger: 4527 events.
In flight:
  T2.4 [in_progress] calibration-analyst: Fit and stress the demand model
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.10 [in_progress] lead: Harden Hari's signatures (T0.8 review r1 residuals)
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
  T2.9b [in_progress] protocol-author: The red team's points on the arm's process, the end of an episode and the shift sentences, as amendment text
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.5c [in_progress] rl-engineer: The code of the learning arm's pilot: the arm's file, the training command with its checkpoints and curve, and the budget rule, before any world of the study exists
  T3.3e [in_progress] stats-analyst: The programs of the first pilot: the keep rule, the report on its first runs, the count of cases that were expected to pay, and the check that the shifts bite
Ready to start (dependencies met):
  T4.3 llm-engineer       Cost pilot on dev worlds
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T3.3a baseline-engineer  Phase 2 pilot: how much room the store leaves
Last handover (2026-12-28T17:12:25Z by lead):
  T2.4's third version of the report is ready at e4490130d576679c83940f88aa50beaaaaefa175 (branch of calibration-analyst): 593 of 593 tests of tests/calibration passed on a scratch merge with main c29e98e5, ruff clean, no leaks; I read the change of analysis/calibration_report.py and the answers in T2.4-round1.md, not a finished page, since none exists yet. All of analysis/tests passed from main (R-20261228-164612-505b0e, 1522). T3.3e: both reviewers say revise (events 4510, 4511); the author builds the repairs from my eight rulings. T3.5b: its long test run was stopped on my word (event 4517) and is repeated in four parts on the final code. T3.7e: the author sends a final hash about 17:30 UTC
  NEXT: When T3.5c's run 2 (R-20261228-164131-2786b0) has ended: merge e4490130 (message in scratch rec/merge-t24g.txt), compare with the scratch tree, ./h check, push, then give run-operator the brief rec/brief-t24-v3.md; merge the item check 53783808135223e60c0b5295ca90ee61cd036ca9; tell T3.5b's builder when T4.6a's runs are through. Then the auditor's look at both new records, my reading of the whole p
  RISKS: Hari's one command is still not run; T2.6's worlds wait for it. Folders of runs are named one by one in every commit: results/R-20261228-151901-1a9cca must stay out of git, so git add -A is not used here. T3.7e's package on main still describes round 1 only.
Reviews not yet passed:
  task:T3.3e prof-stats: revise (docs/reviews/task-T3.3e__prof-stats__r1.md)
  task:T3.3e prof-or: revise (docs/reviews/task-T3.3e__prof-or__r1.md)
  task:T2.4 prof-stats: revise (docs/reviews/task-T2.4__prof-stats__r1.md)
  task:T3.7e prof-stats: revise (docs/reviews/task-T3.7e__prof-stats__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r1.md)
Waiting on Hari:
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
  Q-028 Q-028 Go-ahead for the research bucket before T3.4 (D-0018, your words in chat on 2026-12-21: created before T3.4, named after the T1.3 naming check, with your 
  Q-029 Harness finding (yours to fix; not urgent before T4.7). C4's check that an official llm- run has logged API calls (tools/harness.py line 1066, not r.get('api_ca
  Q-030 Q-030 Reviewers cannot rerun the work they review (not urgent; a gap in the board's independence). In four reviews today the guard refused a board member's atte
  Q-032 Harness faults from the lead's whole-repo audit of 2026-12-24 (main at dfd590d). Each was reproduced on a throwaway copy with its own ledger; these are scratch 
  Q-033 The money plan for the small-model fine-tuning tier (D-0237, from T5.1; its recorded flag says 'Needs Hari: no' by mistake). Two things to decide before T5.2 re
  Q-034 Replaces Q-033, which named the wrong task and left out a risk (prof-rl, T5.1 r4). Answer this one; Q-033 needs no separate answer. The money plan for the small
  Q-035 Should ./h run exec refuse a command that sets a HARNESS_ variable itself? (Harness finding, yours to decide; wanted before T2.6 writes the first test world.) s
  Q-036 Q-036 Keep Claude Code's session logs until the last arm is frozen (integrity-auditor, event 2453; wanted before T2.6 writes the first dev world, not urgent). T
  Q-037 Q-037 One sentence in docs/INTEGRITY.md promises more than we will do (integrity-auditor, event 2480; not urgent, before the paper's reproducibility statement).
  Q-038 Q-038 May finished official runs of the other arms stay when only a reference arm is repaired? (prof-advisor, event 2535; optional, wanted before the first offi
  Q-039 Files made from the M5 sales data: three things that only you can settle (D-0307). The repository is public, and your answer to Q-020 allows no file of fitted p
  Q-040 A fourth point beside Q-039 (D-0307; from T2.10a's definitions, prof-stats event 3132; not urgent: wanted before the realism report, T2.10, is written). May res
  Q-041 Q-041 May the paper print how small a difference our design could have found? (integrity-auditor, event 3172; not urgent: wanted before the first official run, 
  Q-042 Q-042 May three kinds of result be published whatever the number of items behind them? (From T3.7e's expected answers, section 14, with the integrity-auditor's 
  Q-043 How may the paper speak about prices? (env_spec 5.2's threshold, D-0036, D-0074. Wanted before any method plays a store made from the recorded sales, so before 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
