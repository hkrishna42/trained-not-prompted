Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:39:47Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 14/74 done. Ledger: 408 events.
In flight:
  T1.7 [in_progress] lead: Office hours with the advisor
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:37:48Z by sim-engineer):
  T1.6 round 6: fixed prof-or r5 B7 with D-0070 (supersedes D-0069). The copula loading is the fitted item-department correlation, floored at 0, and 0 when the fit gives none. Fixed m16 (clamp bound restated; tail-stable quantile) and m17 (draw order stated; shift and variant worlds use their base world's key). No new mechanism. Response in docs/review_responses/T1.6-round5.md. Evidence in note seq 404, read back from the ledger. Verified: ./h check 15 PASS; ./h scan clean; 48 parameters by regex.
  NEXT: Lead: commit docs/env_spec.md, docs/review_responses/T1.6-round5.md and D-0070 by name. Pass T1 to T3 (and optional T4) to protocol-author. Dispatch prof-or for round 6 with note seq 404.
  RISKS: If T2.4's fit gives no item-department correlation, the draws are independent and the spread label collapses (L25). Protocol v1.2 still cites D-0065 until T1 lands.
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
