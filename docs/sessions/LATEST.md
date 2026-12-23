Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:23:36Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 9/74 done. Ledger: 226 events.
In flight:
  T1.1 [review] literature-scout: Verify every seed source
  T1.2 [in_progress] literature-scout: Novelty and positioning search
  T1.4 [review] calibration-analyst: Data licence memo for M5 and the fallbacks
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:22:24Z by literature-scout):
  T1.1 submitted for review (status review). Marked every row of docs/RELATED_WORK_SEED.md (Status cells plus a new 'T1.1 verification' section): 20 confirmed, 3 corrected, 2 dropped, 2 not verified; 28 ./h ref add records (25 verified yes, 3 no). All sources fetched 22 Dec 2026 via arXiv API/abs/HTML, GitHub API, Zenodo API, raw pages; numbers checked against named tables and sections. D-0025 sets the verification standard for blocked pages. Two notes filed (RetailBench canonical ID; near misses for T1.2). No commit made, per the lead's instruction.
  NEXT: integrity-auditor reviews T1.1; after a pass, the lead reruns ./h task done T1.1 and commits. T1.2 should read the near-miss note, especially arXiv 2612.10154 (question 3) and 2612.00913 Sec. 6.6 (question 2).
  RISKS: RetailBench listing title differs from its v3 printed title; Instacart verified through an Internet Archive copy (D-0025); M5 IJF paper unread (403); SalesBench identity unresolved; Kaggle pages unreadable without sign-in.
Reviews not yet passed:
  task:T1.4 integrity-auditor: revise (docs/reviews/task-T1.4__integrity-auditor__r1.md)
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
