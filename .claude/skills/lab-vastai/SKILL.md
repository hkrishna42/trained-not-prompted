---
name: lab-vastai
description: Runbook for GPU work on vast.ai through tools/vast.sh, including remote registered runs, sync, import and teardown. Use before any GPU rental (run-operator only).
---

# GPU work on vast.ai

Hari has the vast.ai CLI configured on this machine. You never see, print or copy the API key.
All rentals go through `bash tools/vast.sh`, in the main checkout only; the guard blocks raw
`vastai create`, `destroy`, `stop` and similar. Read-only commands (`vastai search offers`,
`vastai show ...`, `vastai logs`) are fine.
The vendor skill `vastai` is the CLI reference.

## One rental, start to finish

```
./h budget show                                   # is there room?
bash tools/vast.sh offers 24                      # machines with at least 24 GB, under the price cap
bash tools/vast.sh up <offer_id> <max_hours> <task_id>     # prints the instance id
vastai show instance <id> --raw                   # poll until actual_status is "running"; give up after 15 minutes
   ... bootstrap and run (below) ...
bash tools/vast.sh sync <id>                      # copies /workspace/lab/results/ into ops/incoming/<id>/
./h run import --actor run-operator --from ops/incoming/<id>/<run folder>      # once per run folder
./h check
bash tools/vast.sh down <id>                      # refuses without a sync in the last 15 minutes; books the spend
vastai show instances                             # confirm it is gone
```

If the status becomes `exited`, `unknown` or `offline`, it will not recover: sync what exists and
bring it down.

## On the machine

1. Clone the repository at a commit that has been pushed, into `/workspace/lab`. The clone includes
   the ledger, so the freeze checks work there.
2. Install with the lockfile (`uv sync --locked --no-editable`). Record library versions in the run's
   `result.json`.
3. Run every job as `./h run exec --remote --actor run-operator ...` inside `tmux`, wrapped in
   `timeout <hours>h`, so a hung job cannot bill forever.
4. Write checkpoints under the run's `blobs/`. Sync on a schedule (at least hourly for long jobs),
   not only at the end; rented machines disappear.
5. Pass tokens (model hub, for example) as environment variables at launch. Never write them into the
   repository, a config, a log or a note.

## Money

- Caps are in `harness/policy.json`: price per hour, hours per instance, total GPU budget. Only Hari
  raises them (`./h budget set`). `vast.sh up` refuses if the remaining budget cannot cover the whole
  rental at the price cap and what live machines may still cost.
- `vast.sh down` books an estimate from uptime. Reconcile with the vast.ai invoice at each gate and
  record the difference with `./h budget spend`.
- Storage is billed while an instance exists, even stopped. Destroy; do not stop. A machine stops itself
  at its time limit, if its image has curl; it still has to be brought down.
- Never end a session with an instance up. If a registered job must keep running, record it:
  `./h note --actor run-operator "instance <id> left running for <job> until <time>; next check <time>"`.
  The stop hook asks about any instance that has no such note.

## What has and has not been verified

`tools/vast.sh` was tested against a stand-in for the CLI, not against the live service. Task T5.2
is the live dry run, under one GPU-hour. If a command or a JSON field (for example `new_contract` or
`dph_total`) is not what the script expects, stop, bring the machine down by hand with Hari, and
record a question. `tools/vast.sh` is a protected file; Hari changes it.
