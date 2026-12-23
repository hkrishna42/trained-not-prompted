Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:33:34Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 325 events.
In flight:
  T1.5 [in_progress] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:25:43Z by sim-engineer):
  T1.6: docs/env_spec.md written and submitted for prof-or review (task_submit recorded; awaiting review). Spec only, no code, no data. 40 parameters labelled: DATA 12 with M5 file/field and FreshRetailNet-50K equivalent, CITED 0, ASSUMPTION 28 with default and range. Decisions D-0031 (accounting reward, leftover stock at cost, horizon hidden), D-0032 (book vs true values; shifts move true values from the prehistory on), D-0033 (no cash floor, pending T1.5/prof-or), D-0034 (LLM fallback: order 0, keep price; pending T1.5), D-0035 (independent SKUs), D-0036 (labels fixed at G1, values at G2). New ref dingdong2025freshretailnet. Verified: ./h check 15 PASS, ./h scan clean, label counts by regex.
  NEXT: Lead: commit docs/env_spec.md and docs/decisions/D-0031..D-0036 by name, write the review package, dispatch prof-or. Reconcile with T1.5 when it returns: fallback (D-0034), cash floor (D-0033), shift-family wording and train-world spread (ledger note).
  RISKS: No operating parameter is cited; all margins, holding, fees, packs, shelf lives and lead times are assumptions until T2.5. Unit-cost shift is hidden by keeping cash out of the observation, which is less realistic than the other families. Under the FreshRetailNet-50K fallback five DATA parameters hav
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
