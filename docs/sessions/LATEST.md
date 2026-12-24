Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T00:36:05Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/80 done. Ledger: 583 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [in_progress] test-engineer: Write the simulator tests first, from the spec
  T2.5 [review] calibration-analyst: Source the operating parameters
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T1.10 protocol-author    Answer prof-or's T2.5 review in the spec and protocol before the freeze
Last handover (2026-12-24T00:27:18Z by calibration-analyst):
  T2.5 submitted for prof-or review. Wrote configs/params/operating_t25.json (48 parameters, labels and the G1 default and range text verbatim from env_spec 15; the 19 operating rows with verified evidence and locators), docs/T2.5_operating_parameters.md (the sourcing memo), and scripts/check_param_file.py. Seven refs recorded verified (seqs 562-568): all were read in full today, and the ledger text names each number's locator. D-0107 (seq 569) records the P30 classification band as the G1 default before any M5 read. D-0108 keeps every operating parameter ASSUMPTION (0 CITED) and proposes four spec and protocol changes. Verified by registered run R-20261224-002630-63e1b0 (dev, commit ea06302, 
  NEXT: Lead: request the prof-or review of T2.5. Take the D-0108 proposals (P38 range, P34 default, margin and spoilage realism reports) to the spec author and protocol-author before the G1 freeze. Add a follow-up task for the P42 share check after T2.4 and before G2. If G1 changes env_spec.md, rerun scripts/check_param_file.py under ./h run exec: it fails on a new spec sha256 by design.
  RISKS: The P30 record (D-0107) must stay ahead of T2.4's first M5 read; a later band change is a protocol 12 deviation. P38 and P34 defaults are less demanding than the only verified sources, so the inventory problem may be easier than real stores. WebFetch cached the source PDFs under ~/.claude/projects (
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  task:T2.5 prof-or: revise (docs/reviews/task-T2.5__prof-or__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
