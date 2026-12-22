Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T22:51:33Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/72 done. Ledger: 127 events.
In flight:
  T0.1 [review] lead: Verify the bootstrap Hari did by hand
  T0.1b [in_progress] lead: Push main to the private remote and block force pushes
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
Last handover (2026-12-22T22:51:33Z by lead):
  Hari ran docs/review_responses/hari-approvals-2026-12-22.sh in his own terminal: edits applied, guard probes passed, harness tests 26/26 and 1/1 on 3.9.10 and on 3.12.13, kit re-approved, his bypass note, and signed answers to Q-013..Q-016. Committed as 086fe21 and pushed (gitleaks clean). ./h now runs on uv Python 3.12.13; hooks stay on system python3. Live probe: the lead's Write to src/ is refused by the new lead scope (note). T0.1 re-verified at 086fe21 (plugins as D-0002, lock 17 = 17 identical, PUBLIC per Q-014, check 15/15), resubmitted, review requested, pushed at 1b2c9ad. Response updates: docs/review_responses/T0.1-round1.md and G0-round1.md (2026-12-22 sections). In flight: run-op
  NEXT: When run-operator returns: check the run folder; add the run ID to G0-round1.md item 3; confirm the run record's python field says 3.12.13; write docs/review_packages/T0.1b.md; ./h task done T0.1b with evidence; ./h review request --task T0.1b. When the T0.1 r2 verdict arrives: if pass, ./h task done T0.1 again to close it, then request G0 round 2 and dispatch integrity-auditor with docs/review_pa
  RISKS: make test-harness and the hooks still run on whatever python3 is first on PATH (disclosed in G0-round1.md). Bash writes are not scope-checked. The answer text was drafted by the lead, though signed by Hari. T0.1's record shows commit null again (tree was dirty at submission); the evidence names 086f
Reviews not yet passed:
  task:T0.1 integrity-auditor: revise (docs/reviews/task-T0.1__integrity-auditor__r1.md)
  gate:G0 integrity-auditor: revise (docs/reviews/gate-G0__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
