Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T06:51:43Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 23/85 done. Ledger: 1050 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [in_progress] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3a [in_progress] test-engineer: Break storegym on purpose: the spec's mutation check (section 16 item 19)
  T2.7a [review] test-engineer: Tests for the language-model wrapper's reply parser, fallback, rules text and token count (env_spec 14.2, D-0179, D-0180)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T06:36:45Z by test-engineer):
  T2.7a: 30 new tests for storegym.text (parse_reply, fallback_action, RULES, count_tokens; labels per D-0183) and a 68-break driver, at 7534a9c on worktree-agent-a1d7e8caa5f6685bb; expected outcome of the runs from main fixed in docs/review_responses/T2.7a-fail-first.md (cd763fa). Verified by scratch runs only: 28 pass and 2 fail on text.py at src ff3c6284; 68 of 68 breaks caught, every passing case shown. The 2 failures are faults in text.py (fence info string or CRLF; JSON integers over 4,300 digits), recorded in a ledger note, not fixed. Readings D-0184.
  NEXT: Lead: merge the test-only branch (D-0171), have run-operator make runs 1 and 2 from main exactly as the note writes them, route the two faults to sim-engineer (reopens T2.7), then send prof-rl the package. If src moves off ff3c6284 first, ask test-engineer to restate the outcome before the runs.
  RISKS: The two red tests stay red on main until sim-engineer fixes text.py or D-0180's owner records a narrower rule (then correct the tests with a note, never delete). count_tokens is pinned to D-0179's definition, not checked against tiktoken's engine or BPE. Cases D-0184 leaves open are untested.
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
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
