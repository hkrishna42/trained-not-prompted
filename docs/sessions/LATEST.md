Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T04:00:52Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 817 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [in_progress] baseline-engineer: Reference policies and the sanity ladder
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3b [in_progress] test-engineer: Tests for what the spec added after T2.2: D-0148 readings, the dispersion floor and shock bound, the practice summary
Ready to start (dependencies met):
  T2.7 sim-engineer       Text and tool wrapper for language-model agents
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
Last handover (2026-12-24T04:00:47Z by lead):
  T2.3 closed (test-engineer r2 pass on cited runs from main: 246 passed lab and deep, bench R-20261224-034831-042822). New tasks T2.3b (test-engineer, tests for D-0148 readings, D-0157 floor and shock bound, D-0149 practice summary) and T2.3c (sim-engineer, storegym enforces D-0157), both dispatched as needed: T2.3b and T2.8 (baseline-engineer, runner and reference policies; dev-world ranking waits on T2.6) are running in worktrees. G1 round 5 answered at 9536045 (protocol v1.6.0, env_spec 1.3.4, D-0152 to D-0158, margin estimate R-20261224-034930-1bd26a). G1 round 6: prof-advisor, prof-rl and prof-stats revise (held-inputs rule D-0152 needs raw-field definition and registered counts and cons
  NEXT: When prof-or and integrity-auditor file G1 r6, send all round-6 findings to protocol-author (resume the same agent) for protocol v1.6.1 or later, then name the new commit in docs/review_packages/G1.md and run round 7. Point Hari to docs/H3_practice_feedback_comparison.md before he signs D-0072 acceptance. When T2.3b returns, merge after prof-or review and dispatch T2.3c and T2.7 to sim-engineer. W
  RISKS: The held-inputs rule may keep drawing review rounds. Q-012 (dirty flag ignores tests/ and Makefile) and Q-026 (worktree commit) both affect run provenance until Hari fixes the harness (T0.10). Hari's signatures are the critical path for G1.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r6.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r6.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r6.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r6.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r6.md)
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
