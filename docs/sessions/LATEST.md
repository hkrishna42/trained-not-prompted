Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-25T12:40:34Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 37/96 done. Ledger: 2408 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.1 [review] baseline-engineer: Tuned inventory and pricing heuristics
  T3.2 [review] baseline-engineer: Predict-then-optimise baseline
  T3.3 [review] baseline-engineer: Reference bounds for normalising scores
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T0.9 [review] hari: Decide what the run record's python field records
Ready to start (dependencies met):
  T4.3 llm-engineer       Cost pilot on dev worlds
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
  T4.2c llm-engineer       The last small gaps in evaluate.py's run check, before it is frozen
Last handover (2026-12-25T12:40:33Z by lead):
  T3.2: five of the six runs from main have ended ok and match the predictions apart from the new cases' missed bar: tests 58 passed (R-20261225-123535-f5f2e6), replay (R-20261225-123541-4b2100), full (R-20261225-111054-78f54a), cases (R-20261225-111705-569c21; the two older versions equal the earlier run to the last digit), new (R-20261225-111700-f8a817). The round 2 package is drafted in docs/review_packages/T3.2.md; its forecast row is still open.
  NEXT: When forecast (R-20261225-123546-b3aac4) ends: compare it with part 4 of docs/review_responses/T3.2-round1.md, tell the author (a9de005226e6b6038), who is writing part 5, merge that document, fill the package's forecast row, then ./h review request --task T3.2 and send prof-or (a852cefba7b146766) round 2. T3.3 is with its author. T3.1 is on hold until G1; T0.9 waits for Hari's choice.
  RISKS: All three misses are the new cases with dispersion 0.5 or less and a life of 5 days or less, the class the bounded round was meant to fix; the package says so. Q-035 is open.
Reviews not yet passed:
  task:T3.2 prof-or: revise (docs/reviews/task-T3.2__prof-or__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r12.md)
  task:T3.3 prof-rl: revise (docs/reviews/task-T3.3__prof-rl__r1.md)
  task:T3.3 prof-or: revise (docs/reviews/task-T3.3__prof-or__r1.md)
  task:T3.1 prof-or: revise (docs/reviews/task-T3.1__prof-or__r2.md)
  task:T0.9 integrity-auditor: revise (docs/reviews/task-T0.9__integrity-auditor__r1.md)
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
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
