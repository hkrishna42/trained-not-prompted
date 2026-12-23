Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T05:53:45Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/77 done. Ledger: 542 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T05:53:45Z by lead):
  G1 round 4: prof-advisor, prof-stats, prof-or and prof-rl pass on protocol v1.5.4 at 0aebf89 and spec unchanged since 4ffc462. integrity-auditor: revise, B1 only (Hari's T0.7, T0.8, T0.9); its new M4 (nothing names the code, test and audit for static_profit being blank outside naive's official episodes) is answered by D-0103 (writer experiments/evaluate.py in T2.8 and the T4.x runner; test written first in T2.2; audit count before T3.7, G3 and in T6.0) without editing the documents, so the passes stand. Minors are carried in lead notes for briefs and the paper. Response docs/review_responses/G1-round4-lead.md. The documents are final for G1.
  NEXT: Wait for Hari. His steps: T0.8 (SSH-key signatures, a harness change), then Q-011 (T0.7) and T0.9; accept D-0079 and D-0072 with the new signature; answer Q-020, Q-021, the models and the venue; ./h note --actor hari 'G1 signs commit <full hash of 0aebf89>'; ./h gate pass G1 --actor hari. Then send the integrity-auditor a final round (B1, M2, D-0094's three records); then T1.9: ./h freeze add prot
  RISKS: Any edit to either document voids the four passes. Hari's queue is the only thing between here and G1.
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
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
