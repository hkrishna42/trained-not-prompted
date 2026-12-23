Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T00:58:37Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 8/74 done. Ledger: 172 events.
Ready to start (dependencies met):
  T1.1 literature-scout   Verify every seed source
  T1.2 literature-scout   Novelty and positioning search
  T1.3 literature-scout   Venue, policy and naming memo
  T1.4 calibration-analyst Data licence memo for M5 and the fallbacks
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T00:00:34Z by lead):
  G0 r2: revise (docs/reviews/gate-G0__integrity-auditor__r2.md). Blocking: the lead's notes seq 141, 145, 150, 151 counted late deliveries of ! commands as extra hari signings. The ledger has four, seq 136-139. Corrected by a lead correction note, an addendum and the seq-145 answer note; item 9 of G0-round1.md is corrected. Commitment: statements about hari events quote seq numbers. Major (unlisted agent types have no write scope): D-0023 restricts the lead to named lab agents for writing work; Q-019 (blocks T0.8) asks Hari for the guard change (a) or acceptance (b). Minors: make test-harness-pinned added to the Makefile; task T0.9 (python field, owner hari, gate G1); the inert approvals scri
  NEXT: When run-operator returns: check the run record (not dirty, 67004da or later), add the run ID to G0-round2.md, commit and push, then SendMessage the same G0 auditor for round 3 with docs/review_responses/G0-round2.md. Record Hari's chat answer to the r2 question 2 (where he typed the four commands) verbatim in a note before sending. On pass: ./h gate pass G0 --actor lead, ./h task done T0.6 with -
  RISKS: Q-019 is open; the auditor may want Hari's answer before passing. The Q-018 control rests on transcripts any process of Hari's user can write (T0.8).
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
