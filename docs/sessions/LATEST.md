Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:46:28Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 342 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:46:28Z by lead):
  T1.5 r1: both reviewers say revise. prof-stats B1: the seed-within-world bootstrap undercovers at 1 or 2 seeds per world (language-model subset). prof-stats B2: A_0 is defined two ways (H4 vs C2.1). prof-rl B1: the flatness rule's signed difference passes a collapsing seed. prof-rl B2: no fresh arm per test episode, so state can carry over. Plus majors, including H1 budget parity (30 vs 8 attempts). Both reports went to protocol-author (resumed), with docs/review_responses/T1.5-round1.md to write. The H1-vs-H2-primary question is held for T1.7. sim-engineer is still revising T1.6 (D-0045..D-0051 filed, uncommitted). Committed 17272dc.
  NEXT: When protocol-author returns, commit docs/RESEARCH_PROTOCOL.md, the response and new decisions by name, then send the same prof-stats and prof-rl back (SendMessage each). When sim-engineer returns, commit docs/env_spec.md, the response and D-0045..D-0051 by name, then send the same prof-or back. Then T1.7. Push only through scratchpad pushcheck.sh.
  RISKS: Several rounds are likely before the protocol and the spec converge. B1's coverage figures are analytic. H1 power is low.
Reviews not yet passed:
  task:T1.6 prof-or: revise (docs/reviews/task-T1.6__prof-or__r1.md)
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
