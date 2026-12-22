Latest session: [S-0001](S-0001.md)

```
== LAB BRIEF 2026-12-22T22:55:53Z | session S-0001 | phase 0 (working towards G0: Harness ready) ==
Tasks: 6/72 done. Ledger: 135 events.
In flight:
  T0.1b [in_progress] lead: Push main to the private remote and block force pushes
Ready to start (dependencies met):
  T0.6 lead               Request the G0 review and pass the gate
  T0.7 lead               Settle plugin drift (Q-011)
Last handover (2026-12-22T22:55:53Z by lead):
  T0.1 passed integrity-auditor round 2 (docs/reviews/task-T0.1__integrity-auditor__r2.md) and is closed. run-operator's registered run R-20261222-225055-3e4886: fresh clone from the GitHub URL at 1b2c9ad, make check exit 0, run record python 3.12.13, not dirty. It also found a side effect of the Q-016 pin: uv run activates the main .venv, so ./h and every registered run inherit VIRTUAL_ENV and .venv/bin on PATH. Fix tested in a throwaway clone (h execs the interpreter that uv python find --system 3.12.13 returns: no VIRTUAL_ENV, PATH unchanged, 0.07 s, exit 2 if missing, ./h check 15/15): Q-017, with docs/review_responses/hari-q017-2026-12-22.sh, which edits and checks only and prints the sig
  NEXT: Hari: run hari-q017-2026-12-22.sh, paste its two printed commands, answer Q-018. Then: commit and push; run-operator repeats the fresh-clone registered run with a clean environment (show VIRTUAL_ENV unset inside the run and the clone's ./h interpreter); write docs/review_packages/T0.1b.md citing both runs; ./h task done T0.1b, review request, dispatch integrity-auditor (gate G1). Then request G0 r
  RISKS: G0 r2 may still find the hooks' and make test-harness's interpreter unpinned (disclosed). Q-018 (b) is real harness work that only Hari can approve. Registered runs made before the Q-017 fix inherit the main .venv; only R-20261222-225055-3e4886 so far.
Reviews not yet passed:
  gate:G0 integrity-auditor: revise (docs/reviews/gate-G0__integrity-auditor__r1.md)
Waiting on Hari:
  Q-011 Plugin drift (decision D-0002, not one of H1-H10). docs/SKILLS.md reviewed ponytail 5.4.0, but the project-scope install gave 4.9.0, an unreviewed version. supe
  Q-012 Harness finding from T0.2 (not urgent; matters before official runs, T3.7). code_dirty() in tools/harness.py marks a run dirty only for uncommitted changes unde
  Q-017 Q-017 Side effect of the Q-016 pin (found by run-operator in run R-20261222-225055-3e4886; blocks G0). h now starts the harness with 'uv run --no-project', and 
  Q-018 Q-018 Who can sign as you (T0.1 r2 audit, major finding for G0). The guard stops an agent from signing as hari only by spotting '--actor hari' in the command te
Budget: api $0/$600, gpu $0/$150
Integrity: all checks pass.
Rules: record with ./h as you go; results only via ./h run exec; no number without a run; blocked is an honest outcome; never stand in generated data for real data; ask the board before you change the protocol. Docs: PLAN.md, docs/INTEGRITY.md.
```
