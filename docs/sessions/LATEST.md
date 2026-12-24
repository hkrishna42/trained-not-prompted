Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-24T21:26:23Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 30/93 done. Ledger: 1819 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T3.4 [in_progress] rl-engineer: PPO in one auditable file
  T5.1 [in_progress] rl-engineer: Design memo for small-model RL fine-tuning
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T0.9 [review] hari: Decide what the run record's python field records
  T4.1a [in_progress] llm-engineer: Client: book nothing without a key, and price reasoning tokens in the table cost
  T4.1b [in_progress] sim-engineer: make test and bare pytest collect experiments/tests
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T4.2 llm-engineer       The prompted agent
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-24T21:21:41Z by llm-engineer):
  T4.1a's three runs from main at 6a3c602 compared with docs/review_responses/T4.1a-expected.md, in docs/review_responses/T4.1a-runs.md (branch t41a, 3ca6d1b). Read from ./h run show and the run folders: R-20261224-211332-df1b12 153 passed; R-20261224-211349-ff6c45 MOCK, every field as expected and equal to R-20261224-195822-15f125 but ts, latency_s and run_id; R-20261224-211401-8421c5 94 breaks, 93 caught, errors [], only the expected survivor, the 18 new breaks all caught, the 76 old verdicts unchanged. Differences: durations (faster than expected), the run commit two first-parent commits after the merge with identical pinned hashes, and T4.1b's pyproject testpaths change, which no command u
  NEXT: Wait for the lead's word that C4 is clear (Hari, R-20261224-203022-bdb987), then ./h task done T4.1a --actor llm-engineer --commit a1105cc with this comparison as evidence; test-engineer reviews.
  RISKS: ./h check fails C4 on rl-engineer's T3.4 run, not this task's; only Hari can clear it. The in-place reading of internal_reasoning waits on T4.3's reported usage.cost.
Reviews not yet passed:
  task:T0.9 integrity-auditor: revise (docs/reviews/task-T0.9__integrity-auditor__r1.md)
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r12.md)
Waiting on Hari:
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
  Q-028 Q-028 Go-ahead for the research bucket before T3.4 (D-0018, your words in chat on 2026-12-21: created before T3.4, named after the T1.3 naming check, with your 
  Q-029 Harness finding (yours to fix; not urgent before T4.7). C4's check that an official llm- run has logged API calls (tools/harness.py line 1066, not r.get('api_ca
  Q-030 Q-030 Reviewers cannot rerun the work they review (not urgent; a gap in the board's independence). In four reviews today the guard refused a board member's atte
  Q-031 Q-031 C4 fails on one stopped run, and only you can clear it. R-20261224-203022-bdb987 (T3.4's PPO comparison, kind dev, exit -15, no result.json) was stopped a
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C4-runs: R-20261224-203022-bdb987/stdout.log changed after the run
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
