Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T02:49:40Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 18/81 done. Ledger: 695 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.3 sim-engineer       Build the store simulator to pass those tests
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T02:49:40Z by lead):
  prof-or passed T2.2 in round 4 (docs/reviews/task-T2.2__prof-or__r4.md) on the resubmission at seq 689 citing the fail-first run from main R-20261224-023949-f6529d, which prof-or checked itself against the outcome fixed at seq 681. Test-engineer was asked to run task done T2.2 to close it. prof-or's r4 minors are carried to the G2 package in a lead note.
  NEXT: Confirm ./h task show T2.2 says done. Then dispatch sim-engineer on T2.3 as a new agent with worktree isolation: task start T2.3, build from docs/plans/T2.3-storegym-plan.md test-first, judged on tests/sim except test_text_wrapper.py (D-0131), cited runs only from main after the lead merges (D-0126, D-0133), D-0132 dependencies, D-0146 no-peek owners. T2.3's reviewer is test-engineer.
  RISKS: If T2.2 is not yet done, T2.3 start is refused. Q-026 worktree commit bug still open. Hari's T0.8 acceptance note is not recorded (last hari event seq 553). G1 waits on Hari's items and a round-5 board review of the spec delta from 0aebf89.
Reviews not yet passed:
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
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
