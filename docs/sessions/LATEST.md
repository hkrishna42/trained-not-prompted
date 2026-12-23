Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:01:01Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 11/74 done. Ledger: 301 events.
In flight:
  T1.2 [review] literature-scout: Novelty and positioning search
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:44:24Z by lead):
  Phase 1 status: T1.1 done (integrity-auditor r2 pass; final commit a56637b, corrected counts in note 275), T1.3 done, T1.4 done (r3 pass; memo commit 3263f06). T1.2 is with literature-scout for prof-advisor's r1 findings: RQ2 is done as worded, the RQ3 search needs OR journals, SSRN, Semantic Scholar and Besbes-Zeevi, plus the deployed trained inventory policies and the section 5 consequences. A harness gap is noted for Hari: the commit field is set only at first submission.
  NEXT: When literature-scout returns T1.2: commit docs/related_work.md and docs/review_responses/T1.2-round1.md by name, then send the same prof-advisor back for round 2. On pass, have the owner close it, then dispatch T1.5 (protocol-author) and T1.6 (sim-engineer) in parallel. T1.5's brief: fix the shift range in advance and report no break-even as a result. Then T1.7 office hours, which also covers rew
  RISKS: Open for Hari: Q-011, Q-019, Q-020 (M5 rights), Q-021 (title). ReStock is unread before G1. The novelty claim narrows to RQ3 plus RQ1's trained arm.
Reviews not yet passed:
  task:T1.2 prof-advisor: revise (docs/reviews/task-T1.2__prof-advisor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
