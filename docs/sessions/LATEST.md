Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T07:17:31Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 24/85 done. Ledger: 1073 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [review] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3a [review] test-engineer: Break storegym on purpose: the spec's mutation check (section 16 item 19)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T07:14:17Z by test-engineer):
  T2.3a submitted on branch worktree-agent-af8d1f6d58c098f5e at 4721a82 (test-only; src ff3c6284 untouched). breaks_t23a.py applies item 19's six breaks as 13 variants: all caught, 11 by T2.2's tests, the r break only by T2.3b's loader tests (storegym does not draw r; D-0186). New: test_qmax.py (12 cases, failing first, P07 ceil(cap/pack) <= Q_max) and test_regime_rule.py (2 cases, pass). breaks_t23b.py retargeted to T2.3c's text, 33/33. Kit Q_max raised to 10^9 and T2.7a's Q_max-dependent tests adapted, so a P07 check leaves tests/sim green (D-0187). Verified by registered scratch runs R-20261224-065804-0fde92, -065806-2db5d8, -070126-1aa226, -070409-e35dae; expected outcome of the runs from 
  NEXT: Lead: merge the branch under D-0171 after checking the G1 documents are unchanged; run-operator makes runs 1 to 3 of T2.3a-expected.md from main with --no-editable and checks them against it; test-engineer resubmits citing them; prof-or reviews. Before sim-engineer's P07 fix, take the seed-dependence question (ledger note, D-0187) to the board.
  RISKS: A reset-time P07 refusal is seed-dependent and could refuse a sealed campaign's (world, seed). If T2.7's text.py fix merges before the runs, T2.7a's two failures disappear and the counts move as the note says. write-off-a-day-late is caught by one test only.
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
