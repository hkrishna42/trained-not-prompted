Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T05:34:39Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/77 done. Ledger: 521 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T05:34:39Z by lead):
  Protocol v1.5.2 committed at 9189e88 (D-0098: reorder point fix B4; S13 forgone static-price gain; attribution reworded). sim-engineer's re-check (seq 520): B4 consistent. But S13 has no defined route, and a pre-existing spec defect: in the hurdle NB candidate, P(0) does not move with price, so list is not the static optimum for slow movers (33-79% above list on assumed values), contradicting spec 5.2 and protocol 4.10. Also H*'s capacity-clip rate goes unreported, and soldout_hist at zero stock is ambiguous. Dispatched: sim-engineer (drop the hurdle, preferred; the S13 record in 14.3; the soldout clause), protocol-author (v1.5.3: S13 route, candidate count, clip-rate quantity; waits for the
  NEXT: When sim-engineer returns, pass its decision ID and count to protocol-author. When both are in, commit by name, then sim-engineer does a final cross-check on one commit. Update the G1 package (round 4: both diffs, from 2d8b7f2 for the protocol and from 9d48d23 for the spec). Send round 4 to all five. Push only through scratchpad pushcheck.sh.
  RISKS: Each check has found something real; the hurdle defect would have biased the pricing results. Keep edits to exactly these items.
Reviews not yet passed:
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r3.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r3.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
