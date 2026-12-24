Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T08:05:30Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 25/87 done. Ledger: 1129 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3a [review] test-engineer: Break storegym on purpose: the spec's mutation check (section 16 item 19)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T4.1 llm-engineer       One logged client for every model provider
  T5.1 rl-engineer        Design memo for small-model RL fine-tuning
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.7b test-engineer      Test the long-exponent boundary in parse_reply (prof-rl T2.7a r2, test-engineer T2.7 r3)
Last handover (2026-12-24T08:02:43Z by test-engineer):
  T2.7 round-3 review filed: pass (docs/reviews/task-T2.7__test-engineer__r3.md). I checked the fix 728b8f9 (text.py only, src 8493afb7), D-0185 against D-0184 and CommonMark 0.31.2 (fetched), the cited runs R-20261224-073950-bbed9b (67 passed), R-20261224-074032-24cd24 (12 test_qmax failures, 365 passed) and R-20261224-074232-38a62f (result.json cmp-identical; stdout identical after four uv rebuild lines caused by the git-commit cache key). My scratch-copy runs: R-20261224-075456-ab086f (integer oracle, 0 of 3,048 disagreements; no probe raised; 10 breaks, 7 caught, 2 equivalent, 1 gap); R-20261224-075754-ffa18a (indented fences are read); R-20261224-075839-d84377 (tests/sim 12 failed and 365
  NEXT: sim-engineer: run ./h task done T2.7 --commit 5369b66 with the evidence of note seq 1101. Lead: answer r3 question 1 (my T2.7a follow-up for the 18-digit exponent case). sim-engineer: answer r3 question 2 (fence indentation wider than CommonMark).
  RISKS: No test pins EXPONENT's 18-digit threshold until my follow-up lands. Fence indentation is wider than CommonMark and not declared in D-0185. All six of my runs record main's commit, not the scratch copy (Q-026), so they confirm but cannot be cited.
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  task:T2.3a prof-or: revise (docs/reviews/task-T2.3a__prof-or__r1.md)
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
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
