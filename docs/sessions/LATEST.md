Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-27T23:03:01Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 45/110 done. Ledger: 2967 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.1 [review] baseline-engineer: Tuned inventory and pricing heuristics
  T4.2c [in_progress] llm-engineer: The last small gaps in evaluate.py's run check, before it is frozen
  T1.11 [in_progress] protocol-author: The first amendment after the G1 signature
  T2.4a [in_progress] calibration-analyst: The demand model's fitting code, written and tested on simulated sales only
  T2.4b [in_progress] protocol-author: The gaps in env_spec 5 that T2.4a found, settled as amendment text before T2.4 reads M5
  T2.6c [in_progress] sim-engineer: The world generator's code, written and tested on a made-up parameter file only
  T3.7b [in_progress] stats-analyst: The confirmatory analysis code, written and tested on constructed inputs before any arm has a score
  T2.6d [in_progress] protocol-author: The gaps in the rules for the worlds that T2.6c found, settled as amendment text before T2.4 reads M5
  T3.7c [in_progress] protocol-author: The gaps in the counting rules that T3.7b found, settled as amendment text before any arm has a score
  T2.9a [in_progress] red-team: A first attack on the simulator, on made-up stores, before its rules and code are frozen
Ready to start (dependencies met):
  T2.4 calibration-analyst Fit and stress the demand model
  T4.3 llm-engineer       Cost pilot on dev worlds
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
  T2.9b protocol-author    The red team's points on the arm's process, the end of an episode and the shift sentences, as amendment text
Last handover (2026-12-27T22:16:22Z by lead):
  (1) T2.4b (how the sales data are read) has passed all three reviewers (events 2894, 2895, 2905, 2906, 2908); fourth version merged at 4e6cd0b, amended pair in scratch t24b-amended-4 with its sha256 values in docs/review_responses/T2.4b-round2.md. It waits for Hari. (2) D-0308 with docs/review_responses/T2.6c-words.md settles the world generator's open points (V1 to V17); its interface is merged at a6c7cc9; its text has a task of its own, T2.6d, as T3.7b's text has T3.7c. (3) D-0307, with notes 2890 and 2914: files that show single items of a store built from M5 stay out of git; the lead's check runs before each commit and each push; Q-039 is with Hari. (4) T4.2c (the last gaps in the runner
  NEXT: 1. T4.2c: when run-operator reports, compare with docs/review_responses/T4.2c-expected.md, complete the package in scratch rec/T4.2c-package.md, request the review from test-engineer a13d0f7bc4e2b9b34, then llm-engineer's task done. 2. T2.6d's text (protocol-author a55441ae9b7417bc9) and T3.7c's (ac8e6a08c2cd4e837) when they arrive: quote check, comparison with the author's pair, word check, merge
  RISKS: The limit for the texts is the end of 28 December UTC (D-0302). T3.7c touches every main claim and is not written yet; if its reviews find much, it goes to Hari separately. No code of T2.4a, T2.6c or T3.7b is on main, and none has been reviewed. A finding of the red team could reopen a rule that a t
Reviews not yet passed:
  task:T2.6d integrity-auditor: revise (docs/reviews/task-T2.6d__integrity-auditor__r1.md)
  task:T2.6d prof-stats: revise (docs/reviews/task-T2.6d__prof-stats__r1.md)
  task:T2.6d prof-rl: revise (docs/reviews/task-T2.6d__prof-rl__r1.md)
  task:T2.6d prof-or: revise (docs/reviews/task-T2.6d__prof-or__r1.md)
  task:T3.7c integrity-auditor: revise (docs/reviews/task-T3.7c__integrity-auditor__r1.md)
  task:T3.7c prof-or: revise (docs/reviews/task-T3.7c__prof-or__r1.md)
  task:T3.7c prof-stats: revise (docs/reviews/task-T3.7c__prof-stats__r1.md)
  task:T3.7c prof-rl: revise (docs/reviews/task-T3.7c__prof-rl__r1.md)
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
  Q-031 Q-031 C4 fails on one stopped run, and only you can clear it. R-20261224-203022-bdb987 (T3.4's PPO comparison, kind dev, exit -15, no result.json) was stopped a
  Q-032 Harness faults from the lead's whole-repo audit of 2026-12-24 (main at dfd590d). Each was reproduced on a throwaway copy with its own ledger; these are scratch 
  Q-033 The money plan for the small-model fine-tuning tier (D-0237, from T5.1; its recorded flag says 'Needs Hari: no' by mistake). Two things to decide before T5.2 re
  Q-034 Replaces Q-033, which named the wrong task and left out a risk (prof-rl, T5.1 r4). Answer this one; Q-033 needs no separate answer. The money plan for the small
  Q-035 Should ./h run exec refuse a command that sets a HARNESS_ variable itself? (Harness finding, yours to decide; wanted before T2.6 writes the first test world.) s
  Q-036 Q-036 Keep Claude Code's session logs until the last arm is frozen (integrity-auditor, event 2453; wanted before T2.6 writes the first dev world, not urgent). T
  Q-037 Q-037 One sentence in docs/INTEGRITY.md promises more than we will do (integrity-auditor, event 2480; not urgent, before the paper's reproducibility statement).
  Q-038 Q-038 May finished official runs of the other arms stay when only a reference arm is repaired? (prof-advisor, event 2535; optional, wanted before the first offi
  Q-039 Files made from the M5 sales data: three things that only you can settle (D-0307). The repository is public, and your answer to Q-020 allows no file of fitted p
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
