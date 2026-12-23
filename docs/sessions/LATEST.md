Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:38:55Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 10/74 done. Ledger: 276 events.
In flight:
  T1.1 [review] literature-scout: Verify every seed source
  T1.2 [review] literature-scout: Novelty and positioning search
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:38:55Z by literature-scout):
  T1.1 round 2 is done and the task is still in review. I re-judged the SalesBench and trained-sales rows against Hamza-Mos/salesbench-prime by reading the tree, paper/salesbench_wab.tex and summary.json: both are confirmed as one source, mos2026salesbench. Round 1's 'no reported training result' was false (README-only reading) and is corrected in docs/RELATED_WORK_SEED.md. New counts per entry: 22 confirmed, 3 corrected, 0 dropped, 2 not verified. Added a 16-entry search log and a basis for each negative statement. Three round-1 negatives with weak support were re-checked and still hold. Answered every finding and question in docs/review_responses/T1.1-round1.md. D-0028 reuses the existing re
  NEXT: The lead sends integrity-auditor back with docs/review_responses/T1.1-round1.md; after a pass, run ./h task done T1.1 --actor literature-scout. If a T1.1-specific ref key is required despite D-0028, run one ./h ref add.
  RISKS: D-0028 departs from the coordinator's request for a new key. The seed's 'SalesBench' could refer to Actively AI's 8 Dec 2026 benchmark rather than the Hamza-Mos work. The harness gives no way to update task evidence while in review; the corrected evidence is in a --task T1.1 note.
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
