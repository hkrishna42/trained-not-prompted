Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T02:45:49Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 12/74 done. Ledger: 341 events.
In flight:
  T1.5 [review] protocol-author: Finish the research protocol
  T1.6 [review] sim-engineer: Write the environment specification
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T02:40:33Z by lead):
  T1.5 returned: docs/RESEARCH_PROTOCOL.md (1,204 lines, no TBD or placeholders), D-0037..D-0042 and D-0044 (D-0042 and D-0044 need Hari: the language-model arms). H1 is primary (PPO vs each prompted model); H3 keeps RQ2 as worded, marked answered, with the narrower question as secondary set S2. RQ3 has 28 graded levels and 5 outcome categories with fixed sentences. Section 13 covers reporting if PPO loses. Committed 63211df; review package docs/review_packages/T1.5.md; prof-stats and prof-rl dispatched separately. The protocol's requests to the spec (section 16.2, S1-S6) were forwarded to sim-engineer, who is fixing T1.6 after prof-or r1 revise. Lead note: T3.6 needs T3.3 as a dependency (enf
  NEXT: When prof-stats and prof-rl file, read both before answering, then send the combined findings to protocol-author (resume) with a response file. When sim-engineer returns T1.6, commit by name and send the same prof-or back. When T1.5 and T1.6 both pass, run T1.7 office hours with prof-advisor (agenda: RQ2 wording, H1 vs H2 as primary, the title Q-021, what to cut first). Push only through scratchpa
  RISKS: The protocol and the spec must converge, and further rounds are likely. H1 primary with at most 24 test pairs is weakly powered. Q-020 may force an amendment to protocol section 3.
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
