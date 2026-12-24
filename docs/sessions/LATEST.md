Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T06:14:11Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 23/85 done. Ledger: 1020 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [review] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.7a [in_progress] test-engineer: Tests for the language-model wrapper's reply parser, fallback, rules text and token count (env_spec 14.2, D-0179, D-0180)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
Last handover (2026-12-24T06:14:11Z by lead):
  T2.3c passed (test-engineer r2) and closed. T2.3a started (test-engineer worktree): item 19 breaks from main, retarget breaks_t23b, Q_max load-check test, regime label and rule test. T2.7 is resubmitted with runs from main (R-20261224-060536-0f5d87 24 passed, R-20261224-060549-7d0d50 token metrics), and test-engineer is on round 2. T2.7a (parser, rules, token and label tests) is building. Q-027 raised: the repository is on an iCloud-synced Desktop (FXICloudDriveDesktop = 1), with a sync-conflict duplicate .pth seen in .venv, plus whether the guard should enforce --no-editable. G1: four professors pass be73a69, and the integrity-auditor waits on Hari's signatures. Hari's batch has not reached
  NEXT: When test-engineer passes T2.7 round 2, sim-engineer runs task done T2.7. When T2.7a or T2.3a return, write their packages, merge test-only branches under D-0171 after checking that the G1 documents are unchanged, have run-operator make cited runs from main, then review (T2.7a by prof-rl, T2.3a by prof-or). Any src fix those tests force goes to sim-engineer. Watch for Hari's answer to Q-027 and hi
  RISKS: The iCloud sync may duplicate or delay ledger, results or data files. Hari's signatures are the only G1 blocker. Never merge changes to the two G1 documents before the signature.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r11.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
