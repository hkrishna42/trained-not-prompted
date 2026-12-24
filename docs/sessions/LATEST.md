Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T05:20:59Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/84 done. Ledger: 915 events.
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
  T2.3d test-engineer      Test that S8's constrained regime shows pricing_regime = 1 in every observation
Last handover (2026-12-24T05:20:58Z by lead):
  G1 round 10: all five filed revise. The integrity-auditor's points are Hari's items; the lead answered its question 4 (one named commit, no edit or merge while a report is open, the package notes non-pair changes). protocol-author is making one decisive clip-count change for round 11: S7 frozen-arm reference, descriptive wording, clipped not occurred, a bound on every clip checked at T3.6, the S8 causes and reruns, plus the order_clips definition. T2.3b: runs from main match the expected outcome. prof-or r2 and r3 asked who checks the summary's counts. The lead's D-0173 conflicted with the merged tests, so D-0177 supersedes it: Recorder prints the counts as given, and T4.5's runner produces 
  NEXT: When protocol-author returns, name the new commit as under review in docs/review_packages/G1.md (noting non-pair changes in the range) and run round 11 with all five. When prof-or passes T2.3b round 4, test-engineer closes it, then dispatch T2.3c and T2.7 (sim-engineer) and T2.3a and T2.3d (test-engineer), with D-0171, D-0177 and the 15 summary test IDs in T2.7's brief.
  RISKS: The lead wrote D-0173 without reading the tests it bound: read the pinned tests before any decision that constrains code. The clip count has drawn three rounds; if round 11 does not close it, take it to prof-advisor as chair. Hari's signatures are the critical path.
Reviews not yet passed:
  task:T2.3b prof-or: revise (docs/reviews/task-T2.3b__prof-or__r3.md)
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r10.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r10.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r10.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r10.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r10.md)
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
