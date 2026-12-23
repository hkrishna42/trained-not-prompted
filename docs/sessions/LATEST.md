Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:44:51Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/74 done. Ledger: 419 events.
Ready to start (dependencies met):
  T1.8 lead               Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:40:06Z by lead):
  T1.6 passed prof-or r6 and is closed by sim-engineer at c5a7e58 (D-0070, the loading is the fitted item-department correlation). T1.5 and T1.6 are both done. T1.7 office hours started: the same prof-advisor (the T1.2 reviewer) is asked for a guidance memo filed as a signed ./h note --task T1.7, with advice on six decisions: H1 or H2 primary, RQ2 wording, the title's scope (Q-021), the fallback data if Q-020 rules out M5, the 50% weak or edge trigger, and the unread papers (Q-022).
  NEXT: When the memo arrives, record the lead's decisions from it (./h decision add, --needs-hari where they touch scope or title), then close T1.7. Then dispatch one reconciliation pass to protocol-author covering the T1.7 decisions, the spec items T1-T4 (cite D-0070, the spread label, the holdout spec, the base-world key), prof-stats's r3 minors r1-r6 and prof-rl's three, with sim-engineer checking the
  RISKS: Hari's open items before G1: Q-011, Q-019, Q-020, Q-021, Q-022, Q-023, D-0064, and T0.7, T0.8, T0.9 (G1 dependencies).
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
