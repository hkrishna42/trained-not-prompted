Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T03:59:07Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 5/72 done. Ledger: 112 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Integrity-auditor r1 says revise. Waiting on Hari's signed answer to Q-014 (confirm D-0020: public o
  T0.1b [in_progress] lead: Push main to the private remote and block force pushes
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
Last handover (2026-12-22T03:59:07Z by lead):
  Reviews round 1: T0.1 revise (docs/reviews/task-T0.1__integrity-auditor__r1.md), G0 revise (docs/reviews/gate-G0__integrity-auditor__r1.md). run-operator's fresh-clone make check from the GitHub URL exited 0 at 654612b (two run-operator notes; uv cache was local; ./h ran on python3 3.9.10). Hari's own terminal output showed he ran git push -u origin main (6c98c95); recorded in a lead note. Filed Q-014 (confirm D-0020, blocks T0.1), Q-015 (push go-ahead, confirm D-0015..D-0019, ComplyChip identifiers; blocks T0.6), Q-016 (harness interpreter 3.9.10 vs pin; run-record python field; blocks T0.6). D-0021 moves Q-011 off T0.1 to new task T0.7 (gate G1). The lead stopped pushing (note) until Q-015
  NEXT: Everything critical waits on Hari: Q-013, Q-014, Q-015, Q-016 (signed, from his terminal). When answered: if Q-015(a) allows, git push; ./h task start T0.1, resubmit with commit, SendMessage the same T0.1 auditor (or dispatch integrity-auditor with docs/review_responses/T0.1-round1.md); submit T0.1b with a package; then G0 round 2 with docs/review_responses/G0-round1.md; on pass, gate pass G0, clo
  RISKS: Lab fully blocked on Hari. Public history already holds Hari's email and ComplyChip identifiers. Local main is ahead of origin (no push until Q-015).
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
