# Brief for T2.6: the worlds of the study

Written by the lead on 28 December 2026 (UTC), before the generator is on main. sim-engineer owns the task, run-operator makes the runs, and a second
agent who tunes no arm repeats the writing. The acceptance is the task's own. Where it says less than the amended plan, the plan governs (D-0081):
protocol 3.5, 8.1, 8.2 and the rows T2.6 and T2.12 of 10.10, env_spec 13 and 14.7. How the program is used stands in Part 2 of
`docs/review_responses/T2.6c-gaps.md`, above all 2.2, 2.13 and 2.14.

## 1. What the lead shows in a ledger note before the first file is written

| Condition | Shown by |
|---|---|
| T2.4 is closed, and Hari has answered what it put to them. With one to four drawn SKUs nothing is written before that answer (D-0334, event 3244) | T2.4's report; Hari's event |
| T2.5a's share check is closed, and so is every decision that follows from it (protocol 10.1) | its review |
| four lines stand in the top-level `.gitignore`: `results/**/blobs/`, `results/**/trajectories/`, `results/**/llm_calls.jsonl`, `results/**/by_sku.jsonl` (Q-039, event 3385) | Hari's commit |
| Q-035 is settled, with `GIT_DIR` and `GIT_COMMON_DIR` in it. Without it no test world is written, and the generator writes all families in one run (events 2365, 2909) | Hari's answer and the harness change |
| Q-039, point 3: whether list prices may go to a provider. Answer (c) needs a fifth input here, with its words, tests and a review first | Hari's answer |
| every run that still shows as running is accounted for (event 2372) | the lead's list |
| fitting code and generator are the frozen ones | `./h freeze verify`; `git diff` against the decision's commit |
| `--secret-sha256` is the hash in the latest decision on a draw. A second draw rests on a decision of Hari's own (event 3176) | the lead compares both |

## 2. The writing, by run-operator from main

`P` is `blobs/` in T2.4's run, `S` is `blobs/world-secret.txt` in the run that drew it. That is R-20261228-132404-852c52, and `HASH` stands in D-0431, unless a later
decision records a second draw.

```
./h run exec --actor run-operator --arm worldgen --kind analysis --inputs <T2.4's run> --task T2.6 -- \
    env -u UV_WORKING_DIR -u UV_PROJECT PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 uv run --locked --no-editable python -m scripts.worlds \
    --params P/parameters.json --test-params P/test_store_parameters.json --operating configs/params/operating_t25.json \
    --calendar data/raw/m5/calendar.csv --secret S --secret-sha256 HASH --out worlds
```

- `worlds/` is new or empty (D-0333). A run that stops or is refused leaves its files. run-operator deletes the folder unopened, and a decision names the run
  before the next try. A refused world is never dropped or repaired by hand: the rule or the code is repaired by a decision, and all are written again.
- At once after it the lead commits `worlds/index.json` and `worlds/.gitignore`, after the item check, and freezes: `worlds/open` as `open-worlds`,
  `worlds/sealed` and the test stores' parameter file as `test-worlds`.
- The lead records the extension decision of 8.2 from the index's `levels`.

## 3. The repeat, by the second agent

The same command with `--against worlds` in place of `--out worlds`, with their own new folder for `UV_PROJECT_ENVIRONMENT`
(so that nothing installed for the first run is used; nothing compiled is, by the command: D-0382, D-0407, D-0414), in a registered run that is started in the background, so that no time limit of a tool ends
it, and with `TMPDIR` set to a new folder of their own. Exit status 0 means equal sets. Afterwards they look in that folder for `worlds-*`, delete it unopened if
it is there, and say so in the ledger. It is made once now and once more right before G2 is requested, with the code that G2 is asked to freeze.

## 4. Who may open what

- `worlds/sealed/`, the sealed record and the test stores' file are for programs only, until protocol 3.5 (L3) opens them. No person or agent opens them, prints a
  number from them, or works out a test world's draw.
- `worlds/open/arms.json` is the one file that an arm's author reads (protocol 4.8). The other open files hold true parameters, and authors keep out of them.
  Its list `fixed_inputs` keeps the form that `scripts/worlds.py` writes today (`field`, `columns`, `scope`, `value`): `experiments/ppo/run.py` compares every
  training run's held inputs with it (D-0269, D-0416) and refuses to train if they differ.
- `worlds/index.json` is for everybody. Once the worlds exist nobody runs `grep -r` over the whole repository; `git grep` and `rg` skip what git ignores.

## 5. What follows

- T2.6b counts where the cut to Q_max = 64 cases binds (D-0361; nothing is refused or skipped), on train and dev worlds only, right after the writing. Its
  result is with the board before G2 is requested (event 2924). If the cut binds too often, P07 is opened again before G2. `q_max` stands in every world file, so
  all worlds would then be written a second time: a decision, Hari's approval, the same secret part, and the number of writings in the paper (protocol 3.5). This
  is said in advance, so that a second writing is not taken for a repair after the fact (prof-stats, event 3561).
- T2.6a breaks the generator's draw for an edge SKU. T2.6e makes the check of env_spec 5.2 before G2.
- D-0287's two figures and D-0273's check of the Poisson count, by calibration-analyst or run-operator, before attempt 0 plays a dev world (protocol 4.10). D-0273's program is
  `experiments/tests/dispersion_t31.py`, with the world files as its arguments. D-0287's is written with T2.4, before a fitted value is seen.
- T2.12 runs `python -m scripts.worlds --check worlds`.
- After G2 there is no further writing, except under protocol 10.6.
