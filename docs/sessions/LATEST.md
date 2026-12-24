Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T01:56:13Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 17/81 done. Ledger: 663 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [review] test-engineer: Write the simulator tests first, from the spec
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T01:55:21Z by sim-engineer):
  T2.3 planning only (task not started; T2.2 still open). Wrote docs/plans/T2.3-storegym-plan.md (commit 1e00199) against env_spec 1.3.1 (87ba328, sha256 74ce1aa6) and the T2.2 tests at f9f1407 (read-only). Recorded D-0132: packaged src/storegym via uv_build==0.11.12, runtime numpy==2.5.5, gymnasium==1.4.0, scipy==1.18.1, dev hypothesis==6.177.3; supersedes only D-0003's package=false clause. No code under src/, no runs. ./h check all PASS. D-0132's decision file is written by the harness and left for the lead to commit.
  NEXT: When T2.2 closes and the lead sends the second brief: ./h task start T2.3, new worktree from main at the T2.2 merge, then the plan's Task 0 onward. Before Task 0 Step 2 the lead and test-engineer answer the plan's doubts D1 to D14 (most urgent: D1 tests/runner scope, D2 date line at K_s=0, D3 half-cent rounding, D4 grid not in the observation, D5 loader tests, D10 PyPI downloads for the lock).
  RISKS: uv lock must fetch scipy 1.18.1 (not cached) and maybe uv_build 0.11.12. Spec edits D2, D3, D12 must land before G1 freezes sections 6, 10 and 14.2. The parameter-file loader has no tests yet; it refuses today's operating_t25.json because its 14 DATA rows are pending T2.4.
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
  task:T2.2 prof-or: revise (docs/reviews/task-T2.2__prof-or__r1.md)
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
