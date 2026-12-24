Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T04:13:56Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 824 events.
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
Last handover (2026-12-24T04:13:56Z by protocol-author):
  G1 round 6 answered in protocol v1.6.1 (sha256 65fae542...) and env_spec 1.3.5 (sha256 7293afbc...), response docs/review_responses/G1-round6-protocol.md. D-0159 supersedes D-0152: the held set C is structural (inputs env_spec's rules fix in every unshifted, unvaried world, after attempt 0's fixed feature map and before any normaliser), the same for every seed, a no-op at nominal by construction. Inputs one run's training left constant (C_run) are counted (untrained_input_days), not held. A held-input day at nominal is a bug with a fixed remedy, and the freeze check is two-sided. D-0160 supersedes D-0158: the 13.5 margin tails are unsigned, and P30 stays. D-0161: H4 counts given with and wit
  NEXT: The lead names this commit in the G1 package with both full hashes, and sends v1.6.1 and 1.3.5 to the board as round 7. Briefs: T3.4 (hold, C_run, counts, tests, layout record), T2.8 (runner fields), T2.6 (list as rule-fixed), T3.6 (two-sided check).
  RISKS: C at the G1 values assumes the registered shared per-SKU layout; a kept tuning attempt that changes the layout changes C by rule. untrained_input_days could be large at nominal for a lean policy, and is reported, not prevented. The margin sentence's direction is now explicitly unknown.
Reviews not yet passed:
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r6.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r6.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r6.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r6.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r6.md)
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
