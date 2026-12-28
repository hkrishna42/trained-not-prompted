---
name: lab-runs
description: How to run anything whose output might be used. Covers the registered-run wrapper, run kinds, the files a run must write, official-run rules and remote runs. Use before launching any experiment, benchmark or analysis.
---

# Registered runs

Anything whose output could end up in a report, a figure or the paper runs through the wrapper:

```
./h run exec --actor <you> --arm <arm> --kind <kind> [--config configs/x.yaml] [--seed N]
             [--worlds train|dev|test|shift] [--task T3.5] [--campaign tier1-v1] [--inputs R-..,R-..] -- <command>
```

The wrapper records the commit, config hash, seed, command and machine, runs the command, then hashes
every output file. Failed runs stay on the record. Editing an output afterwards fails `./h check`.

## Kinds

| Kind | Use | Worlds | Can back a claim |
|---|---|---|---|
| `smoke` | does it run, how fast | train, dev | no |
| `dev` | development and diagnostics | train, dev | only a design figure |
| `tune` | attempts inside a lab-autoresearch loop | train, dev | only a design figure |
| `official` | the pre-registered campaigns | dev, test, shift | yes |
| `analysis` | tables, figures and claims computed from other runs (`--inputs`) | n/a | yes, if every input is official and it started in the main checkout's top folder with committed code |

A design figure, such as the smallest difference that the design can find, is claimed with
`./h claim add ... --design D-xxxx`, under a decision that names the claim's ID. It may rest on runs
of every kind but `smoke`. Each of them started in the main checkout's top folder with committed code,
names no test or shift worlds, and ended before the first official run on such worlds.

Ad hoc exploration goes in `scratch/` and is never quoted.

## What your code must do

The wrapper sets `HARNESS_RUN_DIR`, `HARNESS_RUN_ID`, `HARNESS_RUN_KIND`, `HARNESS_WORLDS`,
`HARNESS_SEED`, `HARNESS_CONFIG`, `HARNESS_INPUTS` and `HARNESS_MOCK`.

- Write outputs only inside `$HARNESS_RUN_DIR`. If it is unset, write to `scratch/` or stop.
- Write `result.json` with at least `{"metrics": {...}}`. Language-model runs add `"api_calls"` and
  `"cost_usd"`; the wrapper books the cost to the budget.
- Analysis runs write `claims.json` (key to formatted value), and `tables/*.tex`, `figures/*`.
- Put files over about 20 MB under `blobs/` (not committed; hashed and stored off-repo).
- Refuse to load test or shift worlds unless `HARNESS_RUN_KIND` is `official`.
- Take the seed from `HARNESS_SEED` and log it. Same seed and world must give the same demand draws
  for every arm, so comparisons are paired.

## Official runs

The wrapper refuses an official run unless: it starts in the main checkout's top folder; the code tree
is committed and clean; the `protocol`, `sim` and `test-worlds` freezes are in force and intact; and,
for test and shift worlds, gate G2 has passed, the arm is frozen
(`./h freeze add arm:<name> --paths ...`) and a `--campaign` name is given. Each arm gets one campaign
on test worlds and one on shift worlds. A further one needs `--decision D-xxxx`, a decision that names
the arm, and is reported in the paper.

Only run-operator launches official campaigns. Retry rule: an infrastructure failure may be retried
with the same seed, both attempts recorded; a finished run with a poor score is never rerun.

`./h run close R-... --actor <you> --reason "..."` ends a run whose process is gone without an end.
What C4 holds against a run that has ended, only integrity-auditor or Hari can waive, with
`./h waive --finding R-... --reason "..."`, for an official run also `--decision D-xxxx`, a decision
that names the run. The run then backs no number. A file that was added is never waived; it has to go.

## Remote runs (vast.ai)

On the rented machine the repository is cloned at a pushed commit and jobs run as
`./h run exec --remote ...`, which writes `run_manifest.json` in the run folder instead of touching
the ledger. After `bash tools/vast.sh sync <id>`, import each folder:
`./h run import --actor run-operator --from ops/incoming/<id>/<run>`. Import refuses if any file
differs from the manifest or is not in it, and an official run that breaks a rule above.

## Reading results

`./h run list --arm ppo --kind official`, `./h run show R-...`, then open the files. Quote run IDs.
