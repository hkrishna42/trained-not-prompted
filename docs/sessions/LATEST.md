Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:55:44Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 346 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:50:54Z by lead):
  T1.6 round-1 fixes are in and committed (a996a8a). B1: the spec cites the protocol's levels. B2: Lerner unit cost (D-0045), so list price is the best static price at the point estimate. B3: lost-sale, disposal and terminal costs are labelled parameters. The ten majors are fixed or answered. The spec now has 46 parameters: 13 data, 33 assumptions. Decisions D-0045..D-0051 (D-0046 supersedes D-0031). The same prof-or is back for round 2. The spec's eleven required protocol changes (P1-P11) went to protocol-author. P1 is binding under D-0043: shelf life is mostly hidden at day 0, so the day-0-visible group is 3 family-directions, not 5. protocol-author is revising T1.5 against both round-1 revi
  NEXT: When prof-or files T1.6 r2: on pass, have sim-engineer close it; on revise, send it the findings. When protocol-author returns T1.5, commit by name and send the same prof-stats and prof-rl back. When both pass, run T1.7. Push only through scratchpad pushcheck.sh.
  RISKS: The Lerner rule may clip many SKUs, turning elasticity into an assumption. Every operating parameter is uncited until T2.5.
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r2.md)
  task:T1.5 prof-rl: revise (docs/reviews/task-T1.5__prof-rl__r1.md)
  task:T1.5 prof-stats: revise (docs/reviews/task-T1.5__prof-stats__r1.md)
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
