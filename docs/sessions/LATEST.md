Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T09:43:39Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 28/91 done. Ledger: 1239 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T3.4 [in_progress] rl-engineer: PPO in one auditable file
  T4.1 [in_progress] llm-engineer: One logged client for every model provider
  T5.1 [review] rl-engineer: Design memo for small-model RL fine-tuning
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-24T09:31:11Z by rl-engineer):
  T5.1 design memo written and committed: docs/T5.1_finetune_design.md, branch worktree-agent-a06076afda7e4325f at a569a94, with scripts experiments/sft/{obs_budget,grpo,memo_tables}.py. Decisions D-0196 (Qwen3-4B-Instruct-2507, Apache-2.0, needs Hari for adapter publication), D-0197 (TRL 1.20.0 rollout_func with num_generations = G x T), D-0198 (reward NS - f) and D-0204 (budget plan and 10 USD pilot cap, needs Hari). Verified by registered smoke runs on CPU in a scratch venv outside the repo: R-20261224-082525-a376c5 (tokens), R-20261224-083200-edebb8 (tiny model, 5 checks pass) and R-20261224-085055-b69a66 (Qwen3-0.6B, 5 checks pass). R-20261224-083507-4d8f94 failed when I stopped it during
  NEXT: Lead: merge the branch (experiments/sft/ and docs/ only). Ask prof-rl for the T5.1 review. Route memo section 11.1, env_spec 14.5's train=True list missing sft-small training, to sim-engineer and protocol-author. Decide the owner of the GPU environment lock (11.2). File Hari's questions for D-0196 (adapter publication) and D-0204 (pilot cap).
  RISKS: Throughput and cost are estimates that rest on 30% compute and 60% bandwidth utilisation, which T5.2 must measure. Token counts come from the synthetic timing world. The 4B model's parse rate is unmeasured: the 0.6B parsed 0.062 of replies, and an all-invalid group gives no GRPO signal. The reward n
Reviews not yet passed:
  task:T4.1 test-engineer: revise (docs/reviews/task-T4.1__test-engineer__r1.md)
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r11.md)
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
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
