Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T01:33:24Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 16/80 done. Ledger: 641 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [in_progress] test-engineer: Write the simulator tests first, from the spec
  T2.5 [review] calibration-analyst: Source the operating parameters
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T01:33:23Z by protocol-author):
  T1.10 closed on prof-or's r3 pass (evidence names 7227984). Follow-up minors before the freeze: env_spec 1.3.1 (sha256 74ce1aa6...) and protocol v1.5.8 (sha256 35874cd9...) from 1.3 and v1.5.7 at 7227984. D-0129: 8.2's ranges are closed (five labels sit on an end). D-0130: env_spec section 0, a CITED value's kept range is an assumption, printed as assumed in every generated table. m-j: ledger note and protocol text say D-0125 supersedes D-0120 only in the per-endpoint reading. P38's row and label untouched (D-0124 under review). Response docs/review_responses/T1.10-round3.md. ./h check 16 PASS; scan clean.
  NEXT: G1 board reviews the T1.10 change set. calibration-analyst marks P38's range as assumed (D-0116) in the T2.5 file and repoints its spec sha to 1.3.1. If prof-or rejects D-0124, protocol-author reverts the P38 rows by a superseding decision.
  RISKS: P38's CITED label in env_spec still depends on D-0124's review.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
  task:T2.5 prof-or: revise (docs/reviews/task-T2.5__prof-or__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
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
