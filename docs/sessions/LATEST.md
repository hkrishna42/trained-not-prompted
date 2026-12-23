Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T01:20:06Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 9/74 done. Ledger: 219 events.
In flight:
  T1.1 [in_progress] literature-scout: Verify every seed source
  T1.2 [in_progress] literature-scout: Novelty and positioning search
  T1.4 [review] calibration-analyst: Data licence memo for M5 and the fallbacks
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T01:17:38Z by lead):
  T1.3 done (no reviewer): docs/venue_memo.md, committed 52e36a2. The working title collides with an anonymous paper under review (github.com/sanim-yousuf/trained-not-prompted); storegym is free. RLJ is paused until 2027-01-01; to be presented at RLC 2027, submit by about 2027-03-06. Q-021 (names) filed for Hari. A lead note carries the paper-stage items (anonymity, competing interests, arXiv endorsement, RLJ LLM rule scope). T1.3's near-miss leads (Q-Store Gym, the hackathon environments, BazaarBATNA) were forwarded to the T1.2 agent. T1.4 is in review with integrity-auditor; T1.1 and T1.2 are still running.
  NEXT: As T1.1 and T1.2 return: check the file, commit it by name (not git add -A while other agents write), request its review (T1.1 integrity-auditor, T1.2 prof-advisor), dispatch the reviewer. When the T1.4 verdict arrives: on pass, rerun ./h task done T1.4 (owner calibration-analyst) to close it; on revise, send the findings to calibration-analyst.
  RISKS: Hari has not answered Q-020 (M5 non-commercial vs the startup) or Q-021 (title); both bear on G1. Q-019 is still open and blocks G1 through T0.8.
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
