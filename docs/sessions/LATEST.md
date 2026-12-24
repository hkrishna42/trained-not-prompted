Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-24T22:47:57Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 32/93 done. Ledger: 1860 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T3.4 [in_progress] rl-engineer: PPO in one auditable file
  T5.1 [review] rl-engineer: Design memo for small-model RL fine-tuning
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T0.9 [review] hari: Decide what the run record's python field records
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T4.2 llm-engineer       The prompted agent
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-24T22:47:56Z by lead):
  T4.1a and T4.1b are done: test-engineer passed both (docs/reviews/task-T4.1a__test-engineer__r1.md, task-T4.1b__test-engineer__r1.md) and their owners closed them. The lead's eighth code review found four faults in T2.8's runner (two must-fix), each reproduced in a scratch merge; the author aa8318a14254cf38b is fixing them and merging main into its branch. T3.3's author (a2c08ccf11af5b1d1) filed D-0235 for longer lead times and started scratch run R-20261224-224725-5e4eaf to check it. T5.1's author (a06076afda7e4325f) filed D-0236 to D-0238 answering round 2. No code landed on main since 79c8a08.
  NEXT: Run ./h brief, then read the reports of T3.3, T5.1 and T2.8 as they come in. First merge due is T3.3: check its diff against D-0235 and that src and both frozen documents are unchanged, merge, then have run-operator (adaa0aa8cdb462ef1) make the two cited runs in docs/review_responses/T3.3-expected.md. After those: t34-deps (04f3acf) and T3.4 (31ce6c3) together, then T3.4's cited runs. T5.1 goes ba
  RISKS: Three T3.3 scratch runs are still going (213052-936292, 221856-602a22, 224725-5e4eaf), so their folders are uncommitted on purpose; commit each only once it has ended. Follow-ups the owners accepted, not started: before T4.3's first live call, llm-engineer refuses a non-JSON param when the client is
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r12.md)
  task:T0.9 integrity-auditor: revise (docs/reviews/task-T0.9__integrity-auditor__r1.md)
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r2.md)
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
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
