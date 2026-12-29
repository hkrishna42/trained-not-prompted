Latest session: [S-0445](S-0445.md)

```
== LAB BRIEF 2026-12-29T19:28:09Z | session S-0445 | phase 2 (working towards G2: Simulator and calibration freeze) ==
Tasks: 80/142 done. Ledger: 5427 events.
In flight:
  T2.9 [in_progress] red-team: Break the simulator before a learner does
  T3.7e [in_progress] stats-analyst: The code for the secondary analyses that read single products, before any arm has a score
  T3.7f [in_progress] stats-analyst: The counting code follows the supplement of T2.9b: an own error stays the cause, and a later closing note cannot turn a no into a yes
  T3.14a [in_progress] stats-analyst: The code that reads the ten final learning curves: rising, flat, falling, and when the paper may say converged
  T3.6a [in_progress] stats-analyst: The verdict program for T3.6's tuning loops: the heuristic's attempts 6 to 30, pto and ppo
  T4.2e [in_progress] llm-engineer: A reply under another model's name: the client and the runner follow protocol v1.11.0
  T2.9e [in_progress] sim-engineer: The changed end value of D-0310, built ahead on a branch: the simulator and the reference planners, on constructed stores
  T0.11 [in_progress] sim-engineer: The harness patch that lets a finished official run stand after a change that Hari has signed: prepared, tested and reviewed, for Hari to apply
Ready to start (dependencies met):
  T5.2 run-operator       vast.ai dry run under one GPU-hour
  T2.6f calibration-analyst The six dev worlds a second time, with the other fit's demand for slow sellers: D-0445's exploratory comparison
  T2.4d calibration-analyst The postponed description of the runs without a sale, or a decision that drops it
  T2.10b stats-analyst      The later count on simulated sales whose weeks hang together
Last handover (2026-12-29T19:27:57Z by lead):
  CHECKPOINT at Hari's word (29 Dec 2026, 19:30 UTC). 80 of 142 tasks done, no official run yet, working towards G2. A plain-language summary for outsiders is docs/progress_2026-12-29.md. All running agents were told to commit and pause. Branch heads at 19:29 UTC (branches worktree-agent-<id>): T2.9e simulator part afacd97e29261113f, just started (2fc11fd4, brief: src/storegym and scripts/bench.py; then a baseline-engineer builds experiments/ on it; never merged before the gate fires); T2.9e tests ea4bc17c; T4.2e a3f31d1c8d7f359d6 (6845515f; not merged before T2.9's step 3 has ended); T3.7f a21f49a7f7e70c9db (337212d7; adds breaks_t37f.py and one rule for the starts of a seed); T3.7e a84fa220c
  NEXT: 1. ./h brief; ps for 'harness.py run exec': see whether the runs R-20261229-182848-57973b, R-20261229-182857-d694fb (oracle, T2.9 step 2) and R-20261229-192152-0dc1e4 ended by themselves; if a process is gone and the run has no end, ./h run close with --process-gone, and an oracle run is then made again by run-operator. 2. Look for Hari's note on T2.9 (the sixth amendment); if it is there, apply b
  RISKS: The agents and the scratchpad live in this session; if it is lost, the branches and the ledger hold the committed work, and briefs have to be written anew. The run folders of T2.9 stay closed and out of git. No merge that touches src/storegym, naive.py, oracle.py, refdp.py, refmodel.py, evaluate.py 
Reviews not yet passed:
  task:T3.6a prof-rl: revise (docs/reviews/task-T3.6a__prof-rl__r1.md)
  task:T3.6a test-engineer: revise (docs/reviews/task-T3.6a__test-engineer__r1.md)
  task:T0.11 integrity-auditor: revise (docs/reviews/task-T0.11__integrity-auditor__r1.md)
  task:T3.7e integrity-auditor: revise (docs/reviews/task-T3.7e__integrity-auditor__r3.md)
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
