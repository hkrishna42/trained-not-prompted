<!-- task:T2.6c | reviewer: prof-stats | verdict: revise | 2026-12-28T05:09:13Z | S-0445 -->
## Evidence checked

**Read, in `/Users/hari/code/retail-sim/.claude/worktrees/agent-a5346290afb018d94` at `9907dbb` (`git status --short`: nothing):**
- `git diff e4e2033 9907dbb -- scripts/worlds.py scripts/draw_secret.py`, whole, and `scripts/worlds.py` from line 50 to its end. `git diff --stat` over `src` shows no change.
- The author's answers, `docs/review_responses/T2.6c-round1.md`, and the start of `T2.6c-gaps.md` 2.14.
- Tests: the refusals file (its list of cases, and lines 297 to 500 whole), the stale-install test in `test_gen_who.py`, `test_gen_chain.py` whole, the changes to the record, level, file and world tests, and the added case in `4180741` (`git show`).
- What the generator now demands, against what the fit writes: the reads in `analysis/calibration/fit.py` 447 to 486, its envelope (503 to 518, 717, `rules.envelope`), `refuse_stale_files` (789 to 799), the constants of `m5.py` and `rules.py`, and rows P01, P02, P08, P21 and P37 of `configs/params/operating_t25.json`.
- `storegym/world.py` (`check_world`, `load_world`, `moved`); D-0334, D-0337, D-0340; events 3176, 3244, 3354, 3370, 3383, 3393; protocol 3.5 in `t29b-check6-ab`.

**Ran:** `./h check`: 16 lines, all PASS. `./h run show R-20261228-044429-6ff282`: a trial (`mock: true`), whose log ends "459 passed in 54.18s". It is not citable, and I use it only as a sign that the suite runs.

**Could not run:** I tried pytest once, on `test_gen_refusals.py` with the environment that the package names. The guard refused it and I left it there. So the 460 passed, the 186 breaks, the 16 faults put into `base_worlds`, the rehearsal's 3,209 passed and "no world changed" are the author's, test-engineer's and the lead's figures. I have not confirmed them. No file under data/raw was opened, and no key, hash or draw was worked out.

**My round 1 findings, each against the code:**

| Round 1 | Now | How I checked |
|---|---|---|
| Blocking: points 1, 2 and 6 ask a plan | Closed | See below |
| Blocking: the cited run from main | Open | It does not exist |
| Major: a stale installed simulator | Closed | `may_write` calls `fit.refuse_stale_files` before anything is built, for `--out` and `--against`. It compares every .py file of the imported package with `src/storegym`. The test adds a line to an installed copy, in real processes, and expects exit status 2 and the file's name |
| Major: `price_hist` at [5, 5] | Closed | The entry is there, at 1.0 on all H columns. The new test plays the open worlds of the kit whole and asks both ways: nothing constant is unlisted, and nothing listed moves |
| Major: rules without a test | Closed | 18 of the 19 have a test, by the table in the answers. Rule 18 (non-perishables in `shelf_life_pairs`) is excused in writing: the words leave it open and it moves no world. The signal handler's rule has its test in `4180741` |
| Minors: typed-in rows, first days, envelope against sources, SciPy | Closed | See below |

**The split test.** The store comes from the ID, the days from `start_date` and T, the family from the world, and the draws from `elasticity` and `log_base`.
- Point 1 asks the store's role, the family against the folder, days shared at one store, and keys.
- Point 2 takes the gaps from the days found, and wants exactly the expected number of windows in each split.
- Point 4 now ties `log_base` to the first day in the ID, and point 2 ties `start_date` to that same day. So the days a world names and the days its demand was built for cannot part.
- A store-window that the file lacks gives NaN, and the comparisons then fail, as they should.
- Each of points 1, 2, 3, 4 and 6 has at least one case that puts the fault into the worlds and keeps the inputs right. Point 5 is about reads, and has its cases there.

**Would the new refusals stop a right run?** I looked for that, since T2.6 runs once.
- The fit's eight reads start and end exactly where the table wants them.
- The five typed-in rows equal the study's operating file.
- An envelope end is null only when no SKU is drawn. An infinite end is written as 0, which the generator reads as infinite.
- The chain test feeds the fit's own files, with the study's operating file, through the generator.

**No number of a world changed by this repair.** The diff does not touch `normals`, `calendar_effects`, `base_worlds`, `value_at`, `label` or `levels`, or the lines of `build` that make the moved worlds. My round 1 trace of those parts therefore still stands.

## Findings

- [blocking] **The cited test run from main does not exist.** The acceptance asks for it, and it has to follow Hari's approval and the merge. This is the order of work and no fault of the code. It is the only thing I hold against a pass.
- [minor] **The split test does not compare the unit cost.** Point 4 holds list price, dispersion, zero share and demand level against the file of the world's role. Case: a slip that takes the cost from the other fit's list price, beside the right list price, passes point 4, and passes `check_world` whenever the cost is not above list. `test_the_book_cost_is_rounded_with_a_half_cent_up` would catch it on the kit, so the code is covered. T2.6's own set is not asked. One more entry in `as_fitted` would do it.
- [minor] **"Worked out apart from base_worlds" is true of the join and not of the calendar effects** (`as_fitted`). Both call `calendar_effects` and both use `fit.MIDDLE`, so a fault there passes point 4. The chain test compares the open worlds with T2.4a's own formula, so I ask for no change beyond the docstring.
- [minor] **`test_a_world_with_the_other_fits_numbers_is_refused` does not ask for the point.** It wants a world's name and one of several words, so a refusal by another rule would pass it. "point 4" in the pattern settles it.
- [minor] **The expected count in event 3383 is out of date.** It says 865 passed, 459 of them in `tests/worlds`. With `4180741` it should be 866 and 460. The number should be corrected in the ledger before the run, so that it is still a prediction.

## Questions

1. After the merge: is `git diff 4180741 <merge commit>` empty for `scripts/worlds.py`, `scripts/draw_secret.py`, `src/storegym` and `tests/worlds`? If not, which lines differ, and why?
2. Does anything that Hari changes in the texts touch env_spec 5.2, 8, 10, 12 or 13, or protocol 3, 8.1 or 8.2? If so, which lines of the generator follow it?

## Verdict

revise, for the missing run alone. In the code I have no blocking and no major finding left, and I would put my name to it. The split test now reads the worlds, so its `holds: true` can stand behind the word "disjoint" in the paper, and each point has a fault that is meant to turn it red. My verdict becomes pass when the run from main exists as a registered run that is no trial, with the expected count and none failed or skipped, and when question 1 is answered with an empty diff or with differences I can read. The four minors do not hold that up. If one of them is taken, it should be before the merge, so that the run covers it.
