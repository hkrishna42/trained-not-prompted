Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T00:21:43Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/78 done. Ledger: 570 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [in_progress] test-engineer: Write the simulator tests first, from the spec
  T2.5 [in_progress] calibration-analyst: Source the operating parameters
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T00:04:49Z by lead):
  T0.8 is in review. Hari applied the change (commit 5b5e139), re-approved the kit with his SSH key (seq 545, duplicate at 547), started T0.8 (546), answered Q-019 option b (552) and submitted T0.8 (553). All signed, C15 PASS. Registered runs R-20261223-223923-3f9fa8 (make test-harness) and R-20261223-224705-879367 (pinned) both ok at 5b5e139. Review package docs/review_packages/T0.8.md. Integrity-auditor dispatched on T0.8. At Hari's instruction D-0105 starts T2.2 (test-engineer, own worktree) and T2.5 (calibration-analyst, main checkout) before G1, against the G1-candidate spec, with no result-producing runs. A worktree pointer was committed by mistake in 1e34101 and untracked in 60e6030, .c
  NEXT: Read the integrity-auditor T0.8 verdict and close T0.8 if it passes. When T2.2 returns, check its run and branch, request the prof-or review, merge after pass, then dispatch T2.3 sim-engineer to build to the tests. When T2.5 returns, check its citations, request the prof-or review. T2.1 waits on Q-020. G1 still waits on Hari: T0.7 (Q-011), T0.9, D-0079 and D-0072 acceptance, Q-020 to Q-024, models
  RISKS: T2.2 and T2.5 run before the spec is frozen, so a G1 change to env_spec.md means rework (D-0105). The passphrase prompt holds the ledger lock for up to 300 s. Chat ! commands reach the terminal late, so Hari should type hari commands directly in a terminal tab.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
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
