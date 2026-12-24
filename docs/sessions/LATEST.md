Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-24T21:11:38Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 30/93 done. Ledger: 1797 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T3.4 [in_progress] rl-engineer: PPO in one auditable file
  T5.1 [in_progress] rl-engineer: Design memo for small-model RL fine-tuning
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T0.9 [review] hari: Decide what the run record's python field records
  T4.1a [in_progress] llm-engineer: Client: book nothing without a key, and price reasoning tokens in the table cost
  T4.1b [blocked] sim-engineer: make test and bare pytest collect experiments/tests -- BLOCKED: The Makefile is in the lead's write scope only (the guard refused sim-engineer's edit), and pyprojec
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T4.2 llm-engineer       The prompted agent
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-24T21:05:19Z by rl-engineer):
  T5.1 round 2 is committed on branch t5.1-r2 (from main 8af5302) at d07945e. It answers prof-rl r1 and the lead's code review in docs/review_responses/T5.1-round1.md, and revises docs/T5.1_finetune_design.md. B1: the sampling mask is passed through a 6-line MaskedGRPOTrainer, keeping the card's sampling (D-0228, supersedes D-0197). B2: 28-day slices with a naive-arm tail that counts day T-1, and a reward scaled by naive revenue, with exact zeros for zero-signal groups and a hindsight tripwire (D-0229, supersedes D-0198). Budget: an output budget of reply + 512 notes tokens, about 1.6 configurations fit, pilot cap 10 USD (D-0230, supersedes D-0204, needs Hari). Registered runs at 3f3c702, all 
  NEXT: Lead: resolve the C4 FAIL from T3.4's R-20261224-203022-bdb987 (not a T5.1 run), then merge t5.1-r2 (experiments/sft and docs only), run ./h task done T5.1, and ask prof-rl for round 2. Route memo section 11.1's three env_spec items (14.5 train=True for sft-small training, 14.6 training slices, 14.5 the naive tail) to the post-freeze amendment list. File Hari's questions for D-0196 (adapter public
  RISKS: Every throughput, memory and cost figure is an estimate resting on 30% compute and 60% bandwidth, with about 1.3 GB of headroom in the rollout phase. The mask path is checked on CPU against HF generate, not vLLM, so T5.2 must confirm vllm_generation returns it. All measurements are on synthetic timi
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r12.md)
  task:T0.9 integrity-auditor: revise (docs/reviews/task-T0.9__integrity-auditor__r1.md)
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r1.md)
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
