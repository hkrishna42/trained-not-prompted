Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-25T02:49:46Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 33/94 done. Ledger: 2142 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.1 [review] baseline-engineer: Tuned inventory and pricing heuristics
  T3.2 [review] baseline-engineer: Predict-then-optimise baseline
  T3.3 [review] baseline-engineer: Reference bounds for normalising scores
  T3.4 [review] rl-engineer: PPO in one auditable file
  T4.2 [review] llm-engineer: The prompted agent
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T0.9 [review] hari: Decide what the run record's python field records
  T4.2a [in_progress] llm-engineer: The model arms' runner in official runs: citable episodes and the frozen configuration
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-25T02:47:45Z by rl-engineer):
  T3.4 round 1, test-engineer's review answered on branch worktree-agent-a73dded850820e108 at 930ca5b (code b850a53, experiments/ppo tree 3a0a137; main 82e91b1+ merged). test_ppo.py has 41 tests (R-20261225-024634-536a05: 41 passed): B1 to B6 and M1 to M3, most folded into the tests they strengthen, the reviewer's checks marked as theirs; D-0258's split tested (network input unchanged with the pipeline full or empty, the order different, declared sources equal to the fields read). experiments/tests/breaks_t34.py holds the reviewer's 49 breaks (H2 and A6 adapted to D-0258): R-20261225-022917-fb6bd5 caught all 49, the 26 missed at review among them. Checkpoints carry their training seed (D-0267)
  NEXT: Lead: merge the branch; run-operator makes run 1b (41 passed expected) and optionally 1c (49 caught) of T3.4-expected.md from main; bind the FIXED_G1 check against T2.6's list before T3.5 (proposal in the response, question 1); route the runner-side train_seed check to T2.8's owner; then round 2 of both reviews; then ./h task done T3.4.
  RISKS: The check's sensitivity to a known fault is still untested beyond the one-update equality with SB3; the held set awaits T2.6's list; the lead's own scratch code-review runs are not reconstructible by me.
Reviews not yet passed:
  task:T3.3 prof-rl: revise (docs/reviews/task-T3.3__prof-rl__r1.md)
  task:T3.3 prof-or: revise (docs/reviews/task-T3.3__prof-or__r1.md)
  task:T3.2 prof-or: revise (docs/reviews/task-T3.2__prof-or__r1.md)
  task:T3.1 prof-or: revise (docs/reviews/task-T3.1__prof-or__r1.md)
  task:T0.9 integrity-auditor: revise (docs/reviews/task-T0.9__integrity-auditor__r1.md)
  task:T4.2a integrity-auditor: revise (docs/reviews/task-T4.2a__integrity-auditor__r1.md)
  task:T3.4 prof-rl: revise (docs/reviews/task-T3.4__prof-rl__r1.md)
  task:T3.4 test-engineer: revise (docs/reviews/task-T3.4__test-engineer__r1.md)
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
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
