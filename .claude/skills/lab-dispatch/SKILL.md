---
name: lab-dispatch
description: How the lead briefs and dispatches subagents, runs independent tasks in parallel and merges their work. Use whenever handing a task to another agent.
---

# Dispatching work

A subagent starts with a blank context: it has `CLAUDE.md`, its own instructions and your message.
Whatever it needs must be in the brief or in a file the brief names.

## The brief

```
Task T2.4 (owner: calibration-analyst). Start it with ./h task start T2.4 --actor calibration-analyst.

Acceptance (verbatim from ./h task show T2.4):
<paste>

Read first: docs/env_spec.md section 4; docs/RESEARCH_PROTOCOL.md section 5; decision D-0012.
Inputs: data registered under data/raw/m5/ (./h data verify passes).
Constraints: <anything specific, such as the SKU selection rule fixed in D-0014>.
Skills to use: lab-calibration, lab-runs, statsmodels.

Return a report with exactly these parts:
STATUS: done | blocked
EVIDENCE: commands run and their output, run IDs, files written, commit
DECISIONS: IDs of decision records you filed
DOUBTS: anything you are not sure of, anything a reviewer should look at first
If blocked, run ./h task block with the exact reason and stop. Do not work around it.
```

Point to files; do not paste long context. Never put a result you hope for in a brief.

## Parallel work

- `./h task ready` lists tasks whose dependencies are met. Tasks that touch different files and do
  not depend on each other run at the same time, as background subagents.
- Parallel tasks that edit code each get their own git worktree (pass worktree isolation on the
  call). Merge a branch only after its tests pass and its review is filed. Sequential work does not
  need a worktree.
- Keep to about four to six agents at once. More than that and you cannot read what comes back.
- Subagents do not dispatch further agents. All dispatching goes through you.
- Reviewers are dispatched separately from authors and never share a context with them.

## When a subagent returns

1. Read its DOUBTS first.
2. Check the evidence exists: `./h task show`, open the run folder, look at the diff.
3. If it says done but recorded nothing, it is not done. Send it back.
4. If it is blocked, leave it blocked. Raise a question for Hari if only he can clear it, and
   dispatch something else.
5. Request the task's review (`lab-review`).

## Unattended runs

For long loops (tuning overnight) use headless mode from the repository root so the same hooks apply:
`claude -p "<brief>" --agent lead --permission-mode acceptEdits`. Never pass a flag that skips
permissions or disables hooks. Set the iteration budget in the brief; the loop stops when it is spent.
