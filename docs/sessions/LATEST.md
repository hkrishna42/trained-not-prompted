Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-27T20:09:42Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 45/102 done. Ledger: 2815 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.1 [review] baseline-engineer: Tuned inventory and pricing heuristics
  T4.2c [in_progress] llm-engineer: The last small gaps in evaluate.py's run check, before it is frozen
  T1.11 [in_progress] protocol-author: The first amendment after the G1 signature
  T2.4a [in_progress] calibration-analyst: The demand model's fitting code, written and tested on simulated sales only
Ready to start (dependencies met):
  T2.4 calibration-analyst Fit and stress the demand model
  T4.3 llm-engineer       Cost pilot on dev worlds
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
  T2.4b protocol-author    The gaps in env_spec 5 that T2.4a found, settled as amendment text before T2.4 reads M5
Last handover (2026-12-27T20:05:10Z by lead):
  T1.11 round 5 (13.5's clause on unstocked items, merged at 4634171): prof-or's pass holds (event 2802), prof-stats asks for a revision of this one point (its r5 report), integrity-auditor's pass on B3 holds with one addition required in B1.9 (event 2805). The lead combined their words (scratchpad rec/t111-r5-text.md); protocol-author ac8e6a08c2cd4e837 is placing them. A wrong statement in the lead's package (plain_hstar.py unchanged since its review) is corrected. T2.4a listed 19 gaps in env_spec 5, first written 19:58:28Z, after gate G1 (event 2806). D-0302 and task T2.4b: they are settled now and signed together with the first amendment. Full rehearsal of main + T3.1's branch d5ac461 + cf5
  NEXT: Six agents report next. (1) protocol-author: check its diff against rec/t111-r5-text.md, merge the documents, then ask prof-or a4ca9bf51bd5f21a8, prof-stats a39e148606ecf9b1f, integrity-auditor a01ec285624d84e8a and prof-rl adf31797f2f709c43 (B1.9 and B3.5) to confirm by a note at that commit; rehearse once more with t111-amended-3. (2) prof-stats a257ba010d679b9ed and prof-or a14cc7ffd929ea0ed: r
  RISKS: T2.4 is listed as ready but must not start before T2.4a and T2.4b are done. T1.11-for-hari.md is stale on its line 5, on B1's row and on the cost of B1's extra run until round 5 closes. plain_hstar.py's line refused (0d5d950) has no filed review yet; T3.1's round 3 package must name it.
Reviews not yet passed:
  task:T1.11 prof-stats: revise (docs/reviews/task-T1.11__prof-stats__r5.md)
  task:T3.1 prof-or: revise (docs/reviews/task-T3.1__prof-or__r2.md)
Waiting on Hari:
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-021 Q-021 Names (D-0012; from the T1.3 collision check, docs/venue_memo.md). (1) The working title collides. github.com/sanim-yousuf/trained-not-prompted (created 2
  Q-022 Q-022 Two papers only you can open (T1.2; bot checks that agents may not get past). Please open each in your own browser and save its PDF outside the repository
  Q-023 Q-023 Seal the shift and variant worlds in the harness (T1.5 r2, prof-rl major; protocol v1.2 section 4.1). Check C14 (test-seal) covers only runs that declare 
  Q-024 Q-024 Let the task list carry the protocol (G1 r1: prof-stats B1, prof-rl M1, integrity-auditor B2). The harness can add tasks but cannot amend an existing task
  Q-025 Should ./h run exec record the commit and dirty status of the directory it runs in, rather than of the main checkout? Today a run started from a git worktree (w
  Q-026 Q-025 Harness finding (not urgent; matters before any cited run is made from a worktree, and before official runs). ./h run exec records the run's commit and di
  Q-027 Q-027 The repository sits on an iCloud-synced Desktop, and that is a risk to the lab's records (test-engineer T2.3c r2 question). Finder's iCloud Desktop and Do
  Q-028 Q-028 Go-ahead for the research bucket before T3.4 (D-0018, your words in chat on 2026-12-21: created before T3.4, named after the T1.3 naming check, with your 
  Q-029 Harness finding (yours to fix; not urgent before T4.7). C4's check that an official llm- run has logged API calls (tools/harness.py line 1066, not r.get('api_ca
  Q-030 Q-030 Reviewers cannot rerun the work they review (not urgent; a gap in the board's independence). In four reviews today the guard refused a board member's atte
  Q-031 Q-031 C4 fails on one stopped run, and only you can clear it. R-20261224-203022-bdb987 (T3.4's PPO comparison, kind dev, exit -15, no result.json) was stopped a
  Q-032 Harness faults from the lead's whole-repo audit of 2026-12-24 (main at dfd590d). Each was reproduced on a throwaway copy with its own ledger; these are scratch 
  Q-033 The money plan for the small-model fine-tuning tier (D-0237, from T5.1; its recorded flag says 'Needs Hari: no' by mistake). Two things to decide before T5.2 re
  Q-034 Replaces Q-033, which named the wrong task and left out a risk (prof-rl, T5.1 r4). Answer this one; Q-033 needs no separate answer. The money plan for the small
  Q-035 Should ./h run exec refuse a command that sets a HARNESS_ variable itself? (Harness finding, yours to decide; wanted before T2.6 writes the first test world.) s
  Q-036 Q-036 Keep Claude Code's session logs until the last arm is frozen (integrity-auditor, event 2453; wanted before T2.6 writes the first dev world, not urgent). T
  Q-037 Q-037 One sentence in docs/INTEGRITY.md promises more than we will do (integrity-auditor, event 2480; not urgent, before the paper's reproducibility statement).
  Q-038 Q-038 May finished official runs of the other arms stay when only a reference arm is repaired? (prof-advisor, event 2535; optional, wanted before the first offi
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
