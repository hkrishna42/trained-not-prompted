# Brief for T2.10: the realism report on the recorded sales

Owner stats-analyst, reviewer prof-stats, gate G2. Starts when T2.6 is closed. Written by the lead on 28 December 2026, before T2.4 has read a sale.
The task text: `./h task show T2.10`. The program and its definitions are T2.10a's and are frozen as `realism` (D-0429). Nothing in them changes for
a result. A change is a deviation, with a decision and a review first.

## 1. Before the run

| Condition | How it is seen |
|---|---|
| T2.4 and T2.6 are closed; `fit`, `realism` and `protocol` are intact | `./h task show`, `./h freeze verify` |
| The count is on record and closed with T2.10a | R-20261228-121759-274aa8 |
| `./h data verify` passes | its output |
| The integrity-auditor's look at the environment, before and after, because the run reads `data/raw/m5` | event 3831, D-0407; a new environment, filled right before |
| No other run is the first fit | see section 3, last point |

## 2. The run

run-operator, from main. `<E>` is the environment, `<FIT>` T2.4's run, `<WORLDS>` the folder of the world set.

```
./h run exec --actor run-operator --arm calibration --kind analysis --task T2.10 --inputs <FIT>,R-20261228-121759-274aa8 -- env -u UV_WORKING_DIR -u UV_PROJECT PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=<E> UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 uv run --locked --no-editable --group figures python -m analysis.realism.report data/raw/m5 results/<FIT> <WORLDS> results/R-20261228-121759-274aa8
```

It prints nothing. If it stops, the task is blocked with the exact error. The paper's own report is made again as an official run in `calibration-v1`.

## 3. What the text says, beside what the program writes

- The held-out comparison is the dev window at the train-and-dev stores, simulated from the selection fit. That window also chose the specification. The
  comparison with the worlds as written is in-sample. The test stores were not compared (event 2887).
- Where the simulator is unlike the data comes first, row by row, before anything that is within the limit. Rows of daily sales, zero days and high days
  come from the same counts: one fault can show in all three, and several rows within the limit are not separate confirmations (event 3366).
- From "not settled" the text draws no conclusion of its own. It gives the row's two rates from the count, as the report does: how often a right
  simulator was called so, and how often one wrong by exactly the limit. They lie far apart for daily sales, zero days, high days and prices, and close
  together for weekdays only. The count's simulated days are independent. If the recorded weeks hang together, a right simulator gets this verdict more
  often, by an amount that nobody knows (prof-stats, round 3 of T2.10a; an earlier form of this line called the verdict "no sign of a fault").
- On simulated sales a right simulator, once fitted, had too few zero days in volume groups 4 and 5 (development sets, event 3838), and in the count
  also in group 3 of `zinb`. The text says so beside those rows, with the count's figures.
- For a light tail in the slowest group the report will say that the calibration's own error is smaller than a tenth of the limit (median over the
  sets). That is true, and a reader will take it to mean that the calibration is not the cause. In the count the passes follow that error from set to
  set (prof-stats, round 3 of T2.10a). The text says so in a sentence marked as added after the count. Its figures come from a registered analysis of
  the count's own tables (`sizes.csv`, `verdicts.csv`), not from the reviewer's recount. The line of a tenth does not move (event 3838).
- Verdicts go by all digits, and a limit is printed rounded. If a printed number lies just inside a printed limit and the real one does not, the text
  names the row (events 4141, 4143).
- Where the withheld look decides a verdict, the row says so itself (D-0436). The text gives no size of it.
- If the caption says that the definitions changed after the first fit, that is looked into before anything is written. The author lists every run of the
  ledger whose command names `analysis.calibration.fit` or its file without `--simulated`, every one that has `--simulated` and fits recorded sales in the
  same line, and every one that asks for `--help` and fits. The report's first fit is held against that list (events 4116, 4140, 4145).
- The no-read statement of T2.10a, and that the count's record left out `--config` (event 4048).

## 4. What may go into git, and when

- The open files wait for Hari's signature on Q-040 (event 3533). Until then they stay in the run's folder on this Mac.
- If `days.items_with_an_unscored_holdout_day` of T2.4 is one to four, they also wait for a ruling of the lead and the integrity-auditor, because the
  report copies the number of scored days (events 4082, 4090).
- The lead looks at the figure first and adds the run to `docs/ops/looked_at_runs.txt`. Nothing in `blobs/` leaves this Mac.

## 5. Closing

A page with a sentence for each of the five comparisons (daily sales, zero days, weekday pattern, price response, high days) that says plainly where the simulator is unlike the data; the run's ID; the freeze's tree; what was
not compared. prof-stats reviews the text against the closed file.
