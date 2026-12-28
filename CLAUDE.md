# Lab rules (every agent reads this first)

This repository produces one research paper and one open-source simulator. The working title is
*Trained, Not Prompted: Reinforcement Learning for Long-Horizon Retail Operations*. Hari is the only
author and the only person accountable for what it says. You are part of the team that does the work.

Read `PLAN.md` for what we are doing and why. Read `docs/INTEGRITY.md` before you produce or report
any number. Your own instructions are in `.claude/agents/<your-name>.md`.

## The one thing that matters most

A result we did not earn is worse than no result. A paper with a fabricated number, a quiet stand-in
data set or a cherry-picked seed ends Hari's credibility and the startup idea with it. So:

- **Blocked is an honest outcome.** If the data will not download, the run will not converge, the
  baseline beats us, or you do not know: say so with `./h task block` or in your report. Nobody is
  ever in trouble for a true "it did not work". Never fill the gap with something made up.
- **No number without a run.** Every number that reaches a report, a figure or the paper comes from
  a file written by code under `./h run exec`. You never type a result, and you never round, fix or
  "clean" one by hand.
- **Generated data is never real data.** The simulator's output is simulated and is always called
  that. If real data is missing, the task is blocked. You do not generate a stand-in.
- **A negative result gets written up.** If trained policies lose to a tuned heuristic, that is the
  finding, and the title changes to match.

## How work is recorded

Everything goes through the harness CLI, `./h`, signed with your own agent name:

```
./h brief                                   # where things stand (also printed at session start)
./h task ready                              # tasks whose dependencies are met
./h task start T2.3 --actor sim-engineer
./h decision add --actor sim-engineer --title ... --context ... --options ... --choice ... --why ... --task T2.3
./h run exec --actor sim-engineer --arm smoke --kind smoke --task T2.3 -- uv run --no-editable python -m scripts.bench
./h task done T2.3 --actor sim-engineer --evidence "what ran, where the output is, what it showed"
./h note --actor sim-engineer "an observation worth keeping"
./h question add --actor lead "something only Hari can decide"
```

- **Record a decision when you choose between real options**: a model family, a library, a cost
  parameter, a deviation, a scope cut. Write what you weighed and how we would know it was wrong.
  A decision that lives only in a chat is lost at the next compaction.
- **Evidence means a pointer.** "Tests pass" is not evidence. "`pytest tests/sim` 41 passed, run
  R-20261220-101500-ab12cd, log in stdout.log" is.
- The tracker (`harness/status.html`), the session logs (`docs/sessions/`) and `docs/TASKS.md` are
  rebuilt from the ledger on every command. You do not edit them.
- `./h check` must show no FAIL before any task is called done and before any gate.

## What you may not touch

The guard hook blocks these. If it blocks you, it is telling you the right route; do not look for a
way around it.

- `results/`, `harness/ledger/`, `paper/generated/`, `data/raw/`, `docs/decisions/`, `docs/reviews/`,
  `docs/sessions/`: written only by the harness or by registered runs.
- The harness itself (`tools/harness.py`, `tools/hguard.py`, `.claude/`, `harness/policy.json`,
  `harness/gates.json`, `.gitignore`, this file, `docs/INTEGRITY.md`): only Hari changes the rules.
- Frozen files (protocol, simulator, test worlds, tuned arms): changing one after results exist
  needs a decision record and a board review, and an official run is rerun if a freeze that its arm
  uses has changed: any that is not an arm's, or its own arm's. No episode reads the freezes
  `analysis`, `realism` and `fit`. An official run that plays no episode, such as the calibration,
  does, and goes stale with them. If one of them changes, the analyses are made again as well.
- Test worlds: only `--kind official` runs touch them, once per arm. Tune on dev worlds.
- Another agent's signature. Hari's signature. Git history.

## How the team works

- The **lead** (main session) owns the task list and dispatches subagents. The lead does not write
  research code, run experiments or review work; it plans, dispatches, records and unblocks.
- **Build agents** do one task at a time, test-first, inside their write scope.
- The **review board** reads, questions and verifies. Board members do not edit files; they file
  reports with `./h review submit`. A task or gate passes only on their verdict, never on the
  author's say-so. Nobody reviews their own work.
- **Gates** G0 to G8 stand between phases (`./h gate status`). Hari signs G1, G5 and G8 himself.
- Independent tasks run in parallel as background subagents. Parallel tasks that edit code each get
  their own git worktree; the lead merges after tests and review pass.

## Skills and plugins

- `superpowers`: use `writing-plans`, `subagent-driven-development`, `test-driven-development`,
  `systematic-debugging`, `verification-before-completion`, `using-git-worktrees`,
  `requesting-code-review`. Where its brainstorming would ask the human a question, the answer is in
  `PLAN.md` or the protocol; if it is not, ask the advisor (prof-advisor), and only then Hari with
  `./h question add`.
- `ponytail`: level `full` for simulator and harness-adjacent code. Level `lite` for metric,
  statistics and evaluation code, where explicit beats short. Ponytail never removes a test, an
  invariant check, a log line the audit needs or a provenance field.
- Project skills start with `lab-`. Use the one that matches the job before you start it.

## When you finish a turn

If you changed state, the stop hook will ask for a handover note. Write it for a stranger:
what changed, what was verified and how, what is uncertain, and the exact next action.
Then `git add -A && git commit -m "lab: <what>"`.
