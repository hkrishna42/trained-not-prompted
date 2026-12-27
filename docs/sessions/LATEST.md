Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-27T20:41:08Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 45/104 done. Ledger: 2839 events.
In flight:
  T2.8 [blocked] baseline-engineer: Reference policies and the sanity ladder -- BLOCKED: The acceptance's ranking needs T2.6's worlds, which do not exist (T2.6 waits on T2.4, which waits on
  T3.1 [review] baseline-engineer: Tuned inventory and pricing heuristics
  T4.2c [in_progress] llm-engineer: The last small gaps in evaluate.py's run check, before it is frozen
  T1.11 [in_progress] protocol-author: The first amendment after the G1 signature
  T2.4a [in_progress] calibration-analyst: The demand model's fitting code, written and tested on simulated sales only
  T2.4b [in_progress] protocol-author: The gaps in env_spec 5 that T2.4a found, settled as amendment text before T2.4 reads M5
  T2.6c [in_progress] sim-engineer: The world generator's code, written and tested on a made-up parameter file only
  T3.7b [in_progress] stats-analyst: The confirmatory analysis code, written and tested on constructed inputs before any arm has a score
Ready to start (dependencies met):
  T2.4 calibration-analyst Fit and stress the demand model
  T4.3 llm-engineer       Cost pilot on dev worlds
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T0.10 hari               Harden Hari's signatures (T0.8 review r1 residuals)
  T2.3e sim-engineer       storegym refuses worlds where the per-order cap binds (P07), as the post-freeze amendment decides
Last handover (2026-12-27T20:23:35Z by lead):
  T1.11 round 5 is closed: prof-stats passed (r6), and prof-or, integrity-auditor and prof-rl say that their passes cover the text (events 2822 to 2824). Their four advised wordings are in the draft word for word (0ef2328, merged; quote check 162 of 162, amended pair equal to the author's). T2.4b: prof-stats and prof-or agree on all 20 gaps and on five additions of their own; D-0304 says whose words hold for each, in items E1 to E11, with later changes in events 2826 (convergence covers every fit) and 2833 (omega_d's words, L2 names rho_g and the zero share). integrity-auditor reserves E1 to E8 and E10 for Hari, each for a named point (event 2827). D-0305 opens two early coding tasks: T2.6c, t
  NEXT: When protocol-author ac8e6a08c2cd4e837 reports T2.4b's draft: run the quote check on the pair in t111-amended-4, compare with t24b-amended-1, check each placed text against the events of D-0304, merge (documents only), complete the package drafted in /private/tmp/claude-501/s/266707906230/scratchpad/rec/T2.4b-package.md, and ask prof-stats a39e148606ecf9b1f, prof-or a4ca9bf51bd5f21a8 and integrity
  RISKS: The amendment grows: each new gap costs a review. The limit of D-0302 does not move. T2.4a's recovery runs have not been made under the final rulings. E8 (an effect of its own for the days before a holiday) leans towards H2 and is disclosed in the text and on Hari's page.
Reviews not yet passed:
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
