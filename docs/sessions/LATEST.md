Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T01:53:43Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 17/81 done. Ledger: 661 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [review] test-engineer: Write the simulator tests first, from the spec
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T01:45:52Z by test-engineer):
  T2.2: 174 tests written first from env_spec (now 1.3.1) on branch worktree-agent-a7777a3bd03b92c24, commit fca3464: tests/sim (161, the T2.3 gate; test_text_wrapper.py also T2.7) and tests/runner (13, the T2.8 gate). Fail-first run R-20261224-014450-3de6d9: 174 failed, every one on missing storegym or experiments. The contract sim-engineer builds to is the tests/sim/simkit.py docstring plus D-0109 (API, resolved-world schema), D-0110 (readings of silent points), D-0111 (scope, deferrals, runner CLI, test dependencies), D-0119 (storegym.assign for item 23), D-0128 (mutation self-check not cited). Verified: ruff clean on tests; ./h check 16 PASS. An uncited self-check against a scratch referen
  NEXT: prof-or reviews T2.2, prof-rl for the seal and runner tests (protocol 10.10). After review, the lead merges the branch, removes the Makefile's exit-5 mapping (D-0004), and has sim-engineer pin hypothesis==6.177.3, numpy==2.5.5 and gymnasium==1.4.0 in pyproject (D-0111). Then T2.3 builds storegym to tests/sim. test-engineer writes the deferred tests (items 15, 20, 22-P42, 14.2 reply parsing) when t
  RISKS: Run records from worktrees carry main's commit, not the code that ran (Q-025). Several readings in D-0110 are mine where the spec is silent (seal for non-official test/shift runs, U independent of T, strict check_env, final observation unpinned). With K_s = 0 the array has no day of year but 14.2's 
Reviews not yet passed:
  task:T2.2 prof-or: revise (docs/reviews/task-T2.2__prof-or__r1.md)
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
