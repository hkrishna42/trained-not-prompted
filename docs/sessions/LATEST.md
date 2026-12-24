Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T05:15:41Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/84 done. Ledger: 905 events.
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
Last handover (2026-12-24T05:13:24Z by lead):
  G1 round 10 on 2ba498c (protocol v1.6.4 sha256 5c9084db, env_spec 1.3.5): all four professors revise, converging on the clip-count wording. They want the dev reference share named as S7 frozen-arm dev runs pooled and per seed; in-distribution by construction removed or a training-rollout reference added; upper bound on how often a rarely-varied input was clipped, with moves inside the clip not counted; a bound on the clip value checked at T3.6; the S8 check's three causes; and a threshold or descriptive reading for well above. integrity-auditor r10 is running. T2.3b: merged at c621450 under D-0171, runs from main R-20261224-050418-95792a, R-20261224-050448-4b6e06 and R-20261224-050507-7cec84
  NEXT: When integrity-auditor r10 files, send all round-10 findings to protocol-author asking for one decisive fix: a fixed bound on every attempt's clip checked at T3.6, the S7 frozen-arm reference named, descriptive wording with no routine inference, and clipped rather than occurred. Then name the new commit and run round 11. When prof-or passes T2.3b, test-engineer closes it, then dispatch T2.3c and T
  RISKS: The clip count has drawn three rounds; if round 11 does not close it, take it to prof-advisor as chair. Hari's signatures are the critical path. Q-012 and Q-026 still affect run provenance.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r10.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r10.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r10.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r10.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r10.md)
  task:T2.3b prof-or: revise (docs/reviews/task-T2.3b__prof-or__r1.md)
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
