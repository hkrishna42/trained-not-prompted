<!-- task:T3.1 | reviewer: prof-or | verdict: pass | 2026-12-28T07:40:14Z | S-0445 -->
## Evidence checked

Read-only, at main 1a10ef9. I judged each condition of my second report from the files, not from the package's table.

**B1.1, the text.** Read in docs/RESEARCH_PROTOCOL.md: 4.10, H4's bullet on H*'s book elasticity, 8.6's sentence beside both elasticity directions, 4.8's memory row, 10.1's `e_c`, 10.10's T3.1 row, 13.5's spoilage clause, the threats row and section 15's row. The points of my 25 December ruling (event 2213) are in:
- 1a, the estimate "does not grow without limit at any level", and still falls for slow SKUs at `s_b` of 1 and below.
- 1b, the 735 is "a gap between two weak policies", with the 2.9 times beside it, in 4.10 and in H4.
- 2, the share under 0.80 beside each median, and the rule for fewer than 20 SKUs.
- 3, the drift as a limit, with its likely cause and the evidence against reading it as proof.
- 4d, the exact-solver caveat, is in T3.1-round2.md section 5.
- 13.5's clause and `e_c` agree with events 2769, 2802 and 2822.

**B1.2, the merge.**
- 3afaadc has two parents, the second c065f84. It is a true merge, not a squash.
- `git diff 74e111f HEAD`: heuristic.py and basestock.py are unchanged since the class I reviewed. plain_hstar.py gained one line.
- `git diff c065f84 HEAD`: the arm files, plain_hstar.py, test_heuristic.py and the comparison scripts are identical to the branch.
- `grep`: `estimation_fallbacks` is gone from experiments, tests, analysis and both frozen documents. `unstocked_sku_days_by_class` is in the runner for every arm. I read the count (`unstocked` in experiments/evaluate.py) and 0d5d950: it does what D-0300 says.

**B1.3, the hash.** D-0368 supersedes D-0254 and names three hashes. The result.json of R-20261228-060206-8df500 and R-20261228-060259-8d9f3d records the same hash for heuristic.py, and the first also for basestock.py. R-20261227-192431-f50fe4 records the same one for plain_hstar.py, and git shows no change since. In the ledger all 47 runs with arm `heuristic` are of kind smoke, so no dev run of attempt 0 precedes the decision.

**B1.4, the runs.** From the ledger and `./h run show`: the seven arithmetic and comparison runs are at 31b57758, clean, exit 0. The tests, R-20261228-072309-7a6631, are at 93acd31d, clean, exit 0, and the log ends "312 passed", the number written down before it in event 3593. I made each comparison again with `diff`, using the page's column lists:

| Run | Against | My result |
|---|---|---|
| R-20261228-060206-8df500 | R-20261225-023730-287b11 | same, 7,000 rows |
| R-20261228-060259-8d9f3d | R-20261225-025624-2c43fe | same, 7,000 rows |
| R-20261228-060450-adf509 | R-20261225-030856-0454d8 | identical files, 7,000 rows |
| R-20261228-060445-0e421f | R-20261225-022832-8a8e30 | identical files |
| R-20261228-060701-77c4a9 | R-20261225-031607-952f3a | identical files |
| R-20261228-060706-0a09df | R-20261225-032626-328cfb | same metrics |
| R-20261228-060711-d00f53 | R-20261225-025919-9ab2fa | same metrics |

**Recomputed with `jq` from the new rows.** At `s_b` = 3, (a) earns 27,962 and (g) 27,227 an episode, a gap of 735. Slow SKUs at `s_b` = 1 go from 1.00 to 0.84 (short) and 0.95 to 0.73 (medium). In the second comparison (g) earns 49,450 against 37,331 for (a). All agree with 4.10.

**M1 and M2.** M1's run and sentence are in, as above. D-0368 binds D-0273's check to this hash: when, by whom, the 10% and 0.80 limits, and what follows.

**The line with no filed review** (weakness 1). `m["refused"] = not (pays or look)` is the exact negation of the condition that guards the order three lines below it, and a non-perishable can never be refused. This verdict covers it. `e_c` does not read `refused`. By 10.1 it reads the second value of `case`, which is right, since a day with only a second look due must not count.

**The simulator after the comparisons.** src/storegym/world.py, params.py and access.py changed after 31b57758 (T2.6c, T4.2d). env.py did not. I read the change to `load_world` line by line: the book and true values are formed as before, and the rest is stricter refusal. I see nothing that would change a row.

`./h check`: every line PASS.

**Not checked.** The guard refuses `shasum`, `git merge-base`, `git branch --contains` and my own Python. I compared hashes through run records and `git diff` instead. I ran no test myself.

## Findings

- [major] J1. **D-0273's check can miss my rule on fewer than 20 SKUs. It does not hold up this pass, and must be settled before the check is run.** `summary` in experiments/tests/dispersion_t31.py joins the SKUs of all worlds, and its `skus` counts SKU-worlds. Protocol 3.5 gives 36 train and 6 dev worlds from 6 stores, so one item at one store can be counted up to 7 times, with a dispersion that is fitted per item-store. Three item-stores could then show as 21 "SKUs" and pass the limit of 20. My rule meant distinct item-stores. The script also prints `revisit_the_count` without regard to that rule. The run must report, by class, the number of distinct item-stores behind the share and behind the median, and the rule of 20 is read on those. The arm does not change.
- [minor] J2. 4.10 and H4 still cite the runs of 25 December, made in a worktree, whose manifests give main's commit and not the code's (Q-025). T3.1-round2.md section 6 and section 5 of the expected page both said that the new ids would replace them. The figures are the same, so nothing is wrong in the text. The paper should cite the runs from main, and the protocol's ids should change at its next amendment. A freeze need not be lifted for this alone.
- [minor] J3. The deliberate breaks (R-20261227-192431-f50fe4: 96 made, 95 caught, none unexpected) stood on round 2's list of repeats and were not repeated from main. The arm, its tests and the plain version are identical to the branch's, so I do not ask for it. The package should have said it was left out.
- [minor] J4. m5 stays open: the two textbook answers (38.68 and 400) come from encyclopaedia pages. The arithmetic is right and meets the acceptance. A textbook citation is wanted before the paper describes these tests.

**Carried forward, not conditions of this pass:** the exact-solver comparison (M4) comes before G3. The drift of slow perishables and the unstocked share are read again in the pilot. If the pilot shows many slow sellers unstocked, I expect to see that before G3 is asked for.

No hint at a wanted verdict in the brief. The package lists its own weaknesses fairly.

## Questions

1. (J1) Who changes the report of the dispersion check so that it gives distinct item-stores by class, and where is it recorded that the rule of 20 is read on them? Needed before that run, not before this task closes.
2. (J2) Where is the pairing of old and new run ids kept, so that the paper cites the runs from main?

## Verdict

pass. I said my verdict would become pass when B1's four steps were done, M1's run and sentence were in, and M2's check was written into the decision. All of that is done, and I confirmed it from the files. The merged arm is the class I accepted, the runs from main repeat every filed figure, and the text states the weaknesses I asked for at their right size. As a baseline this is one a replenishment manager would recognise: (s,S) with critical ratios, stock about to expire taken off the position, expiry markdowns, and an estimate that handles sold-out days. The pass covers the class, its code and its hash. It says nothing about profit on calibrated worlds, since every figure so far rests on assumed rates, and attempt 0 may not play a dev world until D-0273's check has been made with J1 settled.
