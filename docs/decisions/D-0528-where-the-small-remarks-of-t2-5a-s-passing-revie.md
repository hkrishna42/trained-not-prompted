# D-0528: Where the small remarks of T2.5a's passing review go: T3.8 gives S9's number of SKUs that a case of 12 leaves unprofitable, T7.1 the wording of the check

- Date: 2026-12-28T21:44:13Z
- Actor: lead
- Session: S-0445
- Task: T2.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or passed T2.5a with six minors (docs/reviews/task-T2.5a__prof-or__r1.md). e is done: the closing evidence names the registered test run. f, the first run's folder that is untracked and not ignored: the item check and the push check refuse it by docs/ops/kept_out_runs.txt; a line in .gitignore is Hari's and goes into the next batch of questions.

## Options considered

(1) count now what a and question 2 ask for (margins at 0.25; SKU-worlds that fail at their own mean demand); (2) no further count, with the limits said where the check is cited, and c's number in S9's report

## Decision

(2). The paper says that the check was made at the calibrated margins, at the chain's mean sales rate and with steady demand, and points to 13.5's write-off rate and unstocked share. It quotes neither ratio as agreement with the source. S9's report gives the number of perishable SKUs that fail the test at a case of 12.

## Why

The 20% rule reads the nominal cell at the fit's margins, so neither count could move P42, and a would be one more read of the closed parameter file. What played episodes write off and leave unstocked says more about demand that varies than a second count of the same formula.

## How we would know it was wrong

T2.8 or the pilot shows a write-off rate or an unstocked share that cannot be read without knowing how many SKU-worlds fail the test; then the count is made on the open worlds
