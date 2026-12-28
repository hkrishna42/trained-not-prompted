# Brief for T2.4: the fit on the recorded sales

Written by the lead on 28 December 2026 (UTC), before any recorded sale or price was read. It goes to calibration-analyst when section 1
holds, line by line. The acceptance is the task's own (`./h task show T2.4`). Where it says less than the amended plan, the plan governs
(D-0081): env_spec 5, protocol 3.5, 8.2, 13.1 and the rows T2.4 and T2.5 of 10.10.

## 1. What the lead shows in a ledger note before the first run that reads `data/raw/m5`

| Condition | Shown by |
|---|---|
| both texts approved and in force | Hari's two events; freeze `protocol` version 2, or 3 once the supplement is in force; `./h freeze verify` |
| the margin band is on record | D-0107, D-0158 |
| the search for the retailer's own gross profit rate is closed | D-0122, D-0123 |
| the secret part of the world key is drawn, **after the freeze of the next row**, its SHA-256 stands in a decision, and the ledger with it is pushed (D-0309, event 2949; order: integrity-auditor, event 3568) | the decision; `git ls-remote` |
| T2.4a, T2.6c and T2.3e are closed and on main; one decision freezes fitting code and generator in the words of event 2888, point 7 | the decision. It names the sha256 of `src/storegym`'s world.py, env.py, params.py and assign.py, of `configs/params/operating_t25.json`, `uv.lock`, `scripts/check_param_file.py`, `scripts/worlds.py`, `scripts/draw_secret.py`, `analysis/__init__.py` and `scripts/__init__.py` (D-0406), git's tree ID of `src/storegym` (event 3910), both hashes of `analysis/calibration` (`code.tree`, which the runs' records carry, and git's tree ID; event 3606), the runs made again at these hashes (T2.4a's and the generator's own tests), and event 3349 on `s_i` |
| T2.10a is closed, and its count over 600 simulated sets is made | its review; the run |
| T2.4c is on main: `analysis` and `scripts` are packages of their own, so nothing of the same name in the environment plays in their place (D-0406) | its review |
| the raw files are the registered ones | `./h data verify` |
| nothing that git hides plays in place of our code | the integrity-auditor's look at the checkout and at the run's environment, with the three commands of D-0395 as event 3831 gives them, in a ledger note; made again after the run |

### The draw of the secret part

run-operator makes it once, from the top folder of the main checkout, after the freeze and before T2.4's run. It is never tried first: the trial
would be the draw. `E0` is a new folder, filled and looked at as `E` in section 2:

```
./h run exec --actor run-operator --arm world-secret --kind dev --task T2.6 -- \
    env -u UV_WORKING_DIR -u UV_PROJECT PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=E0 UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 \
    uv run --locked --no-editable python -m scripts.draw_secret
```

