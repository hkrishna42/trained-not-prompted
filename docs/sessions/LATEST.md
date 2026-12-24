Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T08:11:59Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 25/87 done. Ledger: 1136 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T5.1 [in_progress] rl-engineer: Design memo for small-model RL fine-tuning
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3a [review] test-engineer: Break storegym on purpose: the spec's mutation check (section 16 item 19)
  T2.7b [in_progress] test-engineer: Test the long-exponent boundary in parse_reply (prof-rl T2.7a r2, test-engineer T2.7 r3)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T4.1 llm-engineer       One logged client for every model provider
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T08:06:46Z by lead):
  T2.7 closed at 5369b66 (test-engineer r3 pass). D-0190 (sim-engineer) states that the wide fence indentation is intended and corrects the exponent trigger to Decimal's limits. T2.7a closed (prof-rl r2). T2.7b (exponent boundary test, test-engineer worktree) dispatched. T2.3a round 2 (L = 1 same-day-delivery break, test_qmax strict xfail under D-0188) is still running in test-engineer's worktree. T2.3e (P07 refusal) waits on the post-freeze amendment. Waiting on Hari: Q-027 (iCloud-synced repository) and the G1 signing batch (last hari event seq 701).
  NEXT: When T2.3a round 2 returns, merge its test-only branch under D-0171 after checking src and the G1 documents, have run-operator restore the venv (uv sync --locked --no-editable) and run tests/sim and breaks_t23a.py from main, reopen T2.3a for resubmission, then prof-or round 2. When T2.7b returns, the same route with prof-rl. Build work beyond this waits on G1, the freeze, and T2.4.
  RISKS: Several expected outcomes depend on merge order; merge one branch at a time and rerun against its fixed outcome. Hari's signatures are the only G1 blocker.
Reviews not yet passed:
  task:T2.3a prof-or: revise (docs/reviews/task-T2.3a__prof-or__r1.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r11.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
  Q-028 Q-028 Go-ahead for the research bucket before T3.4 (D-0018, your words in chat on 2026-12-21: created before T3.4, named after the T1.3 naming check, with your 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
