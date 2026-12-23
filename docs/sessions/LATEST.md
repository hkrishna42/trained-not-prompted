Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:10:54Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 8/74 done. Ledger: 184 events.
In flight:
  T1.1 [in_progress] literature-scout: Verify every seed source
  T1.2 [in_progress] literature-scout: Novelty and positioning search
  T1.3 [in_progress] literature-scout: Venue, policy and naming memo
  T1.4 [review] calibration-analyst: Data licence memo for M5 and the fallbacks
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:10:09Z by calibration-analyst):
  T1.4: wrote docs/data_licence_memo.md (uncommitted, per the lead). The M5 terms are the Kaggle rules of both tracks: 7.A non-commercial only, academic research included; 7.B no redistribution. Read at the source 2026-12-22 with no sign-in and no download. Filed Q-020 (blocks T2.1), D-0024 (Kaggle rules govern; fitted parameters unpublished until Q-020), and a note that data/derived is not git-ignored. Task is in review; ./h check all PASS.
  NEXT: Lead: commit the memo plus ledger and renders; dispatch integrity-auditor on T1.4; then rerun ./h task done T1.4 once the review is filed. T2.1 waits on Q-020.
  RISKS: The non-commercial clause against the startup purpose is unresolved. Rule 8.B's Kaggle-sharing clause is ambiguous after the competition closed. The ScienceDirect M5 paper (403), the IRI terms and the Dominick's manual were not read.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