This takes the place of the command in event 3576 and of the one in the script's own head, which are older than D-0407 and lack the three
variables or two of them (test-engineer's review of T2.4c, finding 1). `-u UV_WORKING_DIR -u UV_PROJECT` is D-0414's: with one of them set in
the shell uv would play another folder's code. Nobody opens `world-secret.txt` or prints it; the run's log and record have
its SHA-256 only.

## 2. The run

run-operator makes it from main, with the command that calibration-analyst gives it. `E` is a new folder. Right before the first run it is filled from
uv.lock (`env UV_PROJECT_ENVIRONMENT=E UV_NO_EDITABLE=1 uv sync --locked --no-editable`), and then the auditor makes its look at it, the two `.pth` files
included (D-0407, D-0414):

```
./h run exec --actor run-operator --arm calibration --kind dev --config configs/params/operating_t25.json --task T2.4 -- \
    env -u UV_WORKING_DIR -u UV_PROJECT PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=E UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 \
    uv run --locked --no-editable \
    python -m analysis.calibration.fit data/raw/m5
```

Without `PYTHONPYCACHEPREFIX` Python could play a stale compiled file in place of the source while the record names the source's hash
(integrity-auditor, event 3568). The two empty variables keep a file out that the shell's own settings would let play (event 3885). All stand inside the
command, so that the ledger records them.

Then `scripts/check_param_file.py` on its `blobs/parameters.json`, as a registered run too. A run that fails is reported with `./h task block`
and its exact error. Nothing in the code, a rule, a limit or `s_i` changes after the read without a decision and a deviation (protocol 12).

## 3. Who may open what

- `result.json` and `stdout.log` hold pooled figures only. The lead runs the item check before they are committed.
- Before `result.json` goes into git, calibration-analyst, the lead and the integrity-auditor look at two of its numbers.
  `days.items_with_an_unscored_holdout_day` says how many items stand behind `holdout_checks.days` and the candidates' `holdout_days`;
  `inputs.prices_not_in_whole_cents` counts price records that could all be one item's. If the first is one to four, or the second is not 0, the file
  stays out of git until the lead and the auditor have ruled (D-0409, D-0411, event 3917). `share_off_reference` closes by itself since D-0411.
  The realism report (T2.10) copies the number of scored days, so if the first is one to four its open files wait for the same ruling (event 4082).
- `blobs/` stays out of git and lies directly in the run's folder (event 3019). calibration-analyst may read `parameters.json`, `estimates.json`,
  `weak_estimates.json`, `skus.json` and `result_with_small_groups.json` to find a fault. No value of a single item goes into a page, a note, a
  message or a commit, and none of a group with fewer than five items (D-0307, D-0329).
- `blobs/test_store_parameters.json` is for programs. No person or agent opens it or prints a number from it (V6). The run's record gives its path,
  so that the audit can search for it (event 2949).
- Nobody works out a world key, a hash or a draw for a real store.
- If 21 items or fewer are chosen (50 are expected; fewer is a deviation), calibration-analyst looks before the commit whether
  `sources_counted_again` tells what a group of one to four items does (event 3606).
- If fewer than 33 are chosen, a shelf-life class has fewer than ten items. Then no `episodes.jsonl` of a drawn world goes into git until D-0442,
  point (4), is met. The lead reads the number in the open record before any arm plays a drawn world.

## 4. What the report says (`docs/calibration_report.md`, every figure from a run)

- What protocol 10.10 asks of T2.4, and env_spec 5.3 item 6: a decision that names the selected specification, with the scores, the fits, the share of
  suspect days and the source counts.
- The five points of event 3361: what suspect runs do to the zero shares and dispersions; the criterion on `s_i` that failed, as simulated and as a hard
  case on purpose, with "this is no lower bound" beside its coverage; errors and not the number of checks passed; what a floor of omega does not prove;
  which way too small an `s_i` leans.
- The six points of event 3349 for the board at G2, with its warning on the clustered error.
- From the reviews of T2.4a (events 3901 and 3906): the study of `s_i` is cited from its run on main, with its standard errors and its numbers of
  departments, and the criterion that it fails comes first. Wherever the list of deliberate breaks is cited, the number of tests that were red
  without a break stands beside it. The operating values were written under env_spec 1.3.1 and protocol v1.5.8, and the fit is made under the
  amended texts; no value of the 48 rows changed.
- If the open record leaves out a number that env_spec asks for, because one to four items stand behind it (the suspect share by class, the lasting share at a level,
  the corners by source, the distribution of the static gain over list), the report says so and why, and the deviations table (T7.1a) gets a row (D-0409). The days and
  the expected units of the largest lift at deep discounts (5.3, item 6) are left out in every case, because they are one item's (D-0329), so that row is needed
  anyway (event 4122). If the corners of the `data` SKUs are closed, the report still gives the answer of the 10% test and the number of SKUs with a corner
  (prof-stats, event 4093).
- `price_variation` leaves out the items whose price never moved on a fitted day, so with every such figure stands "of the items whose price moved on a
  fitted day, <n> of <items in the department>"; where <n> is left out for a small department, `items_with_no_own_estimate` over all items stands
  instead. A share printed as 0.0 beside five or more items means less than 0.0005 and not none. In `days` and `share_off_reference` none is `items` 0. In
  `lasting_share_at_level` and `corners`, `items` counts every item there, and none is `by_kind.lasting.items` or `by_kind.corner.items` 0 (prof-stats,
  event 4093; calibration-analyst, event 4104).
- **What T2.4's own run cannot give:** corners, static gain, truncated masses and the sizes of `s_i` and of the loadings stand in worldcheck's record
  only, which needs T2.6's worlds. The report gets them then, before G2 (env_spec 5.2; event 4104).
- The truncated masses only as env_spec 5.2 prints them, in per cent and rounded: with all their digits the smallest and the largest give the `s_i` of
  two SKUs (integrity-auditor, event 4091). worldcheck's record gives them as fractions of 1 with all digits, `scripts/worlds.py` in per cent, so a
  script converts and rounds them (event 4104).
- The number of drawn SKUs (D-0334), and how large the fitted dispersions, `s_i` and loadings are, because D-0270 and D-0273 rest on assumed ones. No
  open record gives the size of the dispersions, only how many item-stores lie at the floor and at the ceiling: a small script in a registered run
  reads the closed parameter file and prints pooled figures of groups with five items or more (event 4104, D-0329).
- **Slow sellers (D-0445, its text holds; readings in event 4203).** On simulated sets with known sizes the fit gave slow sellers dispersion sizes that
  are too large. The report gives the sizes of both fits side by side, the trigger of point 3 with its shares, and the sentence of point 6 beside every
  use of the sizes. If the trigger fires, calibration-analyst tells the lead at once; it does not say which fit is right. The second count of D-0287's
  class goes to the lead and prof-or only. **Before the report goes to prof-stats** (point 8): the table of section 5 of T2.4-expected.md with
  standard errors and stockouts for each set, and a simulated set with sizes of 0.2 to 0.6, both from runs on main.
- **Two signs that a ruling of D-0304 was wrong; only this fit can show them** (its last section, with event 2849; event 4122). First, a mean pairwise correlation of
  the level estimates above 0.1 in some store and department (E3; `level_correlation`, `largest`). Second, a largest observed lift near 8 at 0.50 to 0.70 of the
  reference price (E5; `deep_discounts`, `largest_lift`). The report gives both figures beside their limits, whatever they are. If a sign is there, calibration-analyst
  tells the lead at once, and prof-stats and prof-or see it before T2.6 writes a world. For a department that the open record closes, calibration-analyst looks in the
  closed file, and the answer goes to the lead and the integrity-auditor and into no open file. Nothing in the fit changes for this without a decision and a deviation.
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
