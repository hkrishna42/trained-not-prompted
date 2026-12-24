Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-24T21:41:37Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 30/93 done. Ledger: 1827 events.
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
Last handover (2026-12-24T21:41:36Z by rl-engineer):
  T5.1 round 2 now also answers the lead's review of d07945e: branch t5.1-r2 at 49b174c. A ledger note recorded the expected outcome and a rule before the rerun. slice_bias now compares horizons divisor-free, with 90% bootstrap intervals over seeds (R-20261224-212457-1f5a54, at dbbf97c, clean). Raw 14-day slices are biased; tail_naive at 14 and 28 days is not distinguishable from 180 days; the rule reopened S1 at 14 days. D-0233 supersedes D-0229: S1 is 5 SKUs and 14 days, S2 10 SKUs and 28 days, and the reward is divided by acting-day naive revenue. tail_rule's round-2 'over-correction' was a divisor artefact, and the memo says so. The all-invalid check moved to slice_bias at the design horiz
  NEXT: Lead: resolve the C4 FAIL (T3.4's R-20261224-203022-bdb987), merge t5.1-r2 (experiments/sft and docs only), run ./h task done T5.1, and ask prof-rl for round 2. T5.3 re-applies the 14-day rule on real train-world instances before any training spend.
  RISKS: The 14-against-28-day evidence is one synthetic store and 10 seeds. The intervals are wide (about +-20%), so the test can miss a moderate bias. On 3-day slices an all-invalid reply beats naive even with lambda 0.1. That horizon is not used, but it shows f is a tie-breaker, not a guarantee. The remai
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r12.md)
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r1.md)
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
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C4-runs: R-20261224-203022-bdb987/stdout.log changed after the run
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
