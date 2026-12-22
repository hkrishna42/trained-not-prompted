Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T13:23:16Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/72 done. Ledger: 114 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Integrity-auditor r1 says revise. Waiting on Hari's signed answer to Q-014 (confirm D-0020: public o
  T0.1b [in_progress] lead: Push main to the private remote and block force pushes
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
Last handover (2026-12-22T13:23:16Z by lead):
  Hari approved Q-013..Q-016 in chat (verbatim in a lead note: 'Let the auditor know I approve them all'); unsigned. On that approval of Q-015(a) the lead resumed pushing: 885e02b pushed after gitleaks on the unpushed range (1 commit, no leaks). Found that hguard.py applies write scopes by agent_type, which the main session lacks, so Q-013's proposed lead scope alone would not bind it. Prepared docs/review_responses/hari-approvals-2026-12-22.sh for Hari: edits h (uv Python 3.12.13), policy.json (lead scope), hguard.py (main session is the lead outside maintenance mode), START_HERE.md (requirement line); checks before signing (guard probes, make test-harness, tests under 3.12.13); then kit appr
  NEXT: Hari runs the script (his terminal, or ! in the session). Then: ./h brief to confirm the answers; git diff to confirm the four edits; commit and push. Dispatch run-operator: registered smoke run of a fresh clone from the GitHub URL plus make check at that commit (T0.1b evidence; also shows the pinned ./h from a clean clone). Write docs/review_packages/T0.1b.md. Add the signed answers to docs/revie
  RISKS: Answers are drafted by the lead in Hari's voice; he may change them. Q-015(c) asserts Hari's authority over ComplyChip identifiers. After the edit the main session's Write/Edit is limited to docs/, PLAN.md, README.md, Makefile, .python-version; Bash writes are not scope-checked (by design). Hooks re
Reviews not yet passed:
  gate:G0 integrity-auditor: revise (docs/reviews/gate-G0__integrity-auditor__r1.md)
  task:T0.1 integrity-auditor: revise (docs/reviews/task-T0.1__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
  Q-014 Q-014 Please confirm D-0020 in your own name (it blocks T0.1, so G0 and Phase 1). The integrity-auditor's T0.1 review (docs/reviews/task-T0.1__integrity-auditor
  Q-015 Q-015 Publishing and the chat decisions (G0 review r1, question 3; blocks G0). The repository is public, so every git push publishes. (a) May the lead push lab 
  Q-016 Q-016 Harness interpreter (G0 review r1, blocking finding 3 and question 2; blocks G0). ./h runs 'exec python3 tools/harness.py', which on this machine is Pytho
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
