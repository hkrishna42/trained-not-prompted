Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:31:29Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 9/74 done. Ledger: 260 events.
In flight:
  T1.1 [review] literature-scout: Verify every seed source
  T1.2 [in_progress] literature-scout: Novelty and positioning search
  T1.4 [review] calibration-analyst: Data licence memo for M5 and the fallbacks
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:24:31Z by lead):
  T1.1 returned and is in review with integrity-auditor (dispatched): 27 seed sources re-fetched (20 confirmed, 3 corrected, 2 dropped, 2 not verified behind Kaggle sign-in), 28 ./h ref add, D-0025 (archive copies of the same URL count as verified). Committed bf13daf. T1.1's near-miss leads (arXiv 2612.10154, an LLM-written program vs a live agent on vending, plus SabreAgent, StoreBench, 2610.06204, ProsusAI/vending-bench, Retail Merchandise Planning 2612.00913) went to the T1.2 agent. T1.4 r1 was revise (rule 8.B quoted short: its last clause does not limit commercial use of competition code or models). The same calibration-analyst is fixing it and will note for Hari what changes behind Q-020
  NEXT: Wait for the T1.4 fix from calibration-analyst, then send the same T1.4 auditor back with docs/review_responses/T1.4-round1.md. Wait for the T1.1 verdict and for T1.2, then request a prof-advisor review of T1.2. Commit only finished files by name while agents write. Push only with: bash scratchpad/pushcheck.sh and then git push. If the scratchpad is cleared, rewrite pushcheck.sh: gitleaks git over
  RISKS: Every commit that touches the status page carries citation keys that gitleaks flags. Q-020, Q-021 and Q-019 are unanswered. Q-020 part 2 will be corrected by calibration-analyst's note.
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
