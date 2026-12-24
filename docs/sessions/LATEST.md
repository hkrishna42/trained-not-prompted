Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:23:28Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 18/81 done. Ledger: 733 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 [in_progress] calibration-analyst: Acquire M5 and register every file
  T2.3 [review] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:23:28Z by lead):
  T2.3 storegym built by sim-engineer on branch worktree-agent-a02d3a667534022c4 at 1a78b8f (scratch: 246 gating tests pass at lab and deep, text wrapper 9 pass, bench about 3449 store-days per second, no test file changed), in review by test-engineer (package docs/review_packages/T2.3.md). Q-020 signed by Hari at seq 701, Kaggle token saved by Hari at ~/.kaggle/access_token (lead never read it, opened nano at his request, noted in ledger), T2.1 M5 download in progress by calibration-analyst. Protocol 9.7 practice summary settled (v1.5.9, env_spec 1.3.3, D-0149). G1 round 5 requested on the delta 0aebf89 to 69ec3d9: prof-or pass, prof-stats revise (3 majors), prof-advisor revise (2 majors plus
  NEXT: When the integrity-auditor's G1 r5 report lands, forward its findings to protocol-author. When protocol-author returns, add G1.md a round-5 section naming the exact commit Hari signs (prof-advisor M3), get a clean ./h check, and send all five board members back for round 6. When test-engineer's T2.3 verdict lands: if pass, merge the branch into main with export UV_NO_EDITABLE := 1 in the Makefile 
  RISKS: prof-rl's blocking finding may need a design change (lead-time variation in train worlds) rather than wording. Q-026 worktree commit bug still open. make lint fails on scripts/check_param_file.py (ruff SIM115, calibration-analyst to fix). Hari's T0.8 acceptance note still not recorded (last hari eve
Reviews not yet passed:
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r5.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r5.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r5.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r5.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C5-data: data/raw/m5/calendar.csv is not in the manifest; data/raw/m5/m5-forecasting-accuracy.zip is not in the manifest; data/raw/m5/sales_train_evaluation.csv is not in the manifest; data/raw/m5/sales_train_validation.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
