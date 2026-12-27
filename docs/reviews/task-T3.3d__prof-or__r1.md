<!-- task:T3.3d | reviewer: prof-or | verdict: pass | 2026-12-26T00:20:58Z | S-0445 -->
## Evidence checked
Read only. I ran no Python and no tests (Q-030); test results below are read from registered logs. Percentages and z values marked (jq/awk) are my own arithmetic on the runs' files.

- **Code:** `git diff d06e5c2 e65cf61 -- experiments`, read in full. `git diff --stat e65cf61 main -- experiments src tests uv.lock pyproject.toml` is empty, so main has not moved since the cited runs.
- **Decision order:** D-0298 is ledger event 2599, 2026-12-25T23:10:49Z. Tests-first commit 7965faa is 23:13:52Z and the code commit e8fb34e is 23:21:07Z. The decision came first.
- **R-20261225-231352-299451** (smoke, abf64e4 recorded, exit 1): five tests fail on the old code. The two label tests fail on assertions, the tie test on the old "base index" assertion, and the two section tests because the functions do not exist.
- **R-20261225-234156-861946** (smoke, e65cf61, dirty false, exit 0): 199 passed.
- **R-20261225-234202-66c68d** (dev, e65cf61, dirty false, exit 0, `complete` true, not quick), compared with R-20261225-204937-dc24ec (jq/awk):
  - 39 restricted-DP rows at +2, +4 and +6 in lead_time, and 39 rows here; 0 mismatches in `value`.
  - 0 rows where `value_5x` or `cap_plan_5x` falls.
  - The largest distance of a path mean from its DP value is 2.48 standard errors for the played plan and 2.49 for the 5x plan.
  - `misses` 0 at both budgets.
  - Stated gain as a share of that level's D: 1.58%, 0.48% and 1.06% at +2, +4 and +6.
- **R-20261226-001646-20c9ec** (smoke, exit 0): the criterion is ledger event 2618, 00:15:08Z; the run started at 00:16:46Z. I read `scratch/t33d_check.py` as it now stands in the worktree. It implements that criterion on a key `choose` does not use, and the recorded result meets it.
- **Label split** (jq on `full_size_per_sku` of R-20261225-193607-94c150): 115 exact, 49 restricted, 20 age-blind, 16 age-aware. This matches the 36 = 20 + 16 in the new test's docstring.
- `docs/review_responses/T3.3d-expected.md`, and section 8 of `docs/T3.3_reference_bounds.md` on main. `./h check` printed no line other than PASS.

## Findings
- **Point 1, the label: closed.** Both sites now use the module's `family`, and the tests fail on the old logic. Other uses of a method prefix in `bounds_check.py` already went through `family`. The cited full_size run keeps its old label, and the expected-outcome file says so. The reference note does not quote that metric.
- **Point 2, the tie: closed, and I found no way for a finished run to change.**
  - `value`, `top` and `near` are computed exactly as before. The only change is from `assert len(near) == 1; near[0]` to `min(near)`, which are the same index whenever `near` has one entry.
  - When it has two, the old code raised. The exception is not caught in `refdp` or `bounds_check`, and the runner re-raises it, so no finished episode could have passed through a tie.
  - The choice is sensible for a store: the lower price is the one the constrained regime allows, so both oracles start from the same base index.
- **Point 3, five times the budget: closed.** Every restricted-DP SKU at the three levels is covered, at the oracle's own key. It is reported with standard errors, the planner is unchanged, and the note says the gain is not a distance from the optimum where the 5x plan is still restricted.
- [minor] **The note does not explain its own +4 row.** It prints 105.14 stated against 92.08 (se 4.22) on the paths, which is 3.1 standard errors, and says nothing about it. The explanation is only in `T3.3d-expected.md`. Add one sentence saying that the gap was checked on fresh paths for SKUs 30 and 21, with the run ID and its scratch status.
- [minor] **The note gives the concentration at +2 only.** At +4 and +6, SKUs 21 and 30, both short-life perishables (S = 4 and 3), carry about 76% and 77% of the stated gain. On single SKUs the gain reaches 7.1% (SKU 21, +4), 13.9% (SKU 21, +6) and 9.6% (SKU 30, +6) of the played value. In total it is at most 1.6% of D. Both facts belong in the note: the normaliser moves little, but the oracle's play on those two SKUs at long lead times should not be read as near-optimal behaviour.
- [minor] **The section covers only SKUs where the restricted DP already wins.** SKUs played by age-blind, base-stock or age-aware rules at 1x were not planned at 5x, and some might switch. The acceptance text did not ask for this. The note should say that the table's total is not what 5x BUDGET would add to the whole oracle.
- [minor] **The follow-up script is not in version control.** `scratch/` is ignored by `.gitignore`, so the run's `dirty: false` and commit d76adee do not identify the code that ran. I can say what the file says now, not prove it is what ran. This is acceptable for a scratch check that backs no paper number. If the note cites the result, commit the script or put its text in the ledger.
- [minor] **A broken git ref, outside this task.** `git log --all` stops with "bad object refs/heads/t5 2.1-r2". A ref name with a space looks like a file-sync duplicate, the risk Q-027 describes, but I have not confirmed the cause. The lead should look at it.

## Questions
None that must be answered before this pass.

## Verdict
pass. Each of the three points is closed as the acceptance text asks, on evidence I could trace to registered runs. The new tie rule returns the old index in every case the old code could finish, so no finished run can change. The minors are wording in the reference note, one provenance gap in a scratch check, and a repository fault unrelated to this work. None changes a number or the planner. I did not rerun the tests, and I did not check the lead's figure of 705 passed on the merged tree.
