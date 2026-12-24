Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:36:51Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 19/81 done. Ledger: 774 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.3 [review] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:36:51Z by lead):
  T2.1 passed (integrity-auditor r1): M5 downloaded on Hari's Kaggle account (token saved by Hari, never read), six files registered at seq 741 to 746, cited shape run R-20261224-032557-f56186 51 of 51, no sales or price value read (D-0151). calibration-analyst is closing T2.1 and fixing ruff in scripts/check_param_file.py. Makefile data target filled in. G1 round 5: prof-or pass, prof-stats, prof-advisor, prof-rl (blocking) and integrity-auditor revise. protocol-author is answering (G1-round5-protocol.md), and its margin-band script (prof-advisor M2) goes to stats-analyst as analysis/margin_band_estimate.py. integrity-auditor M6 explained in a ledger note. Hari's choices on Q-011, T0.9, D-007
  NEXT: When protocol-author returns: dispatch stats-analyst to write and run analysis/margin_band_estimate.py from the appendix of docs/review_responses/G1-round5-protocol.md, from main. Add a round-5 section to docs/review_packages/G1.md naming the commit Hari signs. Get a clean ./h check, then send all five board members back for round 6. When test-engineer's T2.3 verdict lands, merge if it passes (set
  RISKS: prof-rl's blocking finding (constant pipeline input) may need a design change. Q-026 worktree commit bug. Hari's batch of signatures is outstanding. G1 also waits on Q-021 to Q-026, models and venue.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r5.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r5.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r5.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r5.md)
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
