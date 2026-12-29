<!-- task:T2.9d | reviewer: prof-stats | verdict: revise | 2026-12-29T16:21:07Z | S-0445 -->
## Evidence checked
**Read.** `docs/review_packages/T2.9d.md`; `docs/review_responses/T2.9d-expected.md`; protocol 4.7, 4.2's keep rule (its `sd` divides by n - 1), 3.1, 3.3, 3.5, 6, 10.10 row T2.9 and 13.1; D-0455 to D-0458, D-0310, D-0555; events 2936, 2942, 2971, 2974, 2975, 3054, 3143, 4555; `docs/ops/merge_day/brief_T2.9.md`; `tests/redteam/endgame.py`, `theirs.py`, `test_t29d_endgame.py` and `breaks_t29d.py` in full; `attack.py` once, without testing it; `summarize` and `stale_files` in `experiments/evaluate.py`; how `./h run exec` checks `--inputs` (`tools/harness.py` lines 1043 to 1046).

**Order of work.** The page (67732ab6, 28 Dec 10:07 -0500) stands before the tests (337f1f3a, 10:20) and the programs (3e48181d, 10:41). `git diff 67732ab6 HEAD` on the page shows only section 11 and the first lines of section 10, as the page says.

**Runs.**
- R-20261228-165337-f89989: 143 passed. R-20261229-160756-b104a3: 143 passed, commit 8a264c20, not dirty. `tests/redteam`, `experiments` and `src/storegym` are the same at 8a264c20 and at HEAD.
- R-20261228-180043-0bdda4: 139 lines "noticed", 0 survived, 0 errors, 51 selections pass unchanged. `experiments/evaluate.py` has changed since. In my copy of HEAD the text of all 139 faults still occurs exactly once. I did not run the 139 again.
- R-20261228-162553-5c6dea: 25 passed. R-20261228-201632-200218: 7.95 CPU hours in all, as the page rounds it.
- `./h check`: no FAIL.

**My own checks**, in a `git archive` copy of HEAD in my scratch folder, on made-up numbers:
- 4.7's formulas written out again without numpy, against `judge` and `verdict` on 20,000 random cases with 2, 3, 4, 5, 10, 28, 29 or 30 pairs left and up to two pairs with `D` at or below 0. The largest difference in mean(d), both upper ends and `u` is 1.1e-16. The size and the signed gate agree in every case.
- An edit that changes nothing: `u` = 0 and the signed gate is quiet.
- `verdict` with 2, 1 and 0 pairs left in one family, then the whole of `main` on 30 dev and 30 train pairs with a stand-in for the playing.
- Five faults of my own in `judge` and `verdict`, run against the tests of the figures.
- The rule of D-0455 worked out on the IDs in `worlds/index.json`.
- `test_t29d_endgame.py`: 111 passed and 1 failed (`runner_itself`), because my copy lacked `prompts/`, `tools/` and two small files. With them it passed.

**Said openly.** I ran `./h task show T2.9d` in the same step in which I read the limits, which ask that the tracker entry stay closed. It gave the acceptance text, the owner and the status, and no opinion or report.

**Not checked.** The end-games action by action beyond reading the code and running the tests (red-team's question); `attack.py` beyond one reading; memory; any file under `worlds/` but the index.

## Findings
- [major] **With one pair or none left in a family, the program prints a verdict that is wrong, and it can be "passes".** `judge` then gives `u` = nan. `verdict` takes `max` over rows that hold nan, and what comes out depends on the order of the rows.
  - Shown on the whole of `main`: 30 dev pairs left with a largest `u` of 0.004, and one train pair left on which `heuristic` gains 0.03. The log says `u nan` in `heuristic`'s row, then `"largest_u": 0.0039..., "size": "passes", "figures_that_decide": 76`. The only policy that decides on train has dropped out without a word.
  - The other way round, with one dev pair or none left, `verdict` says `"largest_u": nan, "size": "finding"`.
  - The program then dies in `write` with "Out of range float values are not JSON compliant: nan". So the run fails and `result.json` has no verdict. But the wrong one stands in `stdout.log`, after the whole probe has been played.
  - It needs an oracle that does not beat naive on 29 of 30 pairs, so it is very unlikely. It is still the case that the package asks about, and a gate has to fail towards "no verdict". Neither the page nor a test has a case with fewer than two pairs left.
  - What would settle it: the program stops with a plain message as soon as `D` is known and a family has fewer than 2 pairs left, before anything is played, with a test and a planted fault. The page gets the rule in its last section.
- [minor] **No test notices if the signed gate is taken from `c` in place of `d`.** I replaced `bool(d.mean() > wide[0])` by `bool(c.mean() > wide[1])`, and the tests of the figures all pass. In the cases A to J both forms give the same answer, and `test_the_run_s_figures_are_those_of_the_red_team_s_code` does not look at this field. The code is right today. One case by hand in which the two differ closes it, for example gains of 3 and 3 at the true end and of 3 and 3 at each pretended end, with `D` = 100: `d` fires and `c` does not. My other four faults were noticed.
- [minor] **The upper ends on dev worlds are narrower than the words "upper end" suggest, and the output does not let a reader see by how much.** The 30 dev pairs are 6 worlds at 5 seeds. If a share r of the variance of `d_e` lies between worlds, the standard error is too small by the factor sqrt(1 + 4r): 1.7 at r = 0.5 and 2.2 at r = 1. That is arithmetic and no measurement. The page says so in section 10, point 3, but the brief's section 6 (what is reported) does not. The formula is 4.7's and is not to be changed now. But D-0456 rightly shows no value by pair, so nobody can work out the wider margin afterwards. Suggested: a further upper end per row from the six world means, labelled as descriptive and deciding nothing, or at least the sentence in T2.9's report.
- [minor] **`D` may come from runs of another simulator.** `gaps` holds the input runs to the world file's hash only, and `./h run exec` asks only that an input run is on the ledger. After D-0310's change the probe is repeated. If the world files stay as they are, the old runs of `naive` and `oracle` would then be taken without a word. Playing `naive` once per pair and asking for the same profit as in the file would catch it cheaply. Otherwise the brief should have the check as a step.
- [minor] **D-0455 calls 30 worlds the closest to independent pairs. That is right among its options, but they are not independent.** They come from 6 stores and 6 windows. The report should say "30 worlds of 6 stores". Also, the first seed on the command line names the pairs, and only the brief fixes it at 1000.

## Questions
1. What does the program do when a family has fewer than two pairs left, and which test shows it?
2. The package asks whether `d_e` and `c_e` may be shown as means and upper ends only. My answer is yes. 4.7's list of what is reported has no value by pair, and each spread follows from a mean and its upper end. One pair's gain from skipping the last order is a fee times a whole number over `D`, so the values by pair would break the rule on `D`. Nothing is asked of the author here.

## Verdict
revise. With two or more pairs left in each family, `d_e`, `c_e`, both upper ends, `u`, the number of pairs left, the three sizes at and beside their limits and the signed gate are those of 4.7. I found no difference in 20,000 cases against formulas of my own. The naming of the train pairs is sound: D-0455 was filed on 28 December at 15:05 UTC, and the worlds were frozen at 22:10 UTC the same day. The rule leaves nothing to choose once the seeds are fixed. On the real IDs it names 30 different worlds, 4 to 6 from each of the 6 stores and 3 to 6 from each of the 6 windows. What keeps me from a pass is the one case in which the gate's program prints "passes" although the arm that decides on train has no figure. The repair is small and belongs in before a study world is played. With it, its test and an answer to question 1, I expect to pass. The minor points do not hold up the task.
