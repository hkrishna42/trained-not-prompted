Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T03:16:35Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 370 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T03:13:03Z by lead):
  T1.5 r2: prof-rl revise, no blocking (shift worlds unsealed by C14; the end-game rule must cover all window end dates). prof-stats revise with N-B1: the method-level claim's two-test rule does not hold 0.025, and the title rule rests on the narrow claim. Fix by (a) one test with both variance components, checked on null data in a later registered run, or (b) wording every H1 and H2 sentence as 'these trained policies'. Majors N-M1..N-M4. Both reports plus the spec's Q3, Q6, Q7, Q8, Q9 went to protocol-author for v1.2. T1.6 round-2 fixes committed at 4d08e27: B4 fixed with SKU elasticity sources (data, edge, wrong sign; P27 assumption) and truncated draws without redraws; N1 and N2 answered; 
  NEXT: When prof-or files T1.6 r3: on pass, have sim-engineer close it; on revise, send the findings. When protocol-author returns v1.2, commit by name and send the same prof-stats and prof-rl back. If shift-world sealing needs a harness change, file a question for Hari. When T1.5 and T1.6 both pass, run T1.7 (agenda: H1 vs H2 primary, RQ2 wording, the title Q-021 including the method-level claim, what t
  RISKS: The spec and the protocol keep revising each other; reconcile on the committed versions before G1. sim-engineer expects the more-than-50%-at-the-edge trigger to fire, which would send Hari a question on assumed elasticity before G2.
Reviews not yet passed:
  task:T1.5 prof-rl: revise (docs/reviews/task-T1.5__prof-rl__r2.md)
  task:T1.5 prof-stats: revise (docs/reviews/task-T1.5__prof-stats__r2.md)
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r3.md)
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
