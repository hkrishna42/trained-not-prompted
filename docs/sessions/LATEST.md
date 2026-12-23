Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T04:03:35Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/76 done. Ledger: 430 events.
Ready to start (dependencies met):
  T1.8 lead               Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T04:03:35Z by protocol-author):
  Protocol v1.3.1: protocol side of sim-engineer's G1 consistency check (seq 427). Mismatches 1, 2, 3 and 5 fixed: oracle-list is privileged; superseded decisions cited through D-0070 and D-0059; P12 and spec 8 cited for the window constraint; the false band-edge sentence in 8.1 corrected. Evidence note seq 429. ./h check 15 PASS. Uncommitted; no decision filed.
  NEXT: Lead: commit docs/RESEARCH_PROTOCOL.md and docs/review_responses/T1.5-reconciliation.md together with sim-engineer's spec fixes, then rerun the consistency check on both committed files before G1 and T1.9.
  RISKS: Spec-side mismatches 4 and 6 are sim-engineer's. Protocol 4.1's citation of spec 16 item 16 for variant worlds is correct only once the spec adds them.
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
