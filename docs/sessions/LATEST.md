Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:34:05Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 326 events.
In flight:
  T1.5 [in_progress] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:34:05Z by lead):
  T1.6 r1 by prof-or is revise (docs/reviews/task-T1.6__prof-or__r1.md). B1: the spec and the protocol contradict each other (observation of shifted values, clipping vs invalid actions, shift levels). B2: margins and elasticities are inconsistent (the best price is often the top of the price grid). B3: lost-sale penalty, disposal cost and terminal stock value are not labelled. Plus ten majors on realism. Lead decision D-0043: the env spec owns mechanics, the protocol owns the experiment, and each cites the other. Both sim-engineer (fixing T1.6) and protocol-author (still on T1.5, with D-0037..D-0042 filed and uncommitted) are told. Committed aca304f.
  NEXT: When protocol-author returns T1.5: commit docs/RESEARCH_PROTOCOL.md and D-0037..D-0042 by name, write a package, and dispatch prof-stats and prof-rl separately. Pass sim-engineer's list of points where the protocol must change to protocol-author. When sim-engineer returns T1.6, commit by name and send the same prof-or back. Then T1.7 office hours. Push only through scratchpad pushcheck.sh.
  RISKS: The spec and the protocol may need several rounds to converge. Every operating cost is still assumed (T2.5). The open questions for Hari are unchanged.
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
