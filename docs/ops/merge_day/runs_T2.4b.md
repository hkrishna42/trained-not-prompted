# T2.4: the runs before the calibration report

T2.4: six runs from main at 852e41f54100748fc3a7f011a26fac091e4c403b, for the calibration report. Until you report, nothing under
src, experiments, analysis, tests, scripts or configs changes on main. I may commit records and pages, so HEAD can move under docs,
results and harness.

Before the first: branch main, HEAD as above, nothing uncommitted under your paths and tests, `./h check` without FAIL, your look at
the environment E = /private/tmp/claude-501/s/266707906230/scratchpad/run-env-t24 (the look of D-0395 as in the earlier runs of
T2.4; storegym is installed anew at the first start, so look after that start's end too).

Each command is

    ./h run exec --actor run-operator --arm calibration --kind dev --task T2.4 [--inputs ...] -- env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=/private/tmp/claude-501/s/266707906230/scratchpad/run-env-t24 UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 nice -n 10 uv run --locked --no-editable python -m <program>

1. `tests.calibration.erratic_t24 erratic --jobs 1`
2. `tests.calibration.erratic_t24 erratic-stockouts --jobs 1`
3. `analysis.source_counts results/R-20261228-151524-51529e`, with `--inputs R-20261228-151524-51529e`
4. `tests.calibration.gaps_t24 gaps-random --jobs 1`
5. `tests.calibration.gaps_t24 gaps-low-price --jobs 1`
6. `tests.calibration.sizes_t24 results/R-20261228-121930-0868f9 results/R-20261228-122040-1b68bc results/R-20261228-122224-b03d12 results/R-20261228-122345-c76fe4 results/R-20261228-124619-500c8e results/<1> results/<2> results/<4> results/<5> --written results/R-20261228-124045-00b610`,
   with `--inputs` and all ten run IDs

One after another in E: every start may install storegym anew, and two at once in one environment must not. Runs 4 and 5 are made
ONCE each, whatever comes out (D-0477): if one ends with exit 0, it stands; if one ends with an error, stop and write to the lead
before anything is repeated. Run 6 starts only after 1, 2, 4 and 5 have ended with exit 0.

Compare runs 1 and 2 with the analyst's earlier trials R-20261228-151707-087ea0 and R-20261228-151843-07b830 (plain cmp or diff on
result.json, true_values.json and blobs/fit/result.json; differences in commit, paths and times are expected, no others).

Run 3 reads the closed files of the recorded fit. Open nothing under any blobs/ of R-20261228-151524-51529e, and print run 3's
result.json nowhere: tell the lead only its exit, its hash and that it is there. The integrity-auditor looks at it before it goes
into git.

Report: IDs, exits, start and end, commit, dirty, hashes of each result.json, both comparisons, the looks before and after,
`./h check` at the end. Read the values of 4, 5 and 6 out to nobody but the lead, and draw no conclusion from them.
