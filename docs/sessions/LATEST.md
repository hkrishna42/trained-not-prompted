Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:39:23Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 19/81 done. Ledger: 778 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.3 [review] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:37:11Z by calibration-analyst):
  T2.1 closed on integrity-auditor r1 pass (task done recorded). Lint fix in scripts/check_param_file.py: open() in verified_refs() is now in a with block (ruff SIM115), commit 3402b31. make lint: All checks passed. SIM102 does not fire anywhere in the repo with the locked ruff 0.17.8, so there was nothing to fix for it. T2.5 rerun from main R-20261224-033635-2ba086 (3402b31, dirty=False, exit 0, the same command as R-20261224-013619-16fbf0) has identical metrics: parameters 48, ASSUMPTION 33, CITED 1, DATA 14, problems 0, data_rows_pending_registered_file 14, operating_rows_range_not_run 7, operating_rows_with_evidence_bearing_on_value 4, operating_rows_with_verified_evidence 9. The only outp
  NEXT: Lead: commit the ledger and results for R-20261224-033635-2ba086. Decide whether configs/params/operating_t25.json should be re-pinned to env_spec 1.3.3 and protocol v1.5.9; it still declares 87ba328. The auditor's T2.1 r1 minors that are notes for later: rule 7.B's first sentence for the T2.4 and vast.ai runbooks, and the registry pointer at seq 742 to 746 that names the pre-fix shape run.
  RISKS: None from the edit. The T2.5 parameter file declares superseded spec and protocol texts.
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
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
