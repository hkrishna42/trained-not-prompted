<!-- task:T2.6 | reviewer: prof-rl | verdict: pass | 2026-12-28T22:21:39Z | S-0445 -->
## Evidence checked
Scope: the list of fixed inputs only (protocol 10.10, row T2.6; 4.3), as it stands in `worlds/open/arms.json`. The rest of the acceptance is prof-stats's. I opened nothing under `worlds/sealed` or any `blobs/`, and no report of prof-stats on this task.

**Read.** The package; `./h task show T2.6`; protocol 4.3 (the set C, the hold, C_run), 4.8 (designer knowledge), 10.10 row T2.6; env_spec 3, 4, 6, 8, 9, 10, 12, 12.1, 15.3; `docs/review_responses/T2.6c-gaps.md` 2.6; `scripts/worlds.py` (`fixed_inputs`, `constant_events`, the part of `build` that makes `moved_by` and compares the base worlds); `src/storegym/env.py` (`book_fields`, `observe`, `reset`, `_pipeline`, `step`); `moved` and `true_shelf` in `src/storegym/world.py`; `FIXED_G1` and `FEATURES` in `experiments/ppo/train.py`; the tests of the list in `tests/worlds/test_gen_records.py` and `test_gen_refusals.py`.

**Rebuilt on my own, in jq.** I derived all 13 entries and every `moved_by` from env_spec's rules, without the generator's code, and compared them with the file and with all 42 open worlds (36 train, 6 dev).
- `columns` and `value`: no entry differs from mine. `moved_by`: no entry differs from mine, over all 30 levels, the constrained regime, P31, P32, P42 and P45. That includes the `on_hand` columns of the three longer-life levels, by SKU (longest true life 42 days, inside the 61 age bins), and P42's packs (perishables with a pack below 12).
- In all 42 files: lead time 1 everywhere, fee 0.25, holding rate 0.25, disposal 0, regime free, no shift, no variant. Case pack, shelf life, price range and department are equal by position.
- `fixed_inputs`, `held`, `constant_in_files` and `event_names` are equal in `arms.json` and `record.json`; `levels` equals the index's. `held` is exactly the entries whose scope is not "position", and equals `FIXED_G1` in the trainer and the set C printed in 4.3.

**Completeness, field by field over env_spec 10.** Not on the list: weekday, day_of_year, season, cal_events, cal_snap, list_price, unit_cost, capacity, sales_hist, soldout_hist, the other bins of on_hand, spoiled_hist of perishables, price_hist where more than one level is allowed.
- Date fields move by the calendar. In the open files no event column, none of the 420 (offset, event column) bins and no SNAP offset is constant, on the train worlds alone or with dev.
- Prices, costs and capacity come from data or from the seed's prehistory, not from a rule.
- Stock below the book life, sold-out flags, write-offs of perishables and price history can each take two values under some action sequence: an order can be zero or positive, demand can be zero under the count model, and three price levels are allowed at every position.
- The boundaries are right in the code: at a true lead time L an order shows in columns 0 to L - 2, so +m opens 0 to m - 1; a perishable is written off at age S - 1, so columns from S on stay empty; day 0 and the final observation obey both.
- The constrained regime clips the action and leaves the shown `price_range` as it was, so an empty `moved_by` there is right. A shift leaves every book field as it was.

**Tests and state.** R-20261228-221540-b98fcb: exit 0, "463 passed" in its stdout.log, at b763fac9. `test_every_input_that_never_moves_is_named_and_no_other` looks for omissions by playing whole episodes, on simulated worlds. `./h freeze verify`: six freezes intact, `open-worlds` among them. `./h check`: C0 to C16 all PASS.

**Not checked.** The sealed side: that the list holds in the 12 test worlds rests on the generator's own comparison (`fixed_inputs_hold_in_test_worlds` is true, and a world that differs stops the run). I played no episode on the real open worlds and ran no test myself. I did not recompute the files' hashes. The guard refused my scratch script and `shasum`, so the calculation was made in jq.

## Findings
- [minor] `price_range` is [4, 6] at all 50 positions, yet its scope is "position". Protocol 10.10 asks each entry to say whether the value is the same at every position. Gaps 2.6 says why the label stays (the equality comes from the data, and 4.3 keeps data-dependent inputs out of C), and I accept it. The reader of `arms.json` is not told. Consequence: under the shared layout the two `price_range` inputs take one value in all of training, so they must appear in `C_run`. Nothing in the design moves them, so they can never add an untrained-input day.
- [minor] The entry `price_hist` is empty: no SKU is limited to the list price. The package counts 13 entries; 12 name an input. The text should say so.
- [minor] `constant_in_files` is `[]`, and gaps 2.6 defines it as the inputs that are constant in the train and dev files without a rule. The code looks at the event columns only (`constant_events`). In the 42 open files `list_price` is constant at 9 positions, and so is `unit_cost`. This changes nothing under the shared per-SKU layout, where these inputs vary across positions. Under a layout that reads inputs per position, an author who trusts the empty list would be wrong. The definition should say "event columns only", or the prices should be named.
- [minor] The list shows a family-direction that moves nothing only by its absence: elasticity, demand level and unit cost in both directions, and shorter shelf lives. One sentence beside the list would make that a statement and not a gap.
- [minor] The package's known weaknesses say nothing about the list, though the first three points above can be seen in the file the lead read.

None of these needs a new writing of the worlds. Words in the gaps file or in the task's evidence are enough, and the frozen files stay as they are.

## Questions
1. For T3.4, not for this task: does attempt 0's recorded `C_run` hold the two `price_range` inputs, and is every other member explained? If `price_range` is missing there, the trainer's tracking is wrong. If a member of this list's `held` is there, the hold is wrong.
2. Will any arm read inputs per position? If so, `C` must be taken again from the entries with scope "position", and the third finding becomes a real one.

## Verdict
pass. This covers the list of fixed inputs only. I tried to break it from the rules, from the observation code and from the 42 open worlds, and found no input missing, none listed that can move in an unshifted, unvaried world, and no wrong `moved_by`. The held set is the one that 4.3 prints and the trainer uses. What remains is wording around the list. The claim for the test worlds rests on the generator's check, which I read and did not repeat.
