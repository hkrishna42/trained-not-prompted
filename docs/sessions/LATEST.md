Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T02:08:30Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 17/81 done. Ledger: 675 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.2 [review] test-engineer: Write the simulator tests first, from the spec
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T02:07:34Z by protocol-author):
  env_spec 1.3.1 -> 1.3.2 (sha256 99f5e3f3...31e3e1); protocol unchanged at v1.5.8. Settled prof-or T2.2 r1 questions 1, 2, 5 and T2.3 plan D2, D3, D4, D6, D7, D12, D13 under T1.8: ArmView(env, *, train=False) returns None as the reward unless train=True on a train or small world (D-0134); new obs field day_of_year (D-0135); exact keys of privileged('model') (D-0136); generalised inverse CDF, shocks row W+d is day d, applied price, hindsight computes demand by the written map (D-0137); half-cent-up integer rounding and the rounded revenue ceiling (D-0138); grid fixed at P06, loader refuses others (D-0139); static-check internals list (D-0141); o_T is the morning of day T (D-0142); fixed event 
  NEXT: test-engineer implements the tests listed per item in docs/review_responses/T2.2-spec-round1.md, including the D-0136 key mapping that changes D-0140's MODEL_KEYS (holding_rate -> holding_cost per SKU; log_base + demand_scale -> log_mean_at_list; add W; exact set). Then prof-or re-reviews T2.2 against env_spec 1.3.2.
  RISKS: Protocol 9.7's 'wrapper's end-of-episode summary' is defined nowhere and may carry profit to the practice arm; not settled here. Event names with E=3 leads may mislead the LLM unless T2.7's rules text says what a mark means. None as the eval reward breaks vectorised evaluation wrappers by design.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  task:T2.2 prof-or: revise (docs/reviews/task-T2.2__prof-or__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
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
