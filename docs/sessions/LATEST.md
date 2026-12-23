Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T22:38:30Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/77 done. Ledger: 547 events.
In flight:
  T1.8 [in_progress] lead: Proposal defence: request G1, answer the board, get Hari's signature
  T0.8 [in_progress] hari: Hari's signatures need a passphrase-protected SSH key
Ready to start (dependencies met):
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T18:54:46Z by lead):
  T0.8 prepared for Hari under D-0022 and D-0104. docs/review_responses/hari-t08-2026-12-23.sh edits tools/harness.py (hari events get data.signer plus sshsig from ssh-keygen -Y sign, made at Hari's terminal with ssh-agent and askpass off, and the append refuses one that does not verify), adds check C15, adds harness/hari.pub to harness_paths, and adds tests (a valid hari event, an impostor key refused, a passphrase key refused without a terminal, forged ledger lines unsigned and signed by another key, a key swap). The diff is docs/review_responses/T0.8-harness.diff. Verified only in a throwaway clone with a throwaway key: make test-harness 27 tests and the plan walk, and make test-harness-pin
  NEXT: Hari, at a real terminal: ssh-keygen -t ed25519 -C lab-hari -f ~/.ssh/lab_hari, then bash docs/review_responses/hari-t08-2026-12-23.sh, then the four printed commands (kit approve, check, task start T0.8, Q-019 answer b). When he says done: check the ledger for his kit_update with sshsig and C15 PASS (quote seq numbers), commit tools/harness.py, the tests, harness/policy.json and harness/hari.pub,
  RISKS: The harness plus terminal plus passphrase path is untested end to end until Hari runs it. The plan walk is slower with signing (about 2 minutes on python3 3.9). The design ceilings are in D-0104: one key, the prompt holds the ledger lock, and the check is only as honest as the harness code.
Reviews not yet passed:
  gate:G1 integrity-auditor: revise (docs/reviews/gate-G1__integrity-auditor__r4.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
