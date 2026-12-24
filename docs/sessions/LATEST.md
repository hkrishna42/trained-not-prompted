Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T01:23:32Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/80 done. Ledger: 628 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [in_progress] test-engineer: Write the simulator tests first, from the spec
  T2.5 [review] calibration-analyst: Source the operating parameters
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T1.10 [review] protocol-author: Answer prof-or's T2.5 review in the spec and protocol before the freeze
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T01:21:18Z by calibration-analyst):
  T2.5 round 2. The parameter file is brought to env_spec 1.2 and protocol v1.5.6 (2b2f130): P42 by class, the P37 rank rule, P38 at 1 day with range 1 to 7, P22 and P34 names, and every 15.3 transfer_study quoting protocol 13.1. The check script now also checks numbers against the spec text (m1), bears_on_value (m2) and the 13.1 quotes, and reads spec and protocol from git at the declared commit. Mutations in scratch were each caught. Registered run R-20261224-011840-417595: 14 DATA, 1 CITED, 33 ASSUMPTION, 0 problems. Three Walmart annual-report refs verified. D-0123 closes the gross-profit search (D-0122) and leaves the bounds unchanged. D-0124 relabels P38 CITED. Memo and docs/review_respo
  NEXT: prof-or re-reviews T2.5 against docs/review_responses/T2.5-round2.md. If the T1.10 re-review changes env_spec past 1.2, revise the file's spec block and rerun the param-file-check. T2.5a after T2.3 and T2.4.
  RISKS: P38 CITED rests on European DC-supplied sources and the round-1 reads (PDFs not re-opened in round 2). The Walmart rate is consolidated, and its cost-of-sales note was not read. The Walmart figures were read through a web-fetch extraction, cross-checked across three reports and the income-statement 
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
  task:T2.5 prof-or: revise (docs/reviews/task-T2.5__prof-or__r1.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  task:T1.10 prof-or: revise (docs/reviews/task-T1.10__prof-or__r2.md)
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
