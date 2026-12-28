# The next runs from main (lead, 28 December 2026)

The four merges are made. Run-operator makes A, B and C, in this order; nothing else changes the checkout's code meanwhile.

Runs from main after the three merges (lead, 28 December). Run-operator, in this order; nothing else may read or change the checkout's code meanwhile.
A. T2.4's two runs: rec/brief-t24-v4.md, as it stands.
B. T3.3e and T3.7e, with the commands of section 10 of docs/review_responses/T3.3e-expected.md, word for word:
   1. tests/test_keep.py and analysis/tests/test_pilot_runs.py (--task T3.3e)
   2. all of analysis/tests, once, for both tasks (--task T3.3e)
   A and B.1 may go side by side in environments of their own, B.2 after A. The expected counts stand in the packages; read them only after the runs have ended.
Report: run IDs, start and end, exit, commit, dirty, the last line of each log. Nothing of A's records is printed or quoted.

C. T3.5c, second round: its runs 1, 2, 7 and 9 again, with the commands of sections 4 and 5 ("Second round") of docs/review_responses/T3.5c-expected.md, word for word. Expected: 218 passed; 115 caught with 40 selections. After T3.5b's merge runs 1, 2 and 4 once more.

## A in full

T2.4, the fourth version of the calibration report: two runs, in this order, in environment E (run-env-t24). Start them when the lead has written that e18d46f1b442f16800ce7f497a9a46b021b68d1f is on main. No recorded sale is read. Rules as always: clean code paths, the look before and after.

1. The counts:

./h run exec --actor run-operator --arm calibration --kind dev --task T2.4 --inputs R-20261228-151524-51529e -- env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=/private/tmp/claude-501/s/266707906230/scratchpad/run-env-t24 UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 nice -n 10 uv run --locked --no-editable python -m analysis.source_counts results/R-20261228-151524-51529e

2. The report, right after it if it ended with exit 0. Put the ID of run 1 in place of RUN-1 and keep the order of the inputs:

./h run exec --actor run-operator --arm calibration --kind dev --task T2.4 --inputs R-20261228-151524-51529e,R-20261228-152748-1bfa7a,RUN-1,R-20261228-161108-4a0754,R-20261228-122536-557ff5,R-20261228-121930-0868f9,R-20261228-122040-1b68bc,R-20261228-122224-b03d12,R-20261228-122345-c76fe4,R-20261228-124619-500c8e -- env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= UV_PROJECT_ENVIRONMENT=/private/tmp/claude-501/s/266707906230/scratchpad/run-env-t24 UV_NO_EDITABLE=1 OMP_NUM_THREADS=1 nice -n 10 uv run --locked --no-editable python -m analysis.calibration_report --decision D-0469

Do not print or quote what the two write: the integrity-auditor reads both records before they go into git. Report the IDs, exit codes, commit, clean or not, start and end, and the SHA-256 of result.json (both) and of calibration_report.md (the second).
