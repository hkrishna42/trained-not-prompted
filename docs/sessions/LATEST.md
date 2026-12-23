Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T04:36:48Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/77 done. Ledger: 477 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T04:36:48Z by lead):
  G1 r1 fixes progressing. Spec committed at 2031a4e: D-0082 (the world loader matches the declared family; shifted train and dev worlds defined) and D-0083 (calibration rules fixed in spec 5.3: suspect stockout runs, the dev-window holdout, 36 candidates, a log-predictive criterion). Related work committed at fa375d5: an 18-row classical OR per-SKU strand; heuristic class H* (base-stock or (s,S) with expiry-triggered markdowns, Fadda 2024); gym-invmgmt corrected (information-matched: blind RL 58-64 vs blind heuristics 56-61, informed 73-75 vs 70-72, MSSP-I 95 is the oracle analogue); StoreBench's model is a GRPO-tuned language model; no claim that joint pricing and ordering is new. protocol-a
  NEXT: When protocol-author returns v1.4: commit the protocol, G1-round1-protocol.md and its decisions by name. Run sim-engineer's read-only cross-check of v1.4 against the spec at 2031a4e. Write the round-2 G1 package (correct weakness 3; list the round-1 changes). Send the same five G1 reviewers back (SendMessage each). G1 needs Hari's T0.8, T0.7, T0.9 and acceptance of D-0079 and D-0072 before he sign
  RISKS: Most of the classical strand is abstract-only. Tuning H* within 30 attempts needs formula-set parameters. The misreading survives in docs/review_responses/T1.2-round1.md as a round record (left as is).
Reviews not yet passed:
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r1.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r1.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r1.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
