Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T09:45:04Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 28/91 done. Ledger: 1241 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T3.4 [in_progress] rl-engineer: PPO in one auditable file
  T4.1 [in_progress] llm-engineer: One logged client for every model provider
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T5.1 rl-engineer        Design memo for small-model RL fine-tuning
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-24T09:45:03Z by lead):
  T4.1 test-engineer r1 revise: the budget stop can be disabled by NaN or non-positive inputs; the mock gate trusts a missing attribute; 10 of 35 breaks survive; concurrent clients; retry category; params allowlist. Reopened; llm-engineer (agent ac77be404d7cc844c) is on a test-first fix round. T5.1's memo was merged at 1960bc9; prof-rl r1 revise (B1: TRL rollout_func biased ratios; B2: short-slice overstock reward). Reopened; rl-engineer (agent a06076afda7e4325f) is on round 2. T3.4 (PPO) was dispatched to a fresh rl-engineer (agent a73dded850820e108) under D-0205: no checkpoint kept until Q-028, file at experiments/ppo/, and torch and SB3 to be pinned by sim-engineer on request. T3.3 (baselin
  NEXT: When any of T3.3, T3.4, T4.1 round 2 or T5.1 round 2 reports: read DOUBTS, merge one branch at a time after checking src and the G1 documents, have run-operator make the cited runs from main, then dispatch the named reviewers. When T3.4 names its torch and SB3 versions, brief sim-engineer to add them to pyproject and uv.lock (D-0003, exact pins) on a branch before T3.4's cited runs.
  RISKS: G1 waits on Hari's signatures. Q-027 to Q-030; D-0196 and D-0204 need Hari. experiments/llm_client.py is on main with known review findings, but nothing uses it yet.
Reviews not yet passed:
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r1.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  task:T4.1 test-engineer: revise (docs/reviews/task-T4.1__test-engineer__r1.md)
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
  Q-029 Harness finding (yours to fix; not urgent before T4.7). C4's check that an official llm- run has logged API calls (tools/harness.py line 1066, not r.get('api_ca
  Q-030 Q-030 Reviewers cannot rerun the work they review (not urgent; a gap in the board's independence). In four reviews today the guard refused a board member's atte
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
