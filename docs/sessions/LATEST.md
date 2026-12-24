Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:59:32Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 813 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3b [in_progress] test-engineer: Tests for what the spec added after T2.2: D-0148 readings, the dispersion floor and shock bound, the practice summary
Ready to start (dependencies met):
  T2.7 sim-engineer       Text and tool wrapper for language-model agents
  T2.8 baseline-engineer  Reference policies and the sanity ladder
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
Last handover (2026-12-24T03:55:22Z by literature-scout):
  G1 r5 m4 source check under T1.8 (lead-owned, not started by me). Opened arXiv 2612.10154v1 (abs, HTML, PDF) and recorded what its practising author saw between practice runs: scores (final balance) and its own program output, dozens of batches on fixed seeds 101-110, best-mean candidate frozen, barred from simulator source and config. Paper silent on demand, lost sales and true parameters in program output; bench source at 08c5a42 shows the sales report prints daily and per-product sales and the previous day demand multipliers incl. location volume. Refs seq 796, 798-801; note seq 803; memo docs/H3_practice_feedback_comparison.md at commit 671fd91. ./h check all PASS.
  NEXT: Lead: forward the memo to protocol-author or the paper drafter for the H3 replication paragraph, and to prof-advisor for m4. related_work.md RQ2 entry can point to the memo when next revised.
  RISKS: Bench commit 08c5a42 is not confirmed to be the one Shen ran (version string matches 3.0.0). Only get_sales_report and the demand code were audited, not the other 21 tool replies. gym-invmgmt lead times come from the repo (pushed after paper v1), not from paper text; Fig. 3a not read.
Reviews not yet passed:
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r6.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r6.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r6.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r5.md)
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
