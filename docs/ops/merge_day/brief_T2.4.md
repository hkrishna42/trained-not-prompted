# Brief for T2.4: the fit on the recorded sales

Written by the lead on 28 December 2026 (UTC), before any recorded sale or price was read. It goes to calibration-analyst when section 1
holds, line by line. The acceptance is the task's own (`./h task show T2.4`). Where it says less than the amended plan, the plan governs
(D-0081): env_spec 5, protocol 3.5, 8.2, 13.1 and the rows T2.4 and T2.5 of 10.10.

## 1. What the lead shows in a ledger note before the first run that reads `data/raw/m5`

| Condition | Shown by |
|---|---|
| both texts approved and in force | Hari's two events; freeze `protocol` version 2; `./h freeze verify` |
| the margin band is on record | D-0107, D-0158 |
| the search for the retailer's own gross profit rate is closed | D-0122, D-0123 |
| the secret part of the world key is drawn, **after the freeze of the next row**, its SHA-256 stands in a decision, and the ledger with it is pushed (D-0309, event 2949; order: integrity-auditor, event 3568) | the decision; `git ls-remote` |
| T2.4a, T2.6c and T2.3e are closed and on main; one decision freezes fitting code and generator in the words of event 2888, point 7 | the decision. It names the sha256 of `src/storegym`'s world.py, env.py, params.py and assign.py, of `configs/params/operating_t25.json`, `uv.lock`, `scripts/check_param_file.py`, `scripts/worlds.py` and `scripts/draw_secret.py`, both hashes of `analysis/calibration` (`code.tree`, which the runs' records carry, and git's tree ID; event 3606), the runs made again at these hashes (T2.4a's and the generator's own tests), and event 3349 on `s_i` |
| T2.10a is closed, and its count over 600 simulated sets is made | its review; the run |
| the raw files are the registered ones | `./h data verify` |
| nothing that git hides plays in place of our code | the integrity-auditor's look at the checkout and at the run's environment, with the three commands of D-0395 as event 3831 gives them, in a ledger note; made again after the run |

## 2. The run

run-operator makes it from main, with the command that calibration-analyst gives it:

```
./h run exec --actor run-operator --arm calibration --kind dev --config configs/params/operating_t25.json --task T2.4 -- \
    env PYTHONPYCACHEPREFIX=<a new, empty folder> UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 uv run --locked --no-editable \
    python -m analysis.calibration.fit data/raw/m5
```

Without `PYTHONPYCACHEPREFIX` Python could play a stale compiled file in place of the source while the record names the source's hash
(integrity-auditor, event 3568). It stands inside the command, so that the ledger records it.

Then `scripts/check_param_file.py` on its `blobs/parameters.json`, as a registered run too. A run that fails is reported with `./h task block`
and its exact error. Nothing in the code, a rule, a limit or `s_i` changes after the read without a decision and a deviation (protocol 12).

## 3. Who may open what

- `result.json` and `stdout.log` hold pooled figures only. The lead runs the item check before they are committed.
- `blobs/` stays out of git and lies directly in the run's folder (event 3019). calibration-analyst may read `parameters.json`, `estimates.json`,
  `weak_estimates.json`, `skus.json` and `result_with_small_groups.json` to find a fault. No value of a single item goes into a page, a note, a
  message or a commit, and none of a group with fewer than five items (D-0307, D-0329).
- `blobs/test_store_parameters.json` is for programs. No person or agent opens it or prints a number from it (V6). The run's record gives its path,
  so that the audit can search for it (event 2949).
- Nobody works out a world key, a hash or a draw for a real store.
- If 21 items or fewer are chosen (50 are expected; fewer is a deviation), calibration-analyst looks before the commit whether
  `sources_counted_again` tells what a group of one to four items does (event 3606).

## 4. What the report says (`docs/calibration_report.md`, every figure from a run)

- What protocol 10.10 asks of T2.4, and env_spec 5.3 item 6: a decision that names the selected specification, with the scores, the fits, the share of
  suspect days and the source counts.
- The five points of event 3361: what suspect runs do to the zero shares and dispersions; the criterion on `s_i` that failed, as simulated and as a hard
  case on purpose, with "this is no lower bound" beside its coverage; errors and not the number of checks passed; what a floor of omega does not prove;
  which way too small an `s_i` leans.
- The six points of event 3349 for the board at G2, with its warning on the clustered error.
- The number of drawn SKUs (D-0334), and how large the fitted dispersions, `s_i` and loadings are, because D-0270 and D-0273 rest on assumed ones.
- Suspect departments: if a department is small, whether two open records together tell one item's label (integrity-auditor, second review).

## 5. What goes to Hari as a question before G2

- Fewer than half of the SKUs are `data`, on the first count or on the one that takes out those resting on their department (env_spec 5.2, D-0036).
- More than half of the drawn SKUs rest on their department, or a department with drawn SKUs has omega at its floor (event 3361). The ledger is public:
  if that department has one to four items, the question names neither the department, nor its size, nor the reason (event 3606).
- One to four drawn SKUs: then T2.6 waits for the answer (D-0334, event 3244).
- More than half of the perishable SKUs have no price level below list (env_spec 6), or more than 5% of the item-stores lie below `k_min` (D-0157, D-0163).

## 6. After it

prof-stats reviews. T2.5a's share check comes next and closes before T2.6 writes a world (protocol 10.1). The author of `pto` gets no fitted dispersion
and no true parameter; only the two figures of D-0287, worked out by calibration-analyst or run-operator before attempt 0 plays a dev world.
