Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T03:55:37Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/71 done. Ledger: 100 events.
In flight:
  T0.1 [review] lead: Verify the bootstrap Hari did by hand
  T0.1b [in_progress] lead: Push main to the private remote and block force pushes
Ready to start (dependencies met):
  none
Last handover (2026-12-22T03:55:37Z by lead):
  Hari made the GitHub repo public and pushed main (ls-remote main = 6c98c95). D-0020 records it (supersedes D-0019; overrides private-until-G7 of D-0008/D-0016). Checked: vendored skills all MIT with licence files present; data/raw and .env ignored; commit-author email is real (now public); D-0018's ComplyChip identifiers now public. Ruleset 30185323 blocks force push and deletion of main, no bypass. T0.1b started; run-operator dispatched for the fresh-clone make check from the GitHub URL. Review packages T0.1 and G0 have update sections; both running integrity-auditors were told.
  NEXT: Wait for three background agents: run-operator (T0.1b fresh clone), integrity-auditor on T0.1, integrity-auditor on G0. Then: T0.1b to review (package docs/review_packages/T0.1b.md, integrity-auditor); on T0.1 pass, ./h task done T0.1; start T0.6; on G0 pass, ./h gate pass G0 and close T0.6; dispatch T1.1-T1.4 in parallel (briefs as in the previous handover). From now on every commit is public.
  RISKS: Hari's email and ComplyChip identifiers are published; only Hari can rewrite history. Auditors may reject T0.1 because the remote is public, not private. Q-011..Q-013 open.
Reviews not yet passed:
  task:T0.1 integrity-auditor: revise (docs/reviews/task-T0.1__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
