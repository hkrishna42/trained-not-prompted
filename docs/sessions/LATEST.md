Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:04:52Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 305 events.
In flight:
  T1.5 [in_progress] protocol-author: Finish the research protocol
Ready to start (dependencies met):
  T1.6 sim-engineer       Write the environment specification
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:04:52Z by lead):
  Phase 1: T1.1, T1.2, T1.3 and T1.4 are done. T1.2 passed prof-advisor r2: RQ1 partly done, RQ2 done as worded (arXiv 2612.10154), RQ3 partly done after the OR-venue search (Besbes-Zeevi line), RQ4 partly done; deployed trained inventory policies (DeepStock, ORPR, Structure-Informed DRL) are covered. Q-022 asks Hari to open ReStock and Brandimarte-Gioia (both behind bot checks) before T1.7. T1.5 (protocol-author) and T1.6 (sim-engineer) are dispatched in parallel. T1.5: fix the RQ3 shift range in advance; no break-even and a reverse crossing as reportable outcomes; RQ2 kept as worded and marked answered; the protocol holds for M5 or a fallback. T1.6: a spec only; every parameter labelled data
  NEXT: When T1.5 returns, commit docs/RESEARCH_PROTOCOL.md (and configs/protocol/) by name, write a review package, and dispatch prof-stats and prof-rl separately. When T1.6 returns, commit docs/env_spec.md by name, write a package, and dispatch prof-or. Then T1.7 office hours with prof-advisor (lead), with RQ2's rewording and the title (Q-021) on the agenda. Push only through scratchpad pushcheck.sh.
  RISKS: Open for Hari before G1: Q-011, Q-019, Q-020 (M5 rights), Q-021 (title), Q-022 (two papers). T1.5 and T1.6 may disagree on metrics or the shift range; reconcile at review. Policy-as-code (RQ2) novelty is gone as worded.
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
