<!-- task:T2.5a | reviewer: prof-or | verdict: pass | 2026-12-28T21:43:16Z | S-0445 -->
## Evidence checked
Read-only: no program of the lab was run and nothing under a run's blobs/ was opened. I did not recompute the four cells from the closed parameter file. They rest on my reading of the code, the tests and the hashes.

- **Contract.** `./h task show T2.5a`; env_spec 7.1 and 15.3 (P22, P33 to P38, P42), L19; protocol 10.10 (row T2.5a), 13.1, 13.5 and 7.5 (S9); D-0114, D-0115, D-0453, D-0490; the expected page, all six sections.
- **The run, R-20261228-162110-fc083d** (`./h run show`, its result.json). Kind analysis, commit 736db3d1, dirty false, exit 0, input run named. Its parameters_sha256 (53c7e7ca...) is the hash that the fit R-20261228-151524-51529e recorded for its parameter file at its run_end (event 4292). Record: 30 perishables; cells 0, 0, 1, 0 of 30; rule not fired.
- **The first run, R-20261228-151901-1a9cca.** Same parameter hash, same four cells, same rule answer, same case-pack quartiles, same table by class and volume group. So D-0490 changed the form only, as claimed.
- **The program, line by line** (analysis/p42_share.py), with storegym.assign, storegym.params.assign_params, fit.summary, fit.choose, rules.source_of and m5.choose_items.
  - The test is min(1, mu S / n) at or below 1 - g, equality counted as failing, on perishables only, with a strict "above 0.2" on the nominal cell. This is env_spec 7.1 and protocol 10.10.
  - mu_bar is P22: the mean over train-and-dev stores and train windows, of items listed throughout.
  - The margin is T2.4's: 1 / b_hat, or the band edge.
  - "SKU position" is the order of a hash of the item, so it does not depend on sales, as D-0115 wants.
  - The rule reads unrounded values; `nearest` and `round` touch printed figures only.
- **Same rules in the worlds.** scripts/worlds.py (base_worlds) calls the same assign.case_packs and assign.shelf_lives on the same mu_bar, classes and rows. What was checked is what T2.6 will write. T2.6 is still todo, so the order of protocol 3.5 is kept.
- **Input C, by hand.** I redid the lives (7, 6, 5, 4, 3 and 21, 19, 16, 13, 10), the packs and the nominal cell. SKUs 0, 1, 2 and 6 fail, 8 does not: 4 of 10. The tests assert these values, the exact-20% case and the exact-cover case.
- **Tests of the present version.** R-20261228-170740-5cf942: all of tests/calibration, 593 passed, commit 51169ca2, clean. `git diff --stat` from 51169ca2 to the check's commit 736db3d1, and to HEAD, is empty for the program, its tests, src/storegym and analysis/calibration.
- **Events** 4337, 4340, 4470. **`./h check`:** C0 to C16 all PASS.

## Findings
No blocking and no major finding.

- **The acceptance is met.** A registered run from a clean main reports the share with the inputs that the text names. It is 0 of 30 in the nominal cell, against a limit of 20%. P42 stays, and no decision to revisit it is owed.
- [minor] **a. How far the answer leans on the margin band can be bounded, and it is nearly robust.** The package says rightly that the margin is mostly our assumption (weakness 5), but gives no range.
  - From the printed quartiles and the rank rule alone, I worked out the worst case, every perishable at the lowest margin of the band, 0.25. At most 4 short-life and 3 medium-life SKUs could then fail, so at most 7 of 30.
  - The rule needs 7 to fire. So the band alone could bring the share to the limit's edge at the very most, and not far past it. This is an upper bound and not a count.
  - One exact count at margin 0.25 would close the point. It would be a new, labelled report and could not move P42 under the protocol.
- [minor] **b. The test is necessary and not sufficient, and "0 of 30" must not be read as "every perishable is worth stocking".**
  - It takes demand as a constant rate, orders one case at a time and uses the mean over six stores. Random demand spoils more than this, and a slow store sells less than the mean.
  - The figure that a practitioner would ask for is protocol 13.5's: the write-off rate by class, and beside it the share of SKU-days left unstocked. Wherever the paper cites this check, it should say "at the chain's mean sales rate and with steady demand" and point there.
- [minor] **c. S9's smallest case of 12 is not only a cost level.** From the same public figures, at least 4 of the 15 short-life SKUs fail this very test at a case of 12, even at the highest margin of the band, 0.45. In that variant part of the assortment cannot be stocked at a profit at list, so a policy that declines to stock gains for that reason. S9's report should give the number of such SKUs beside the ranking.
- [minor] **d. The two ratios differ from the source, and I accept that.**
  - Case pack 2.1 against 1.47: ours is an unnormalised ratio of means, and a few fast sellers with large packs pull it up. At the source's medians the rule gives 4 where fruit and vegetables have 6, so the floor is not too generous there.
  - Shelf life 0.49 against 0.60: ours pools both classes, while the rule gives 0.59 and 0.58 within a class (D-0115). Fast sellers with shorter lives make the check harder for them, but their cases turn over quickly.
  - I agree with D-0453's readings (a), (d) and (f). Neither ratio should be quoted as agreement with the source.
- [minor] **e. Weakness 6 of the package is out of date, in the work's favour.** It says that the present version was tested only outside the ledger. R-20261228-170740-5cf942 is a registered, clean run of these tests on the same code. The closing evidence should name it in place of the trial R-20261228-145512-74d15d.
- [minor] **f. The first run's folder is untracked and not ignored.** Event 4470 warned that a `git add` of everything would take in a record that must stay out. The lab's own closing routine is `git add -A`. This needs a guard and not a memory. If the route is .gitignore, it is Hari's to change.
- **On the brief.** It pointed to the package and hinted at no verdict. The package states its weaknesses openly. The order of run and task start (weakness 2) does no harm: the input's hash is unchanged since T2.4 passed.

## Questions
For the record; none is a condition of this pass.
1. (a) How many perishable SKUs fail in the nominal cell with every margin at 0.25? If it is not counted, will the paper say that the check was made at the calibrated margins only?
2. (b) Can T2.8 or the pilot count, on open worlds, the SKU-worlds that fail the test at that world's own mean demand?
3. (c) Who adds the number of SKUs that fail at a case of 12 to S9's report?

## Verdict
pass. The acceptance text is met, and P42 (perishables 4, non-perishables 12) may stand for the worlds that T2.6 writes. The program computes the test that env_spec 7.1 defines, with the mean sales, margins, packs and lives that the world generator itself will use, and the 20% rule reads exact numbers. The nominal share is 0 of 30. Taking shelf life out of the sales order moves it to 1 of 30, and even the lowest margin of the band could not take it beyond 7 of 30. A case of 4 is the fresh median of the one verified source, so it is a floor that a replenishment manager would recognise. What remains is how the result is worded and what is reported beside it. This pass does not carry over if the parameter file, P33 to P37, P42 or the margin band changes: the check is then run again.
