---
name: lab-harness
description: How to record work in this lab with the ./h command (tasks, decisions, notes, evidence, questions for Hari, handovers). Use at the start of any task and whenever you change state.
---

# Recording work with ./h

The ledger is the lab's memory. Sessions end, contexts compact and agents are replaced; what is in the
ledger survives. If it is not recorded, it did not happen.

## The loop for one task

```
./h task show T2.3                         # read the acceptance text; that is the contract
./h task start T2.3 --actor <you>
   ... do the work, test-first ...
./h decision add --actor <you> --task T2.3 --title "..." --context "..." --options "..." --choice "..." --why "..." --wrong-if "..."
./h task done T2.3 --actor <you> --evidence "..."     # then the reviewers named on the task file their reports
```

`./h` works from any git worktree; the ledger always lives in the main checkout.

## Evidence

Evidence lets a stranger check the claim without asking you. It names what ran, where the output is,
and what it showed.

| Not evidence | Evidence |
|---|---|
| "Implemented and tested." | "`pytest tests/sim -q`: 41 passed. Smoke run R-20261220-101500-ab12cd: 38k steps/s (result.json). Commit 3f2a9c1." |
| "Calibration looks good." | "Holdout coverage of the 80% interval is 0.77 (run R-..., claims.json key cov80); docs/calibration_report.md section 4." |
| "Could not finish." | Use `./h task block` with the exact error and what you tried. |

## Record a decision when

- you choose between real options (a model family, a library, a parameter value, a split rule);
- you deviate from the plan, the spec or the protocol, however slightly;
- you cut or add scope;
- you learn something that changes what a later task should do.

Write the options you rejected and `--wrong-if`: the observation that would show the choice was wrong.
Add `--needs-hari` for money, licences, authorship, publication. Decisions are immutable; to change
one, record a new decision with `--supersedes D-00xx`.

## Smaller things

- `./h note --actor <you> "..."` for an observation worth keeping that is not a decision.
- `./h question add --actor <you> "..." --blocking "T2.1"` for anything only Hari can answer. Then
  carry on with other work; do not wait in place.
- `./h task block T2.1 --actor <you> --reason "..."` when you cannot proceed. This is a normal,
  respectable outcome.
- Lead: `./h task amend T2.3 --actor lead --decision D-xxxx --accept "..."` (or `--deps`, `--review`,
  each the whole new list) changes a task under a decision that names it. Only Hari takes a reviewer off.
- Lead: `./h question answer Q-012 "..." --actor lead --signed <seq>` closes a question on a note or a
  kit approval that Hari signed and that names the question's ID.

## Things you never edit

`harness/status.html`, `docs/sessions/*`, `docs/TASKS.md`, `docs/decisions/*`, `docs/reviews/*`,
anything in `results/` or `harness/ledger/`. They are generated or written by the harness, and the
guard blocks edits. To change what they say, record something.

## Before you stop

`./h check` shows no FAIL; `./h handover --actor <you> --summary "..." --next "..." --risks "..."`;
commit. The summary says what changed, what was verified and how, and what is still uncertain.
