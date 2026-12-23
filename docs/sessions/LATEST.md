Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T00:59:23Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 8/74 done. Ledger: 174 events.
In flight:
  T1.1 [in_progress] literature-scout: Verify every seed source
Ready to start (dependencies met):
  T1.2 literature-scout   Novelty and positioning search
  T1.3 literature-scout   Venue, policy and naming memo
  T1.4 calibration-analyst Data licence memo for M5 and the fallbacks
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T00:59:23Z by lead):
  G0 passed: integrity-auditor r3 pass (docs/reviews/gate-G0__integrity-auditor__r3.md), reproduced from a fresh clone at 292d11a (make check, make test-harness-pinned, check --deep, scan --all). ./h gate pass G0 done; T0.6 closed with --commit. Q-019 stays a major, open: the auditor will not pass T0.8 or G1 without Hari's signed answer. Phase 1 dispatched in parallel, all named lab agents (D-0023): T1.1 literature-scout (verify the seed, ref add), T1.2 literature-scout (novelty table and verdicts in docs/related_work.md), T1.3 literature-scout (docs/venue_memo.md, no reviewer), T1.4 calibration-analyst (docs/data_licence_memo.md, terms only, no downloads, ends in a question blocking T2.1). Ea
  NEXT: As each agent returns: read its DOUBTS, open its file, check ./h task show for its evidence, commit its file with git add <file> plus the ledger and renders. Then request its review: T1.1 and T1.4 integrity-auditor, T1.2 prof-advisor; T1.3 has none. Dispatch each reviewer separately with the task ID and the file. T1.5 and T1.6 open after T1.2; T1.7 after both. Before G1: Hari answers Q-011, Q-019;
  RISKS: Four agents share one checkout and the ledger (the ledger is lock-safe, git is not: agents told not to commit). Sources behind login walls (Kaggle M5 terms) may block T1.4 in part. T1.2 may find the research questions already done; that is a finding, not a failure.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
