Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:28:27Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 390 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:28:27Z by lead):
  Protocol v1.2 committed at 74a7593 (claims scoped to these trained policies, option b of N-B1; end-game rule covers all windows; shift seal by loader, freeze and audits pending Q-023; R1-R6 from the spec; D-0062..D-0064, D-0066..D-0068). The same prof-stats and prof-rl are on round 3. A lead note lists the duties the protocol assumes, enforced at dispatch: T2.4 waits for the P30 record; G2 order check; the T2.9 dev-window probe gates tuning; shift-seal audits before T6.1 and G6; T3.6 waits for T3.3. Q-023 (C14 to cover shift and variant worlds) was filed for Hari. T1.6 r4 by prof-or is revise, B6 (sequential truncation attenuates the department shift); sim-engineer is fixing it with a steer 
  NEXT: When prof-stats and prof-rl file round 3, read both, then send protocol-author the combined findings if either is revise; on two passes, have it close T1.5. When sim-engineer returns T1.6, commit by name and send the same prof-or back for round 5. After both pass, reconcile the committed spec and protocol, then T1.7. Push only through scratchpad pushcheck.sh.
  RISKS: The spec review keeps finding new issues in each new mechanism (four rounds). If round 5 is revise again, take it to prof-advisor on scope. Hari's queue: Q-011, Q-019, Q-020, Q-021, Q-022, Q-023, and D-0064 (language-model arms).
Reviews not yet passed:
  task:T1.5 prof-rl: revise (docs/reviews/task-T1.5__prof-rl__r2.md)
  task:T1.5 prof-stats: revise (docs/reviews/task-T1.5__prof-stats__r2.md)
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r4.md)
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
