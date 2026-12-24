Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-24T23:12:10Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 32/93 done. Ledger: 1878 events.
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
Last handover (2026-12-24T23:07:22Z by baseline-engineer):
  T2.8's runner fixed after the lead's code review (D-0240, superseding D-0164's arm interface), on branch worktree-agent-aa8318a14254cf38b at 6720312 (fea7eda plus main merged at 3dfc5e1). (1) each episode is written (trajectory, then its line, flushed) before the next; result.json only at the end; (2) protocol 5.1 v1.6.5's fields read from the protocol's table in the test; clip_input_days, clip_input_days_by_field and order_qmax_setdowns null for non-trained and non-LM arms; ppo's four counts via T3.4's experiments.ppo.train.input_counts on (T, N, d) days with act.checkpoint and act.train_seed; reference_report and hindsight_bound kept, bound asserted not below hindsight's played profit; (3)
  NEXT: Lead merges the branch into main (no rebase); run-operator reruns from main: ./h run exec --actor run-operator --arm t2.8-tests --kind smoke --task T2.8 -- env UV_NO_EDITABLE=1 uv run --locked pytest -q tests experiments/tests --ignore=tests/harness. rl-engineer builds experiments/arms/ppo.py to D-0240's interface (act.checkpoint, act.train_seed). protocol-author adds reference_report and hindsigh
  RISKS: The runner imports experiments.ppo.train for ppo and ppo-ref, which is not on main until T3.4 merges; until then those arms cannot run (no arm file exists either). The static check does not read modules outside experiments/ or code built at run time. Exclusive create refuses a rerun into the same ru
Reviews not yet passed:
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r2.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r12.md)
  task:T0.9 integrity-auditor: revise (docs/reviews/task-T0.9__integrity-auditor__r1.md)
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
  Q-032 Harness faults from the lead's whole-repo audit of 2026-12-24 (main at dfd590d). Each was reproduced on a throwaway copy with its own ledger; these are scratch 
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C13-tripwires: 5 to triage (./h scan), first: experiments/tests/test_evaluate.py:153
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
