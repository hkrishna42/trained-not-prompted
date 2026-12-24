Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:50:31Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 19/81 done. Ledger: 792 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.3 [review] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:46:44Z by protocol-author):
  G1 round 5 answered in protocol v1.6.0 (sha256 3579f6de...) and env_spec 1.3.4 (sha256 e59efdb3...), response docs/review_responses/G1-round5-protocol.md. Decisions D-0152 (PPO holds inputs constant in training at their training value; T2.6 lists them; 11.2 and 8.6), D-0153 (H4 lead-time direction confirmatory with its lean stated; L20's other side; bite check at +4), D-0154 (H2 prior tilted by 1-day lead times; no world with a booked lead time above 1 day), D-0155 (assumed-range label wording; supersedes D-0120 and D-0125 in wording only, ledger note), D-0156 (9.7 profit reach; H3 second candidate reason; SKU-label count; playbook read at freeze), D-0157 (dispersion floor k_min = 0.01; zero
  NEXT: Item 4 (prof-advisor M2) is pending. stats-analyst commits analysis/margin_band_estimate.py from the response file's appendix and runs it under ./h run exec --kind dev. protocol-author then records the P30 decision citing that run, under T1.8, before T1.9. The lead sends the change set to the board as round 6 and names the commit.
  RISKS: k_min = 0.01 is a computational judgement and may bind; T2.4 counts it, with Hari above 5%. Whether longer shelf lives and S9's case-pack variant fall under D-0152 depends on PPO's input layout (T3.4). gym-invmgmt and DeepStock lead times were not read. What Shen's practising agent saw is not record
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r5.md)
  gate:G1 prof-rl: revise (docs/reviews/gate-G1__prof-rl__r5.md)
  gate:G1 prof-advisor: revise (docs/reviews/gate-G1__prof-advisor__r5.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r5.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
