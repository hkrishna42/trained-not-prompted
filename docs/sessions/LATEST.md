Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T04:50:13Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 871 events.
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
Last handover (2026-12-24T04:49:14Z by test-engineer):
  T2.3b: failing-first tests written on branch worktree-agent-a81192ba37ed861b7 (tests fdc694b, response e3a616d). New: tests/sim/test_loader.py, test_interface.py, test_shock_tail.py (D-0148 readings 4-7, item 25; gate T2.3c), 15 summary cases in test_text_wrapper.py (14.2's five checks; gate T2.7), break driver tests/sim/breaks_t23b.py. Verified in scratch only: 6 of 56 simulator cases fail on today's storegym, 32 of 32 breaks caught, a D-0157-fixed copy plus a scratch Recorder passes all 326 tests/sim cases. Decision D-0169.
  NEXT: Lead merges the branch; run-operator makes runs 1-3 from main exactly as docs/review_responses/T2.3b-fail-first.md states, then prof-or reviews; rerun ./h task done T2.3b after the pass.
  RISKS: D-0169 pins storegym.text.Recorder and the summary text form for T2.7; the shock tests depend on D-0148 (2)'s default_rng draw (checked, fails loudly); the k_min test's 60 s timeout depends on the machine; item 15's parameter-file k floor waits for T2.4's format.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r8.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r8.md)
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
