Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:31:35Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 13/74 done. Ledger: 397 events.
In flight:
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:31:35Z by lead):
  T1.5 passed round 3 from both prof-rl and prof-stats (docs/reviews/task-T1.5__prof-rl__r3.md and prof-stats__r3.md). protocol-author was asked to close it at the reviewed commit 74a7593 without editing. A lead note carries nine minors (prof-stats r1-r6, prof-rl's three) to the reconciliation before the T1.9 freeze. That includes citing D-0069 (spec round 5, superseding D-0065) and telling Hari, with Q-021, that the title should not claim more than 'these trained policies'. T1.6 is with sim-engineer for B6 (truncation attenuation), with a steer to the simplest construction.
  NEXT: Confirm T1.5 is closed (./h task show T1.5). When sim-engineer returns T1.6, commit its files by name and send the same prof-or back for round 5. If round 5 is revise again, take the spec's scope to prof-advisor. After T1.6 passes, dispatch the reconciliation (protocol-author, with sim-engineer's check) on committed texts, then T1.7 office hours. Push only through scratchpad pushcheck.sh.
  RISKS: The spec review churn (four rounds). Hari's queue is long: Q-011, Q-019, Q-020, Q-021, Q-022, Q-023 and D-0064.
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r4.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
