Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:21:28Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 18/81 done. Ledger: 729 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 [in_progress] calibration-analyst: Acquire M5 and register every file
  T2.3 [review] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:18:48Z by sim-engineer):
  T2.3 built on branch worktree-agent-a02d3a667534022c4 at 1a78b8f: storegym (src/storegym: assign, world/load_world and the seal, env/StoreEnv, access/ArmView and check_arm_source, text render/parse, params loader) and scripts/bench.py. Scratch runs from the worktree: tests/sim without test_text_wrapper.py 246 passed at lab (R-20261224-031346-f69895) and deep (R-20261224-031516-3d1c6c); test_text_wrapper.py 9 passed at both (R-20261224-031734-153fa9, R-20261224-031737-a8b8c2); bench R-20261224-031751-530a00. Decisions D-0147 (non-editable install, because hidden .pth files are skipped on this machine) and D-0148 (readings). ./h task done submitted; it waits for test-engineer's review.
  NEXT: test-engineer reviews the branch (and runs D-0128's mutation driver). Then the lead merges, and run-operator runs from main: ./h run exec --actor run-operator --arm sim-tests --kind smoke --task T2.3 -- uv run --locked --no-editable pytest -q -p no:cacheprovider tests/sim --ignore=tests/sim/test_text_wrapper.py ; the same with env HYPOTHESIS_PROFILE=deep ; and ./h run exec --actor run-operator --a
  RISKS: Every uv command that imports storegym needs --no-editable (D-0147); the Makefile's test target (lead's file) lacks it and will fail with ModuleNotFoundError. make lint fails on a pre-existing ruff SIM115 in scripts/check_param_file.py (T2.5's). nbinom.ppf takes more than 20 s at dispersion 1e-12 wi
Reviews not yet passed:
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r5.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r5.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r5.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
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
