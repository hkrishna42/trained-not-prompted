Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T05:55:27Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 22/85 done. Ledger: 991 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [review] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3c [review] sim-engineer: storegym enforces D-0157 and passes T2.3b's simulator tests
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3a test-engineer      Break storegym on purpose: the spec's mutation check (section 16 item 19)
  T2.7a test-engineer      Tests for the language-model wrapper's reply parser, fallback, rules text and token count (env_spec 14.2, D-0179, D-0180)
Last handover (2026-12-24T05:53:46Z by lead):
  T2.3d passed (prof-or r1) on runs from main R-20261224-054238-88be96 and R-20261224-054245-c43a76; test-engineer is closing it with a ledger note naming the runs. T2.3c merged at 3d2c44f after test-engineer r1 pass (src 35fb7b19, G1 documents still byte-identical to be73a69). Run-operator is making its three cited runs from main; expected counts 56, 305, 305 were fixed in a lead note first. T2.7 submitted at 034db7c with the env_spec edit reverted, and is in review by test-engineer. New task T2.7a covers parser, rules and token tests. G1: four professors pass be73a69, and the integrity-auditor waits only on Hari's signed items. Hari's signing batch has not reached the ledger (last hari event
  NEXT: When T2.3c's runs land, check them against the lead note (56, 305, 305), reopen T2.3c, have sim-engineer resubmit citing them, then test-engineer confirms in round 2. When T2.7's review passes, merge after checking that git diff be73a69 HEAD on both documents stays empty, then cite runs from main. Then dispatch T2.3a (mutation, retarget breaks_t23b, Q_max load check, regime label and rule test) an
  RISKS: Hari's signatures are the only G1 blocker. Never merge anything that touches the two G1 documents before the signature. Q-012 and Q-026 provenance gaps become blocking at G2.
Reviews not yet passed:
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
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
