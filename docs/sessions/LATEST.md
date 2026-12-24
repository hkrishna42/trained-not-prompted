Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-24T06:59:33Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 24/85 done. Ledger: 1062 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T2.7 [review] sim-engineer: Text and tool wrapper for language-model agents
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T0.8 [review] hari: Hari's signatures need a passphrase-protected SSH key
  T2.3a [in_progress] test-engineer: Break storegym on purpose: the spec's mutation check (section 16 item 19)
Ready to start (dependencies met):
  T3.1 baseline-engineer  Tuned inventory and pricing heuristics
  T3.2 baseline-engineer  Predict-then-optimise baseline
  T3.3 baseline-engineer  Reference bounds for normalising scores
  T3.4 rl-engineer        PPO in one auditable file
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
Last handover (2026-12-24T06:59:32Z by sim-engineer):
  T2.7 reopened and resubmitted (status review). Commit 728b8f9 on branch worktree-agent-a060d202b208213c6 changes src/storegym/text.py only: FENCE reads any info string without a backtick and LF/CR LF/CR line ends (D-0184 (1)); json numbers go through one hook _number, an exact Decimal of any length, which also fixes an exponent of 19+ digits raising InvalidOperation out of parse_reply (D-0184 (3)). Decision D-0185. Verified in scratch from the committed tree: T2.7a files 30 passed, test_text_wrapper 24 passed, tests/sim 359 passed, deep profile 54 passed, ruff clean, scratch probe 25/25, scripts.text_tokens exit 0 with replies parsed back exactly; breaks 68/68 caught with one break anchor mo
  NEXT: Lead: merge 728b8f9 only after T2.7a's two runs from main are recorded; test-engineer first moves the anchor of break fence-marked-json-refused in tests/sim/breaks_t27a.py (old FENCE text is gone), refixes the expected outcome for HEAD:src 8493afb7, and reviews T2.7; then the cited runs from main (text tests, tests/sim, text_tokens, breaks).
  RISKS: Unmodified breaks_t27a.py stops with SystemExit until its anchor moves. No test yet pins the long-exponent sibling or the fence cases D-0185 decides. D-0185 refuses tilde, four-backtick and unclosed fences, narrower than full CommonMark; the T4.3 pilot is the check.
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
