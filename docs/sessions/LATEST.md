Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-23T04:01:22Z | session S-0001 | phase 1 (working towards G1: Proposal defence and pre-registration) ==
Tasks: 15/76 done. Ledger: 428 events.
Ready to start (dependencies met):
  T1.8 lead               Proposal defence: request G1, answer the board, get Hari's signature
  T2.1 calibration-analyst Acquire M5 and register every file
  T2.2 test-engineer      Write the simulator tests first, from the spec
  T2.5 calibration-analyst Source the operating parameters
  T0.7 lead               Settle plugin drift (Q-011)
  T0.8 hari               Hari's signatures need a passphrase-protected SSH key
  T0.9 hari               Decide what the run record's python field records
Last handover (2026-12-23T04:01:22Z by lead):
  Protocol v1.3 committed at 9aec75c (D-0077). Tasks T3.3a (pilot, D-0073) and T6.0 (shift-seal audits) added. Sequencing note: T3.5 and T3.6 wait for T3.3a, and the T1.9 freeze comes after the five G1 reviewers pass and before Hari signs. sim-engineer's read-only check of v1.3 against the spec at c5a7e58 found six mismatches (seq 427): oracle-list needs privileged access, which the spec does not allow; stale decision citations; a dangling cross-reference; stale spec text; a false sentence in protocol 8.1; and minor spec precision. No mechanic changes. sim-engineer fixes the spec side and protocol-author the protocol side (v1.3.1), in parallel. Ruleset 30185323 re-read: unchanged. docs/review_
  NEXT: When both authors return, commit docs/env_spec.md, docs/RESEARCH_PROTOCOL.md, both change lists and any decisions, by name. Update the G1 package's commit hashes and add the consistency result. Then ./h review request --gate G1 and dispatch prof-advisor, prof-rl, prof-or, prof-stats and integrity-auditor separately, in parallel, each with the package path only. Push only through scratchpad pushche
  RISKS: G1 cannot pass until T0.7, T0.8 and T0.9 are done, and those wait on Hari. The reviewers may also want Hari's answers to Q-020 and Q-021 before passing.
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-019 Q-019 Agent types with no write scope (G0 r2 major finding and question 3). The guard checks write scopes only for agent types named in policy.json write_scopes
  Q-020 T1.4 data licence memo (docs/data_licence_memo.md), blocks T2.1. M5's Kaggle rules (both tracks, read 2026-12-22) allow the data 'for non-commercial purposes on
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
