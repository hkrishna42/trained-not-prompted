Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T05:36:13Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 21/84 done. Ledger: 941 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [in_progress] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3c [review] sim-engineer: storegym enforces D-0157 and passes T2.3b's simulator tests
  T2.3d [in_progress] test-engineer: Test that S8's constrained regime shows pricing_regime = 1 in every observation
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
Last handover (2026-12-24T05:36:12Z by lead):
  G1 round 11 on be73a69 (protocol v1.6.5 sha256 1ba0b880, env_spec 1.3.6 sha256 b37e95c0): prof-advisor, prof-rl, prof-or and prof-stats pass. integrity-auditor revise only on Hari's signed items (B1: T0.7, T0.8 D-0106 note, T0.9; M2: D-0079, D-0072). It will pass once those verify under C15 with the documents still byte-identical to be73a69. Do not edit the protocol or spec before the signature; reviewers' minors wait for the first amendment after the freeze. T2.3c submitted on branch d19d7a7 (K_MIN 0.01 and the 1 - 2**-53 clip), in review by test-engineer. T2.7 and T2.3d are building. Notes: Q_max load check before G2; breaks_t23b retarget in T2.3a; dispersion floor in the paper's limitatio
  NEXT: Wait for Hari's signing batch. When his events land (quote seq), start and close T0.7 as lead with the plugin list as evidence, request integrity-auditor reviews of T0.8 and T0.9, give Hari the task done commands after they pass, send the integrity-auditor back for its G1 pass, then give Hari the G1 note and gate pass commands, then freeze (T1.9: ./h freeze add protocol over both documents at be73
  RISKS: Hari's signatures are the only thing blocking G1. Any document edit now voids five passes. Q-012 and Q-026 provenance gaps become blocking at G2 for cited runs.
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
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
