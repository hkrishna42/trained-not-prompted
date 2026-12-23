Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T05:17:52Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/77 done. Ledger: 508 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T05:12:36Z by lead):
  Protocol v1.5 written, uncommitted, sha256 39ec7986. D-0095: an attempt-0 hash rule for every arm; T3.5 runs once; T3.6's attempt 0 is the same file. D-0096: H* v2, with a shelf-life-aware critical ratio and additive dz, the gap cap for perishables only, estimated withdrawal, ceil rounding, and a shared static price (the spec's Parity bullet changes). spec n2 and status-line edits done (seq 499). sim-engineer now makes the Parity edit and runs the final cross-check of the working-tree pair, reporting the sha256 of both files. literature-scout adds Broekmeulen and van Donselaar 2009. The related-work line 91 fix was committed at 3eab789.
  NEXT: When sim-engineer reports consistent, verify both files' sha256 match what it checked, then commit the protocol, the spec, both round-2 responses, D-0095 and D-0096 (and related_work.md once literature-scout returns) by name. Update the G1 package: a round-3 section naming that commit as the one Hari signs. Send the same five G1 reviewers back for round 3 with the commit and paths only. Push only 
  RISKS: The shared static price is the judgement most open to prof-or's challenge. If he rejects it, the fix goes beyond class H*.
Reviews not yet passed:
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r2.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r2.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r2.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r2.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
