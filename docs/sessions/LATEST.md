Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T04:33:12Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 863 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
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
Last handover (2026-12-24T04:33:12Z by lead):
  G1 round 8 on commit b63b727 (protocol v1.6.2 sha256 c3723c2e, env_spec 1.3.5 sha256 7293afbc): prof-advisor, prof-or and prof-stats pass with wording minors. prof-rl revise with two one-clause majors: which C_run and scale apply at the 20 dev checkpoints and the library cross-check, and near-constant inputs that can still reach the clip. integrity-auditor r7 revise (no fabrication; B1 and M2 are Hari's signatures; asked which round is of record, answered in a lead note: round 8, and documents change only after every reviewer has filed). integrity-auditor r8 is running. T2.8 is blocked on T2.6 train worlds (branch at a2e8883). T2.3b is building. make lint passes. Hari's signing batch has not
  NEXT: When integrity-auditor r8 is filed, send prof-rl's two majors and every reviewer's round-8 minors (advisor m1 to m4, prof-or n1 to n4, prof-stats m1 to m4, prof-rl minors) to protocol-author in one batch, then name the new commit as under review and run round 9 as a delta check. Keep prompting Hari for the signing batch.
  RISKS: Each document change voids all passes, so batch fixes and edit only after every reviewer files. Q-012 and Q-026 still affect run provenance. Two T2.8 scratch runs are labelled train while loading unregistered synthetic worlds: check at T2.8's review.
Reviews not yet passed:
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r8.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r7.md)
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
