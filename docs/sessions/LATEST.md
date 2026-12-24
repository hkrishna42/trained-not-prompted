Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T03:13:12Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 18/81 done. Ledger: 703 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.3 [in_progress] sim-engineer: Build the store simulator to pass those tests
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T03:13:12Z by protocol-author):
  Pre-G1-round-5 items under T1.8 (not started; lead-owned). (1) Protocol 9.7's end-of-episode summary is now defined (D-0149): env_spec 1.3.3 section 14.2 lists its fields (store revenue, cogs, writeoff_cost, holding_cost, order_fees, profit; per SKU units_sold, units_written_off, soldout_share, price_multiplier, profit; 9.4's counts), all means per day at book values computed by the wrapper from the episode's observations, info and actions only, with no reward, record, privileged channel, true value, demand, score, day count, date or identity. Protocol v1.5.9 9.7 says only llm-A-practice's reflection call reads it, once after each practice episode, never at evaluation; practice views stay tr
  NEXT: Lead: include the v1.5.9 and 1.3.3 delta in the G1 round-5 board review (prof-rl for H3 and 9.7; prof-or for env_spec 14.2). After the pass, brief test-engineer to add the five summary tests to tests/sim/test_text_wrapper.py before T2.7 builds the summary.
  RISKS: The clause 'episode e is played with playbook e-1' goes slightly beyond the lead's ask; the lead may strike it, but it must then be settled before T4.5. The day count is hidden from the summary only; dates reveal it to every arm anyway (4.7). The whole-day fallback and notes-truncation counts come f
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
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
