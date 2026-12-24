Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T02:35:26Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 17/81 done. Ledger: 681 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [review] test-engineer: Write the simulator tests first, from the spec
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T02:24:45Z by test-engineer):
  T2.2 round 2 done on branch worktree-agent-a7777a3bd03b92c24 at f674e22 (main 45b75fe merged; env_spec 1.3.2 sha256 99f5e3f3; protocol v1.5.8). 265 tests. Added per prof-or r1: the hindsight-shock reconstruction (property test plus a fixed clipped-price case), the model channel (exact 14.4 keys, true values under every shift, seed and day invariance, copies), reward withholding in ArmView(env, *, train=False) including the sealed-world refusals in test_seal, and the parameter-file loader tests against configs/params/operating_t25.json. Also brought the tests to env_spec 1.3.2 item 24 (day_of_year, integer-cent rounding and ceiling, P06-only grid, the final observation, D-0141's static-check 
  NEXT: prof-or re-reviews T2.2 with docs/review_responses/T2.2-round1.md. After the pass, the lead merges, run-operator reruns the fail-first suite from main (D-0133), then T2.3 builds storegym to tests/sim. test-engineer still owes the per-SKU loader rules once T2.4 fixes its format, and T2.3a's registered mutation runs.
  RISKS: Event-name lines are checked by parsing and absence, not by counting lines, since the format is T2.7's. The training-view guard on sealed worlds is tested only in a subprocess, which is how those worlds can load. Loader readings in D-0140 (a missing ID counts as unlabelled; deviation_decision as the
Reviews not yet passed:
  task:T2.2 prof-or: revise (docs/reviews/task-T2.2__prof-or__r2.md)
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
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
