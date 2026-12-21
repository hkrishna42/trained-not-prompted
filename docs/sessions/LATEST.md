Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-21T20:50:12Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 3/70 done. Ledger: 52 events.
In flight:
  T0.1 [blocked] lead: Verify the bootstrap Hari did by hand -- BLOCKED: Acceptance needs a private git remote; none exists (git remote: 0). Waiting on Hari, Q-009. Other pa
  T0.3 [review] run-operator: Toolchain and one-command checks
  T0.5 [in_progress] lead: Put Hari's open decisions H1 to H10 on the record
Ready to start (dependencies met):
  none
Last handover (2026-12-21T20:50:12Z by lead):
  Phase 0: T0.2, T0.3a, T0.4 done (T0.2 integrity-auditor pass r1; T0.3a test-engineer pass r2). Round-1 fixes at c32e67d: Makefile lint/test use uv run --locked (lead probe: lock drift makes make lint exit 2, uv.lock unchanged); ruff excludes anchored with ./ (sim-engineer probe: nested data/tools/results folders now linted, top-level protected folders still excluded); pytest settings ignore tests/harness; D-0004 removes the exit-5 no-tests pass at T2.2. T0.3 (run-operator verification) is in round-2 review with test-engineer, agent running. T0.1 blocked on the remote (Q-009); T0.5 waits on Hari's answers Q-001..Q-010. Open for Hari: Q-011 plugin drift, Q-012 code_dirty paths, Q-013 lead writ
  NEXT: Read test-engineer's T0.3 round-2 verdict (docs/reviews/task-T0.3__test-engineer__r2.md). If pass: ./h task done T0.3 --actor lead. Then G0 (T0.6) waits only on T0.1: when Hari pushes a remote, ask run-operator to rerun the fresh-clone make check from the remote URL, unblock and close T0.1 with integrity-auditor's review, then request G0.
  RISKS: T2.2 must carry two obligations (ledger note): remove the exit-5 mapping (D-0004) and add tests/conftest.py collect_ignore. Guard over-blocks commands that mention protected folder names even in scratch copies (harmless). Session runs with permissions bypassed, not yet recorded by Hari (Q-013).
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
