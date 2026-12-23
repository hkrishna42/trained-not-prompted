Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:33:26Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 9/74 done. Ledger: 265 events.
In flight:
  T1.1 [review] literature-scout: Verify every seed source
  T1.2 [review] literature-scout: Novelty and positioning search
  T1.4 [review] calibration-analyst: Data licence memo for M5 and the fallbacks
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:33:26Z by lead):
  T1.2 returned: docs/related_work.md, a 20-row closest-work table with a search log (60 arXiv, 17 OpenReview, 36 GitHub, 20 Hugging Face queries), D-0027, and 26 new refs. All four RQs come out partly done. RQ2's direction is published (arXiv 2612.10154: an LLM-written program matches or beats a live agent on vending with pricing). RQ3 is the most novel (no graded shift sweep with LLM arms). StoreBench's RL-trained 27B stays below a rule checklist. The author warns that the working title assumes trained wins without support from the literature. ReStock (OpenReview tqhxBIc3hK) is unread behind a browser check; a lead note says it must be read before G1. Committed 06cfad0; review requested and 
  NEXT: On the prof-advisor verdict for T1.2: if pass, close T1.2 and dispatch T1.5 (protocol-author, docs/RESEARCH_PROTOCOL.md) and T1.6 (sim-engineer, docs/env_spec.md) in parallel, then T1.7 office hours. If revise, send the findings to literature-scout. When calibration-analyst returns, send the same T1.4 auditor back for round 3. When literature-scout returns T1.1, send the same T1.1 auditor back for
  RISKS: The RQ verdicts may force a narrower claim or a new title (Q-021). ReStock could undercut RQ1 or RQ4. Q-020 (M5 use rights) may remove M5 altogether.
Reviews not yet passed:
  task:T1.4 integrity-auditor: revise (docs/reviews/task-T1.4__integrity-auditor__r2.md)
  task:T1.1 integrity-auditor: revise (docs/reviews/task-T1.1__integrity-auditor__r1.md)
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
