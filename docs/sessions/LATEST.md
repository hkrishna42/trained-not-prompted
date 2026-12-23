Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:27:36Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 388 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:27:36Z by protocol-author):
  T1.5 v1.2 complete, with env_spec round-4 items R1-R6 folded in. docs/RESEARCH_PROTOCOL.md (sha256 a69cdb3b...) and docs/review_responses/T1.5-round2.md (sha256 be0f5a6c...), both uncommitted. D-0068 supersedes D-0067. Final round-3 evidence in note seq 387, which supersedes seq 380's hashes. ./h check 15 PASS.
  NEXT: Lead: commit the protocol, the response and D-0062..D-0068 (except D-0065, sim-engineer's) by name. Make T2.4's elasticity fit depend on T2.5's band decision or a 'G1 default' record. Ask Hari for the C14 shift change before G2. Send prof-stats and prof-rl back with T1.5-round2.md, and sim-engineer for a final reconciliation on the committed v1.2.
  RISKS: sim-engineer has not yet read v1.2 as committed. The task list needs the band-order dependency and the new audit duties (the T2.9 probe gate; the shift-seal audit).
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r4.md)
  task:T1.5 prof-rl: revise (docs/reviews/task-T1.5__prof-rl__r2.md)
  task:T1.5 prof-stats: revise (docs/reviews/task-T1.5__prof-stats__r2.md)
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
