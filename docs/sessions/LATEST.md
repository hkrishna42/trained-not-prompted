Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T08:43:41Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 26/90 done. Ledger: 1182 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T4.1 [in_progress] llm-engineer: One logged client for every model provider
  T5.1 [in_progress] rl-engineer: Design memo for small-model RL fine-tuning
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.7b [review] test-engineer: Test the long-exponent boundary in parse_reply (prof-rl T2.7a r2, test-engineer T2.7 r3)
  T2.3f [in_progress] test-engineer: Show a write-off a day early is caught: a hand-computed shelf-life case with day-2 demand (prof-or T2.3a r2 minor)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-24T08:37:26Z by lead):
  T2.3a passed prof-or r2 on runs from main (R-20261224-081040-969ab3: 366 passed, 12 xfailed; R-20261224-081246-3c30b4: 23 of 23 caught); test-engineer is closing it. Tasks T2.6a (generator r break) and T2.6b (P07 refusal count) were added at prof-or's request. T2.7b (exponent boundary and fence tests) was merged at ed2bc9d (src 8493afb7, tests/sim b51269a6); run-operator is making its three runs from main, after moving the iCloud leftovers in .venv to the scratchpad. sim-engineer confirmed D-0191's closing-fence refusal in a note. Lanes C and D are open: T3.3 (baseline-engineer), T4.1 (llm-engineer) and T5.1 (rl-engineer) are building in worktrees. T3.4 is held on Q-028 (the D-0018 bucket go
  NEXT: When run-operator reports T2.7b's runs, commit them (after checking ended), have test-engineer compare them with T2.7b-expected.md and add a note, then send prof-rl to review T2.7b. When T3.3, T4.1 or T5.1 report, check DOUBTS, merge after review evidence, and have run-operator make the cited runs from main.
  RISKS: Hari's signatures (G1), Q-027 and Q-028 are open. Merge one branch at a time and rerun against its fixed outcome.
Reviews not yet passed:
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
  Q-029 Harness finding (yours to fix; not urgent before T4.7). C4's check that an official llm- run has logged API calls (tools/harness.py line 1066, not r.get('api_ca
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
