Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:37:44Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 10/74 done. Ledger: 273 events.
In flight:
  T1.1 [review] literature-scout: Verify every seed source
  T1.2 [review] literature-scout: Novelty and positioning search
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:37:44Z by lead):
  T1.4 passed integrity-auditor round 3 (docs/reviews/task-T1.4__integrity-auditor__r3.md). The memo at 3263f06 quotes the M5 rules and the rules acceptance deadline (2020-06-23) at their sources. Whether a 2026 acceptance grants use rights is unknown and is left to Hari (Q-020, notes 254 and 266). The Zenodo CC BY copy is ruled out by D-0026. calibration-analyst was asked to close T1.4 itself with --commit 3263f06. T1.2 is with prof-advisor. T1.1 is with literature-scout after r1 revise (its new D-0028 is uncommitted, not yet returned).
  NEXT: Confirm T1.4 is done (./h task show T1.4). When literature-scout returns T1.1, commit its files by name and send the same T1.1 auditor back for round 2. On a T1.2 pass, close it and dispatch T1.5 (protocol-author) and T1.6 (sim-engineer) in parallel. Push only through scratchpad pushcheck.sh.
  RISKS: Q-020 may remove M5. ReStock is unread before G1. Q-019 and Q-021 are open.
Reviews not yet passed:
  task:T1.1 integrity-auditor: revise (docs/reviews/task-T1.1__integrity-auditor__r1.md)
  task:T1.2 prof-advisor: revise (docs/reviews/task-T1.2__prof-advisor__r1.md)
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
