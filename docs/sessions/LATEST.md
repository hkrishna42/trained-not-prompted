Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-21T22:23:43Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/70 done. Ledger: 82 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Acceptance needs a private git remote; none exists. Hari accepted the H9 default (Q-009 answered, D-
Ready to start (dependencies met):
  none
Last handover (2026-12-21T22:23:43Z by lead):
  Hari answered Q-001..Q-010 from his own terminal, signed --actor hari (ledger seq 69-78), each accepting the default and pointing at D-0005..D-0014. T0.5 closed with that evidence (no reviewer on T0.5). T0.1 re-blocked with a reason that no longer leans on Q-009: it needs a private remote (host, push main, no force pushes), per D-0013. ./h check 15/15 PASS; ./h task ready is empty. Commit 578d426.
  NEXT: Wait for Hari to push main to a private remote. Then: ./h task start T0.1 --actor lead; confirm git remote -v; dispatch run-operator to rerun the fresh-clone make check from the remote URL (promised in docs/review_responses/T0.3-round1.md); write docs/review_packages/T0.1.md, request integrity-auditor's review, close T0.1; then T0.6/G0; then T1.1-T1.4 in parallel, briefing T1.3 to verify venue fac
  RISKS: Open sub-choices from the defaults: H5 employer-policy check and affiliation before G1 (D-0009); H2 providers and keys before T4.3 (D-0006); H10 store and account before T3.4 (D-0014); H4 licence before G7 (D-0008). Q-011 (plugin drift), Q-012 (code_paths before T3.7) and Q-013 (lead write scope, by
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
