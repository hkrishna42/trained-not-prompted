Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T04:57:36Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 880 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3b [review] test-engineer: Tests for what the spec added after T2.2: D-0148 readings, the dispersion floor and shock bound, the practice summary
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
Last handover (2026-12-24T04:51:58Z by protocol-author):
  G1 round 8 answered in protocol v1.6.3 (sha256 7cb59764...); env_spec unchanged at 1.3.5 (7293afbc...). Response docs/review_responses/G1-round8-protocol.md. D-0170 (supersedes D-0168 in the wording 'never from data' only): one evaluator at dev checkpoint k (C_run and x_train up to k, the normaliser at k), the same in both cross-check implementations; rarely-varied inputs disclosed and covered by clip_input_days (a clip required where the normaliser divides by an estimated spread), reported with the untrained share and beside C2.1; a structural scale listed per field. Minors: S8 check, seed labels, the scope of the term widened, outputs-in-C wording, env_spec 6 and 8 cited, register row, 13.
  NEXT: The lead names this commit with both full hashes and sends the diff b63b727..this commit to the board as round 9. Briefs: T3.4 (checkpoint evaluator for both implementations, listed scales, clip_input_days, required clip, tests) and T2.8 (runner field).
  RISKS: Requiring a clip where the normaliser divides by an estimated spread constrains attempt 0 slightly. The clip-input count measures the artefact's frequency, not its size.
Reviews not yet passed:
  task:T2.3b prof-or: revise (docs/reviews/task-T2.3b__prof-or__r1.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r9.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r9.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r8.md)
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
