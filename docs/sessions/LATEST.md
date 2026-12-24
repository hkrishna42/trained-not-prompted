Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T01:17:23Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/80 done. Ledger: 611 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [in_progress] test-engineer: Write the simulator tests first, from the spec
  T2.5 [review] calibration-analyst: Source the operating parameters
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T1.10 [review] protocol-author: Answer prof-or's T2.5 review in the spec and protocol before the freeze
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T01:16:48Z by protocol-author):
  T1.10 round 2: answered prof-or's T1.10 r1 (revise; MA, MB, m-a..m-e) in docs/env_spec.md 1.2 (sha256 0481a004...) and docs/RESEARCH_PROTOCOL.md v1.5.6 (sha256 9424b0d7...), from 1.1 and v1.5.5 at 6f3d3e4. D-0120: envelope labels per class in protocol 8.2/8.6 (the largest distance still sets the extension). D-0121: P22 is a per-store mean over listed item-store-days. D-0122: the gross-profit search is T2.5's and its decision precedes T2.4's first M5 run (10.1 ordering). MB written in env_spec L20/L23. m-a: section 4 and 12 restate the pipeline bound (P stays 12). m-d: 4.10 example clause. Response: docs/review_responses/T1.10-round1.md. ./h check 16 PASS; ./h scan clean; arithmetic rechecked
  NEXT: prof-or re-reviews T1.10; calibration-analyst copies P22/P34 names into the T2.5 file and closes the gross-profit search by decision before T2.4; T2.6 labels shift levels per class; the lead enforces the new T2.4 ordering.
  RISKS: Commit includes the shared ledger, whose events include test-engineer's D-0119 (its file is left uncommitted for its owner); per-class labels for unit cost depend on how T2.6 reads the P30-to-cost envelope for data and weak SKUs.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  task:T2.5 prof-or: revise (docs/reviews/task-T2.5__prof-or__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
  task:T1.10 prof-or: revise (docs/reviews/task-T1.10__prof-or__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
