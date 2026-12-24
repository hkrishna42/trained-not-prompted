Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T04:27:34Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 20/83 done. Ledger: 851 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3b [in_progress] test-engineer: Tests for what the spec added after T2.2: D-0148 readings, the dispersion floor and shock bound, the practice summary
Ready to start (dependencies met):
  T2.7 sim-engineer       Text and tool wrapper for language-model agents
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
Last handover (2026-12-24T04:27:33Z by baseline-engineer):
  T2.8 blocked on T2.6 (train worlds). Built on branch worktree-agent-aa8318a14254cf38b at a2e8883 (main merged at deb8de8 for protocol v1.6.1): experiments/evaluate.py (one process per episode, arm view, static check, privileged handle only to the three reference arms, protocol 5.1 fields with 14.3's identities asserted, held/untrained input days for ppo and ppo-ref and null otherwise, counts-only result.json, npz trajectories in official runs), arms experiments/arms/random.py, naive.py, basestock.py, ladder analysis experiments/ladder.py, own tests in experiments/tests (guard keeps tests/ for test-engineer). Decisions D-0164 (runner), D-0165 (5.1 readings, D9), D-0166 (arms and ladder criter
  NEXT: Lead merges the branch into main (no rebase); run-operator reruns from main: ./h run exec --actor run-operator --arm t2.8-tests --kind smoke --task T2.8 -- env UV_NO_EDITABLE=1 uv run --locked pytest -q tests experiments/tests --ignore=tests/harness. test-engineer reviews, and adopts experiments/tests into tests/ or the make test target. When T2.6's train worlds exist: for each arm in random naive
  RISKS: The base-stock rung lacks an outdating adjustment, so it can lose to naive on very short lives (seen at 1-2 days on synthetic worlds); on T2.6 worlds a failing world is investigated as D-0166 says, and the cause may be the rung. episodes.jsonl always carries per-episode profit (protocol 5.1), so a p
Reviews not yet passed:
  task:T0.8 integrity-auditor: revise (docs/reviews/task-T0.8__integrity-auditor__r1.md)
  gate:G1 prof-or: revise (docs/reviews/gate-G1__prof-or__r7.md)
  gate:G1 prof-stats: revise (docs/reviews/gate-G1__prof-stats__r7.md)
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r6.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
