Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T23:59:18Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 7/74 done. Ledger: 161 events.
Ready to start (dependencies met):
  T0.6 lead               Request the G0 review and pass the gate
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-22T23:52:31Z by lead):
  T0.1b passed integrity-auditor r1 (docs/reviews/task-T0.1b__integrity-auditor__r1.md) and is closed, commit 9ba1bfa pinned. Evidence: ruleset 30185323; registered fresh-clone runs R-20261222-225055-3e4886 (inherited the main .venv) and R-20261222-234634-ab3ed6 (clean environment, exit 0); the auditor reproduced make check in its own clone. Hari's Q-017 fix and Q-018 (c) answers are signed; Q-018 has three identical answers and Q-017 and its kit approval two each, all noted as duplicates. T0.8 (hari signatures via a passphrase-protected SSH key, owner hari, gate G1) added. Commitment: from G1 on, every gate package re-reads ruleset 30185323. G0 round 2 is with an integrity-auditor (background
  NEXT: When the G0 r2 verdict arrives: if pass, ./h gate pass G0 --actor lead, close T0.6 with --commit, then dispatch T1.1, T1.2, T1.3 (literature-scout) and T1.4 (calibration-analyst) in parallel, with briefs per lab-dispatch (T1.1/T1.2 append to paper/refs.bib only with Edit after re-reading; T1.3 covers D-0010 venue facts and D-0012 names; T1.4 follows D-0007 and lab-calibration; no code in data/deri
  RISKS: G0 r2 may still object to the hooks and make test-harness running on unpinned system python3, to the guard's quoted bash -c limit, or to the signature gap that Hari accepted (Q-018). T0.8 is real harness work only Hari can approve, due before G1.
Reviews not yet passed:
  gate:G0 integrity-auditor: revise (docs/reviews/gate-G0__integrity-auditor__r2.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
