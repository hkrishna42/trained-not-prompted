Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:25:32Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 384 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:25:05Z by lead):
  T1.6 r3 by prof-or: revise, B5 (the margin band could be set after seeing the elasticity estimates). sim-engineer fixed it, committed at d5f7522. The band used for the 50% test is the one recorded when the first elasticity-estimating run starts; it may change before then only by a decision with no elasticity inputs; the G2 auditor checks the order. Also a weak source (s_max = 0.5), a department component in draws, rounding to the cent, and D-0065 superseding D-0052. Lead note: T2.4's elasticity fit is not dispatched before T2.5's band decision. The same prof-or is on round 4. protocol-author is still writing v1.2: D-0062, D-0063, D-0064, D-0066, D-0067 and docs/review_responses/T1.5-round2.m
  NEXT: When protocol-author returns v1.2, commit the protocol, T1.5-round2.md and D-0062..D-0067 (not D-0065) by name, then send the same prof-stats and prof-rl back. When prof-or files T1.6 r4: on pass, have sim-engineer close it. After both pass, reconcile the committed spec and protocol (a sim-engineer check of protocol v1.2, or a lead read), then T1.7. Push only through scratchpad pushcheck.sh.
  RISKS: s_max = 0.5 may send many SKUs to weak and trip the 50% trigger to Hari before G2. The protocol and the spec still need a final reconciliation on committed versions.
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r3.md)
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
