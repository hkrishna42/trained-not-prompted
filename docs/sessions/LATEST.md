Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-21T22:22:55Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/70 done. Ledger: 81 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Acceptance needs a private git remote; none exists. Hari accepted the H9 default (Q-009 answered, D-
Ready to start (dependencies met):
  none
Last handover (2026-12-21T22:14:47Z by lead):
  Hari accepted the PLAN.md section 9 defaults for H1-H10 in chat (2026-12-21) and deferred the git remote. Recorded as D-0005..D-0014 (task T0.5, needs-hari), each naming the sub-choice the default leaves open and when it is needed. ./h check 15/15 PASS. Q-001..Q-010 are still open in the ledger because ./h question answer accepts only --actor hari; T0.5 stays in progress until Hari answers them from his own terminal. T0.1 still blocked on the remote (Q-009/D-0013).
  NEXT: (1) When Hari's signed answers to Q-001..Q-010 are in the ledger, close T0.5: ./h task done T0.5 --actor lead --evidence citing D-0005..D-0014 and the answer events. (2) When the remote is pushed, follow the previous handover: restart T0.1, run-operator reruns the fresh-clone make check from the remote URL, integrity-auditor reviews T0.1, then G0 (T0.6), then T1.1-T1.4 in parallel. (3) Carry the o
  RISKS: Open sub-choices due later: H5 employer-policy check and affiliation before G1; H2 providers and keys before T4.3; H10 store before T3.4; H4 licence before G7. Q-011..Q-013 unchanged; Q-013 likely at G0.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
