Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-24T20:21:52Z | session S-0445 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 29/93 done. Ledger: 1738 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.3 [in_progress] baseline-engineer: Reference bounds for normalising scores
  T3.4 [in_progress] rl-engineer: PPO in one auditable file
  T5.1 [in_progress] rl-engineer: Design memo for small-model RL fine-tuning
  T0.7 [review] lead: Settle plugin drift (Q-011)
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T0.9 [review] hari: Decide what the run record's python field records
  T4.1a [in_progress] llm-engineer: Client: book nothing without a key, and price reasoning tokens in the table cost
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T4.2 llm-engineer       The prompted agent
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
  T4.1b sim-engineer       make test and bare pytest collect experiments/tests
Last handover (2026-12-24T20:21:51Z by lead):
  T4.1 passed test-engineer r2 (1efc1f0); llm-engineer has been told to run task done once more to close it. A code review Hari asked for (not a board review) found two money-booking bugs in experiments/llm_client.py at 72a7c3d: a start with no API key books the reserve, and the table cost ignores a dearer reasoning price. Both were seen in scratch checks only. Hari chose to have all five findings fixed: T4.1a (llm-engineer, branch t41a) and T4.1b (sim-engineer, branch t41b, make test collects experiments/tests). The lead's cap rule for T4.2 at seq 1244 was corrected: less the caps of runs in flight. G1: Hari's four signed items are in, T0.8 r2 is pass, and the protocol and env_spec are unchan
  NEXT: Check docs/reviews for the integrity-auditor's T0.7, T0.9 and G1 reports (agent a02509a894fe32a39). If all pass: ./h task done T0.7 --actor lead, then send Hari the message headed Final G1 signatures with task done T0.8, task done T0.9, the note G1 signs commit be73a69, and gate pass G1. If any is revise, tell Hari what was found first.
  RISKS: Still running in worktrees: T3.3, T3.4, T5.1 round 2, T4.1a, T4.1b. Run folders R-20261224-201406-647579 and R-20261224-201834-6002ef had no ended time and are uncommitted on purpose; commit each only when ./h run show gives one, never with git add -A. T4.1a must be merged before T4.3's first live c
Reviews not yet passed:
  task:T5.1 prof-rl: revise (docs/reviews/task-T5.1__prof-rl__r1.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r11.md)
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
Budget: api $0/$600, gpu $0/$150
INTEGRITY FAILURES (fix before anything else):
  C4-runs: results/R-20261224-202152-85bc3f is not a registered run
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
