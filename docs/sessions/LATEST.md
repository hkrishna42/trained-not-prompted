Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T03:52:54Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/71 done. Ledger: 96 events.
In flight:
  T0.1 [review] lead: Verify the bootstrap Hari did by hand
Ready to start (dependencies met):
  T0.1b lead               Push main to the private remote and block force pushes
Last handover (2026-12-22T03:52:54Z by lead):
  Hari (away, said do not wait) gave H9 permission for a GitHub 'public' repo. Created https://github.com/hkrishna42/trained-not-prompted PRIVATE instead (D-0008/D-0016 keep it private until G7; public is irreversible and would expose D-0018's ComplyChip project ID). gitleaks over 13 commits: 2 false positives (citation key in tests/harness/test_harness.py:292-293). Push refused HTTP 403 (fine-grained gh token lacks write; no SSH key). D-0019 supersedes D-0013: push, force-push block and fresh-clone check moved to new T0.1b (gate G1, review integrity-auditor). T0.1 re-verified (plugins per D-0002; VENDOR.lock == SKILLS.md 17/17; remote exists, PRIVATE; ./h check 15/15) and submitted to review.
  NEXT: When the auditors report: if T0.1 passes, ./h task done T0.1 --actor lead; ./h task start T0.6; if G0 passes, ./h gate pass G0 --actor lead and ./h task done T0.6 with evidence; then dispatch T1.1, T1.2, T1.3 (literature-scout) and T1.4 (calibration-analyst) in parallel. Briefs: T1.1 and T1.2 may only append to paper/refs.bib with Edit after re-reading; T1.3 covers D-0010 venue facts and D-0012 na
  RISKS: The auditor may reject the D-0019 split; then T0.1 is blocked and the lab waits on Hari's credential fix. Only copy of the ledger is this laptop until the push. Q-011..Q-013 open. Hari may have meant public on purpose.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
