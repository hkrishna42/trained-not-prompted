Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T06:06:08Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 22/85 done. Ledger: 1010 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [review] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3c [review] sim-engineer: storegym enforces D-0157 and passes T2.3b's simulator tests
  T2.7a [in_progress] test-engineer: Tests for the language-model wrapper's reply parser, fallback, rules text and token count (env_spec 14.2, D-0179, D-0180)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
Last handover (2026-12-24T06:03:06Z by lead):
  T2.3d closed (prof-or r1 pass; cited runs in a ledger note). T2.3c merged at 3d2c44f. Its cited runs from main: A R-20261224-054953-a90a55 56 passed, B R-20261224-055015-f67f2d failed on a mid-run venv flip to an editable install (D-0182 infrastructure failure, control: every uv command in main uses --no-editable), B rerun R-20261224-055755-d98cb7 305 passed at 248bffb with the same code trees, C R-20261224-055131-252b80 305 passed. The lead reopened T2.3c, sim-engineer resubmitted, and test-engineer is on round 2. T2.7 at 034db7c (env_spec edit reverted) is in review by test-engineer. G1: four professors pass be73a69, and the integrity-auditor waits only on Hari's signatures. Hari's batch h
  NEXT: When test-engineer passes T2.3c round 2, sim-engineer runs task done T2.3c. When T2.7's review lands, merge if it passes, after checking that git diff be73a69 HEAD on both G1 documents stays empty, then have run-operator make T2.7's cited runs from main (test_text_wrapper.py, text_tokens). Then dispatch T2.3a and T2.7a to test-engineer, with the notes on Q_max, the breaks_t23b retarget and the reg
  RISKS: A hidden macOS duplicate .pth in .venv points at src (harmless while hidden). Concurrent agents running uv in main can flip the install. Hari's signatures are the only G1 blocker.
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
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
