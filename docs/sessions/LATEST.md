Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:24:46Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 381 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:24:13Z by sim-engineer):
  T1.6 round 4: fixed prof-or r3 B5 with D-0065 (supersedes D-0052). The margin band is fixed before any elasticity estimate exists, the ledger order is checked at G2, and later changes are deviations reported against the pre-registered counts. Answered M-E1 (edge SKUs' r = 1 consequences; source readable; by-source results required), M-E2 (s_max = 0.5, new weak source) and M-E3 (shared department component in draws), plus m11 to m14. Response in docs/review_responses/T1.6-round3.md. Evidence in note seq 378. Verified: ./h check 15 PASS; ./h scan clean; 48 parameters by regex.
  NEXT: Lead: commit docs/env_spec.md, docs/review_responses/T1.6-round3.md and D-0065 by name. Pass R1 to R6 to protocol-author for v1.2. Consider a task dependency making T2.4's elasticity fit wait for T2.5's band decision. Dispatch prof-or for round 4 with note seq 378.
  RISKS: The band-ordering rule depends on the ledger order and an auditor check, unless the lead adds a task dependency. If T2.4 cannot separate s_d, the draws fall back to independent and the spread label collapses. With s_max = 0.5 and M5's weak price variation, the 50% trigger to Hari is likely.
Reviews not yet passed:
  task:T1.5 prof-rl: revise (docs/reviews/task-T1.5__prof-rl__r2.md)
  task:T1.5 prof-stats: revise (docs/reviews/task-T1.5__prof-stats__r2.md)
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r3.md)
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
