Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T06:52:42Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 24/85 done. Ledger: 1054 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [in_progress] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3a [in_progress] test-engineer: Break storegym on purpose: the spec's mutation check (section 16 item 19)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T06:52:41Z by lead):
  T2.7a passed (prof-rl r1); test-engineer is closing it. Its runs from main (R-20261224-063811-2eb490 2 failed 28 passed, R-20261224-063832-a91eb9 68 of 68 breaks caught) expose two text.py faults: fences and integers over 4300 digits. T2.7 is reopened and sim-engineer is fixing both in a worktree; D-0180's owner must decide in writing on D-0184 readings (1) and (3). G2 conditions are noted: main must have no red gating tests, and a rerun of T2.7a's two commands with a new expected outcome written first. T2.3a's break driver (22 breaks) is running. Waiting on Hari: Q-027 and the G1 signing batch (last hari event seq 701).
  NEXT: When sim-engineer's T2.7 fix returns, have test-engineer write the new expected outcome for T2.7a's two commands and for test_text_wrapper.py, merge the fix after checking the G1 documents are unchanged, have run-operator rerun from main, then test-engineer reviews T2.7. When T2.3a returns, merge its test-only branch under D-0171, cite runs from main, prof-or reviews; the Q_max loader refusal goes
  RISKS: Merge order matters: T2.3a's expected outcome is tied to the src tree. Fix both text.py faults before G2. Hari's signatures are the only G1 blocker.
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r11.md)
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
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
