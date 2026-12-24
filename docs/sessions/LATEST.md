Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T01:02:42Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/80 done. Ledger: 596 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [in_progress] test-engineer: Write the simulator tests first, from the spec
  T2.5 [review] calibration-analyst: Source the operating parameters
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T1.10 [in_progress] protocol-author: Answer prof-or's T2.5 review in the spec and protocol before the freeze
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T01:02:42Z by protocol-author):
  T1.10: answered prof-or's T2.5 r1 (B1, M1-M5, q1-q6) in docs/env_spec.md v1.1 (sha256 78ca6b99...) and docs/RESEARCH_PROTOCOL.md v1.5.5 (sha256 99fbc5d6...), from env_spec 1.0 at 4ffc462 and protocol v1.5.4 at 0aebf89. Decisions D-0113 (range table in protocol 13.1), D-0114 (non-perishable pack floor 12; m3), D-0115 (shelf life by sales-rate rank within class; T2.5a four cells), D-0116 (lead times 1/1/1, np range 1-7; envelope over classes; grid gains +5,+6 by rule), D-0117 (margin realism: RGM of H* attempt 0 in the pilot vs Census 0.214-0.277, sentence only), D-0118 (spoilage realism: WR_c vs EIB-121 fresh 0.04-0.12, sentence only; FIFO direction; P43 not run). Response with per-document c
  NEXT: prof-or reviews T1.10; the G1 board re-reviews the change set (D-0112). calibration-analyst updates configs/params/operating_t25.json and the T2.5 memo to env_spec 1.1 and sources the M5 retailer's gross profit rate (must be recorded before T2.4's first M5-reading run). Lead: widen T2.5a's acceptance text to the four cells and pack/cover report; brief T2.2 (pack floor 12, shelf-life rank rule, lea
  RISKS: Two extra lead-time shift levels (24 shift worlds) follow from D-0116 under the registered 8.2 rule; the realism checks moved from pre-G2 (D-0108) to the pilot, which prof-or may contest; protocol 4.10's H* example still uses L=3 (valid arithmetic, now a shifted world); T2.2 tests written against en
Reviews not yet passed:
  task:T2.5 prof-or: revise (docs/reviews/task-T2.5__prof-or__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
