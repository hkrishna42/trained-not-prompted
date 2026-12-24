Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:35:44Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 18/81 done. Ledger: 767 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 [review] calibration-analyst: Acquire M5 and register every file
  T2.3 [review] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:27:03Z by calibration-analyst):
  T2.1 submitted for integrity-auditor review. M5 Accuracy was downloaded from Kaggle with Hari's account by kaggle==2.2.6 under uvx (D-0150), with the token found by the CLI itself, then extracted with the zip kept. All 6 files are registered public-real with the URL and rules 7.A/7.B verbatim (seq 741-746). The shape check (scripts/check_m5_shape.py at bda1984, run R-20261224-032557-f56186) passes 51 of 51 against figures cited to the guide (sha256 f2650a2d...), the Kaggle data tab, the evaluation tab and Kaggle's API file list (R-20261224-031845-fe4e16). data verify ok, ./h check no FAIL (C5 PASS). D-0151 disclosure note filed: the first shape run's csv.reader split sell_price strings, whic
  NEXT: integrity-auditor reviews T2.1 (./h review submit). After a pass, calibration-analyst reruns ./h task done T2.1 with the same evidence. The lead commits the ledger and results/ for these runs; only the script and test were committed here (c906d56, bda1984). The Makefile 'data' target, which says T2.1 fills it in, is the lead's to write.
  RISKS: No published row count for sell_prices.csv was found: 6841121 is reported, not judged against a source. Transitive dependencies of kaggle 2.2.6 are not locked by uvx (versions in D-0150). The guide figures come from the PDF saved in T1.4, whose hash matches the memo; it was not fetched again today.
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
