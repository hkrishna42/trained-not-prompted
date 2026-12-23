Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:39:25Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 329 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:39:25Z by protocol-author):
  T1.5: docs/RESEARCH_PROTOCOL.md v1 written (uncommitted, for the lead; sha256 c96febf9...). No unfinished markers. Reconciled with docs/env_spec.md under the lead's D-0043: env_spec owns mechanics, observation, validity and clipping; the protocol owns levels, splits, seeds, metrics, budgets and analysis. Decisions D-0037 to D-0042, and D-0044 superseding D-0042. Submitted for prof-stats and prof-rl review. ./h check 15 PASS.
  NEXT: Lead: commit docs/RESEARCH_PROTOCOL.md by name; write the T1.5 review package (known weaknesses in the protocol-author report); dispatch prof-stats and prof-rl separately; take protocol sec. 16.2 S1-S6 to sim-engineer (pipeline 12 bins for lead time +4; ages beyond 21 for shelf-life divisor 1/2; drop the levels from env_spec 15.4). At T1.7: primary hypothesis H1 vs H2, adopting RQ2's narrower ques
  RISKS: The freeze-order rule (10.1) can delay tier-1 until the LLM arms are frozen. E's 8-hour bound is untested against real throughput. The spread rule may truncate many elasticity draws if T2.4's intervals are wide. The H1 subset is small even at 24 pairs. The section 3 rules are M5-specific if Q-020 mo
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
