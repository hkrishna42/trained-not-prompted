Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:11:58Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 367 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:11:52Z by sim-engineer):
  T1.6 round 3, final: B4 fixed (D-0052) and prof-or r2 answered. Also answered protocol v1.1's 16.3: N1 (spec 11 and 14.2 scope) and N2 (variant worlds in spec 12.1, disposal_rate observed, D-0061). Agreed protocol 3.5's rule on the draw limits, and checked the three visibility groups against spec 11. The response is docs/review_responses/T1.6-round2.md. Final evidence is in note seq 363 (replaces seq 359's hashes). Verified: ./h check 15 PASS; ./h scan clean; 48 parameters by regex.
  NEXT: Lead: commit docs/env_spec.md, docs/review_responses/T1.6-round2.md and D-0052, D-0053, D-0061 by name. Pass protocol items Q3, Q6, Q8 and Q9 (and optional Q7) to protocol-author. Dispatch prof-or for round 3 with note seq 363.
  RISKS: Q3 (clipping as a rival explanation) and Q6 (source counts in 13.1) have not landed in protocol v1.1. If most M5 elasticities land at the inelastic edge, the question goes to Hari under D-0036. Date-keyed end-game behaviour can only be audited after training.
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r2.md)
  task:T1.5 prof-rl: revise (docs/reviews/task-T1.5__prof-rl__r2.md)
  task:T1.5 prof-stats: revise (docs/reviews/task-T1.5__prof-stats__r2.md)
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
