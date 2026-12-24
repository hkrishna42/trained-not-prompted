Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T06:12:48Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 23/85 done. Ledger: 1018 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [review] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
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
Last handover (2026-12-24T06:10:45Z by test-engineer):
  T2.3c r2 review filed: pass (docs/reviews/task-T2.3c__test-engineer__r2.md). Verified read-only: runs A R-20261224-054953-a90a55 (56), C R-20261224-055131-252b80 (305, deep) at 3d2c44f and D R-20261224-055755-d98cb7 (305) at 248bffb all carry src 35fb7b19 with T2.2/T2.3b test blobs unchanged from 925b78b; counts match lead note seq 970 written before the runs; uv cache builds at 05:49:53Z, 05:50:15Z and 05:57:55Z are byte-identical to 3d2c44f:src/storegym, and C reused one of them; run B's 42 failures are all child-process storegym import errors, and the cache shows an editable build of main's src at 05:50:30Z (D-0182's flip). ./h check all PASS.
  NEXT: Lead: mark T2.3c done. Two minors to record or answer: a ledger note that D-0182's rerun ran at 248bffb, not 3d2c44f, with equal code trees; and the submission's 'only docs and the ledger differ' also omits harness/status.html and results/. Questions for the lead: who ran uv editable in the main checkout at 05:50:30Z; whether to ask Hari for a guard rule on --no-editable; whether the repo on an iC
  RISKS: The actor behind the 05:50:30Z editable build is unknown, and D-0182's control lives only in briefs, so a flip can recur. The repo sits on an iCloud-synced Desktop, which may explain the hidden .pth flags (D-0147) and the 'trained_not_prompted 2.pth' copy.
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
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
