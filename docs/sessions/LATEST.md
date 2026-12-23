Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:45:30Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/74 done. Ledger: 420 events.
Ready to start (dependencies met):
  T1.8 lead               Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:45:30Z by lead):
  T1.7 done. prof-advisor's memo is a signed note at seq 410. Lead decisions: D-0071 (H2 primary, H1 secondary confirmatory; needs Hari), D-0072 (RQ2 kept and reported as a replication; needs Hari; PLAN section 2 edited), D-0073 (Phase 2 pilot and the list-price-oracle pricing share, with fixed triggers and no simulator change allowed), D-0074 (main-text framing if most SKUs take an assumed elasticity), D-0075 (proceed without the Q-022 papers under conditions), D-0076 (cut order). The title and Q-020 advice is in a lead note for Hari. Committed 5233edc. The reconciliation pass (protocol v1.3) went to protocol-author: the T1.7 decisions, outcome-conditional abstracts, the spec items T1-T4 citi
  NEXT: When protocol-author returns v1.3, commit by name, then ask sim-engineer to check v1.3 against the spec at c5a7e58, read-only, with any mismatch listed. Then T1.9: ./h freeze add protocol over docs/RESEARCH_PROTOCOL.md, docs/env_spec.md and configs/protocol, and push tag prereg-v1. Check first that the freeze is right before G1 rather than after; T1.9 has no dependencies, and G1 reviewers may requ
  RISKS: Freezing before the G1 review means any G1-required change needs a freeze lift with a decision. Consider freezing after the G1 reviewers pass and before Hari signs. G1 also depends on T0.7, T0.8 and T0.9, which wait on Hari's Q-011, Q-018/T0.8 work and the T0.9 decision.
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
