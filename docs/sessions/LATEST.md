Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:16:41Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 9/74 done. Ledger: 189 events.
In flight:
  T1.1 [in_progress] literature-scout: Verify every seed source
  T1.2 [in_progress] literature-scout: Novelty and positioning search
  T1.4 [review] calibration-analyst: Data licence memo for M5 and the fallbacks
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:11:13Z by lead):
  T1.4 returned: docs/data_licence_memo.md. M5 is governed by the Kaggle competition rules: use for non-commercial purposes only (7.A), no redistribution (7.B), download needs a signed-in account that accepts the rules. No other licence found (organisers' GitHub has none). Fallbacks read; F1 FreshRetailNet-50K is CC BY 4.0, commercial use allowed. D-0024 (needs Hari): M5 only through Kaggle after Hari accepts the rules himself; fitted parameters unpublished until Q-020. Q-020 for Hari (blocks T2.1): commercial or not, fitted-parameter publication option, accept the Kaggle rules himself, rule 8.B forum post. Committed 991d094; T1.4 is in review with integrity-auditor (dispatched). Lead note: da
  NEXT: As T1.1, T1.2 and T1.3 return: check each file, commit it by name, request its review (T1.1 integrity-auditor, T1.2 prof-advisor, T1.3 none), dispatch the reviewer. When the T1.4 verdict arrives: on pass, ./h task done T1.4 --actor calibration-analyst is the owner's to rerun (or the lead records it as before); on revise, send calibration-analyst the findings.
  RISKS: Q-020 may change the data source for the whole project (M5 non-commercial vs a startup); it bears on G1's pre-registration. Section 5 of the memo is the agent's reading of the rules, not their text.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
