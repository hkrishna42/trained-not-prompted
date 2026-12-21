Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-21T20:45:06Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 2/70 done. Ledger: 47 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Acceptance needs a private git remote; none exists (git remote: 0). Waiting on Hari, Q-009. Other pa
  T0.3 [review] run-operator: Toolchain and one-command checks
  T0.5 [in_progress] lead: Put Hari's open decisions H1 to H10 on the record
  T0.3a [review] sim-engineer: Project packaging: pyproject.toml, uv.lock, ruff config
Ready to start (dependencies met):
  none
Last handover (2026-12-21T20:41:57Z by lead):
  Phase 0 status. Done: T0.4 (vast.ai read-only: account OK, 2 SSH keys, 12 offers 0.11-0.34 USD/h under the 0.6 cap, no secrets in logs; no reviewer), T0.2 (guardrails; integrity-auditor pass r1, reproduced make test-harness from a fresh clone, refusals matched to transcript; closed by lead). In review with test-engineer (agents running): T0.3a packaging (pyproject.toml ==3.12.*, ruff 0.17.8, pytest 9.2.0, uv.lock 8 pkgs; .python-version 3.12.13 written by lead because the guard refused sim-engineer; D-0003) and T0.3 toolchain (run-operator: fresh clone of d1f9011 passes make check; planted lint error and failing test both make it fail). Lead probed the guard live on docs/TASKS.md: refused (l
  NEXT: Read test-engineer's T0.3a and T0.3 verdicts. Expected fix either way: Makefile lint/test should call 'uv run --locked' so make check fails on a stale lock (run-operator's doubt 1; lead owns the Makefile per D-0001). Apply fixes, commit, send the same reviewer back with docs/review_responses/<task>-round1.md, then close T0.3a/T0.3 with ./h task done <id> --actor lead. Then G0 (T0.6) once T0.1 unbl
  RISKS: G0 and all of Phase 1 wait on Hari's remote (Q-009) and Q-013. Ponytail 4.9.0 is unreviewed (Q-011). Session runs with permissions bypassed; hooks and deny rules still fire (T0.2 audit) but Hari has not recorded the choice. No project tests exist yet, so make test passes on pytest exit 5.
Reviews not yet passed:
  task:T0.3 test-engineer: revise (docs/reviews/task-T0.3__test-engineer__r1.md)
  task:T0.3a test-engineer: revise (docs/reviews/task-T0.3a__test-engineer__r1.md)
Waiting on Hari:
  Q-001 H1 Spend caps. policy.json currently holds placeholders, not estimates: model API 600 USD, GPU 150 USD, GPU at most 0.60 USD/hour and 12 hours per machine. Acce
  Q-002 H2 Prompted-arm models. Default: the current flagship from two or three providers, chosen at G1, with exact model IDs frozen at T4.4. Which providers do you wan
  Q-003 H3 What we publish from the M5 work. Default: code and aggregate figures; raw data never; fitted parameters only if the licence memo (T1.4) says the terms allow
  Q-004 H4 Code licence and when the repository goes public. Default: a permissive licence (MIT or Apache-2.0), repository private until G7. Accept, and which licence?
  Q-005 H5 Authorship, affiliation and AI-assistance disclosure. Default: you as sole author, with a disclosure that Claude Code agents did the engineering under the ha
  Q-006 H6 Venue. Default: arXiv preprint, then the RL Journal's rolling track (acceptance by 1 May 2027 allows presentation at RLC 2027; literature-scout re-verifies t
  Q-007 H7 Fine-tuning tier (research question 4, stretch). Default: decide at G4, with the cost pilot's numbers in hand; it can be dropped by a recorded decision witho
  Q-008 H8 Names for the repository, the simulator and the paper. Default: decide after literature-scout's collision check in T1.3; until then the working names are tra
  Q-009 H9 Remote protection. The signing key exists (the ledger is signed; ./h check C1 PASS). There is no git remote yet, and T0.1 needs one. Please create a private 
  Q-010 H10 Where large artefacts (policy checkpoints, fine-tuned weights) are stored, since *.pt/*.ckpt/*.safetensors and results/*/blobs/ are git-ignored and only has
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-013 Harness gap from the T0.2 audit (finding 4, docs/reviews/task-T0.2__integrity-auditor__r1.md): policy.json gives the lead no write_scope, so the guard lets the 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
