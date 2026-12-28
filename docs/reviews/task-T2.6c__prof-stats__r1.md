<!-- task:T2.6c | reviewer: prof-stats | verdict: revise | 2026-12-28T02:23:24Z | S-0445 -->
## Evidence checked

Read at `e4e2033` in `/Users/hari/code/retail-sim/.claude/worktrees/agent-a5346290afb018d94`: `scripts/worlds.py`, `scripts/draw_secret.py`, `src/storegym/world.py`, `src/storegym/params.py`, `src/storegym/assign.py`, and what the generator calls: `analysis/calibration/rules.py`, `m5.py`, `model.py`, `fit.py` (the formula, `run`, `code_version`) and `worldcheck.py`. `scripts/worlds.py` in the scratch merge is the same file (`diff`, no output).

Texts: the amended env_spec (sections 0, 2 to 6, 8, 10 to 13, 14.7, 15) and protocol (3, 4.3, 7.5 S8 and S9, 8.1 to 8.3, 8.7 to 8.9, 10.10 rows T2.6 and T3.6) in `t37c-check3-ab`; V1 to V20; Part 2 of `T2.6c-gaps.md` with 2.13; D-0323 to D-0326; events 2914, 3034 and 3157.

Tests, read and not run: `worldkit.py` (to its writer), `test_gen_worlds.py`, `test_gen_records.py`, `test_gen_levels.py`, `test_gen_refusals.py`, `test_gen_chain.py`, `test_gen_who.py`. `./h check`: 16 lines, all PASS.

The guard refused Python, so I ran no test and no trial. Everything below is from reading. The 2,529 passed and the 132 breaks are the author's and the lead's figures; I have not confirmed them. I opened nothing under data/raw and worked out no key, hash or draw.

**Traced against the text and found right** (the package's points 1 to 3):

- *Which fit a test world reads* (`base_worlds`, 339-364). List price, level, level_se, trend, k, zero share and the department effects come from the test stores' file. Position, source, b_hat, s, loading, mu_bar, price range and the specification come from the main file. The cost joins the test store's list price to the chain's b_hat. That is L2.
- *Day index.* `log_mean` uses (days - 89) / 365.25 and `effects[first - 1 + days]`; the calendar shown is T + F rows from the first day.
- *The draws.* `normals` is one call of 2(D + N) numbers, cut as z_d, e_i, unused level score, item level score. `log_ratio` is 5.2 step 4 with the clamp. The level draw has loading 0 and scales expected demand, whose standard error level_se is.
- *Levels.* The extension rule, the closed ends, the infinite end, the lead-time labels and the whole-day rounding of shelf lives agree with 8.1 and 8.2.
- *Spread label.* The statistics hold the world's own draw, and the demand one holds ln(1 - pi). The range is that of the train worlds alone.
- *The table of eight reads.* Stores and last days are right. Ending `sku_rule` sales at the last train day is what 3.4 items 3 and 4 say, so I accept it.

I found no line that makes a wrong world from right inputs.

## Findings

- [blocking] **The split test's point 2 cannot fail, and the first half of point 1 cannot see a wrong store** (`scripts/worlds.py` 373-400, called at 499). The docstring says the points are asked "of the worlds as they were made ... never of a plan".
  - *Point 2* (393) computes the gaps from `win`, which `check_inputs` took from `m5.windows(last_day)` (263). Those are fixed offsets from one number, so the list is always zeros, then 28, 28, 0. No world is read. Case: a slip in `base_worlds` that starts each dev world 28 days early, or gives a train window the family dev, leaves point 2 at `holds: true`.
  - *Point 1* (385-392) compares pairs (store, first day). Open and sealed first days come from different windows, so the pairs never meet, whichever stores were used. Case: test worlds built at a train store pass it. So does a sealed world that overlaps an open one at the same store by 179 days.
  - *Point 6* (389, 397) looks at the recorded logs and not at `draw_r` or `log_base` in the worlds.
  - Event 3157 agrees: its breaks 7 to 10 (sealed store-window, moved world's key, gaps, reserve store in a world) turn no test red. The unit test from the index (`failed_points`) reads the list of windows for point 2 and the same pairs for point 1. `test_there_is_one_base_world_for_each_store_window_and_draw` does check stores and windows, but on the kit only, not on the study's set.
  - Why it blocks: the acceptance names the six-point test, and its `holds: true` is what the paper will rest "disjoint" on.
  - *What settles it:* take each world's store, family and days from the world itself (`start_date` and T against the calendar). Ask that open stores are train-and-dev stores and sealed stores are test stores, that dev and train days are disjoint, and that 3.3's gaps hold between the days found. Read point 6 from the worlds. Add one deliberate break per point that turns a test red.
- [blocking] **The cited test run from main does not exist yet.** The acceptance asks for it, and the package says so. This is the order of work and no fault of the code.
- [major] **The generator does not notice that the installed simulator is not the committed one** (577-592 and 612). `uncommitted()` asks git about `src`, and `fit.code_version()` hashes the files under `src/storegym`. What runs is the installed `storegym`: `assign`, `moved`, `true_shelf`, `check_world`. Case: the command is started without uv's sync after a change to `assign.py`. Git is clean, the worlds carry the old packs, and `result.json` names the new code's hash. The second agent's run agrees if its environment is as old. The package reports this state in the lead's first scratch run, and there the runner refused. `experiments/evaluate.py` has that check (`stale_files`, 303-308); the generator has none. *What settles it:* the same comparison in `may_write` for study worlds, for `--out` and `--against`, with a test.
- [major] **The list of fixed inputs leaves out `price_hist` where only list price is allowed** (404-422). `price_range` is on the list as fixed within a position. Where it is [5, 5], the applied index is always 5 and the prehistory is at 1.00 (`env.py` 163 and 286), so all H columns of `price_hist` are 1.0 for every action sequence. Protocol 10.10 asks for exactly such inputs, by field, position and bin. Case: the kit's own TINY, department SIM_DEPT_B, range [5, 5], two SKUs. No test can see an omission, because `test_in_simulated_episodes_every_fixed_input_holds` checks only what is listed. The held set C under the shared layout changes only if every department has [5, 5]; a layout by position changes at once. env_spec 6 itself expects departments without a level below list. *What settles it:* the entry, with a test that looks in simulated episodes for constant inputs that are not listed; or prof-rl's written ruling that it stays out, with the reason in the list.
- [major] **Rules without a test must not be frozen that way.** Event 3157 names 19. Beyond the four in the first finding, these bear on numbers: the tolerance at closed ends (1), the state of an item-store row (6), the refusal of another lead time (11), the fixed inputs compared over all base worlds (12), the packs named under P42 (13), the list price in the book tuple (14). The package adds the order of `levels` and a fixed input that moves. *What settles it:* test-engineer's tests on the merged code, with each break listed as red, or a written reason for each rule left without one.
- [minor] **Some rows of the operating file are ignored without a word** (262, 276). P02 is compared with the code's constant. P01, P08, P21 and P37 are not, though `m5.R_REF`, `rules.ONE_IN` and `rules.TENTHS` are typed in the code. Case: P37 changed to 0.2, 0.3, 0.5 in both files gives the old classes, and the message at 276 still calls them P37's. A comparison like P02's settles it.
- [minor] **The reads have no first day** (377-383). env_spec 15.1 lets P22 use the days of the train windows only. Case: a P22 read from day 1 passes, and mu_bar, which sets packs and shelf lives, rests on other days. Protocol 3.5 asks for the last day only, so this goes beyond it.
- [minor] **The envelope is not compared with the sources** (244-293). Case: a file with `up` and `down` null and seven drawn SKUs gives every elasticity level the label "no SKU's elasticity is drawn", beside `drawn_skus: 7` in the open record. One line in `check_inputs` settles it.
- [minor] **The index names NumPy's version and not SciPy's** (507). The draws go through `scipy.stats` (`norm.cdf`, `truncnorm.ppf`), so another SciPy can change the bytes too. V3 asks for NumPy only.
- [minor] **On the brief.** It says that this round cannot end in a pass and names the verdicts left. The reason given is true and stands in the package. I judged the code apart from it: without the missing run my verdict would still be revise, for the first finding.

## Questions

1. Which deliberate break of `base_worlds` turns point 1, 2 or 6 of the generator's own split test red after the repair? Please list one for each, with the test's name.
2. Is `price_hist` at a [5, 5] position a fixed input in the sense of 4.3 and 10.10? If not, why is `price_range` one?
3. How will T2.6's run show that the `storegym` it imported is the committed one?
4. Which of the 19 rules stay without a test at the freeze, and why?

## Verdict

revise. The approach is sound, and the numbers that go into a world follow the texts wherever I traced them: the two fits are kept apart, the draws have the right order, limits and scale, and the levels and labels are 8.2's. What fails is the proof. The split test reports that the windows and stores are separate without reading them from the worlds, so its `holds: true` would stand beside a wrong set. That is an hour's repair now and a deviation later. My verdict changes to pass when the split test reads the worlds and each point has a break that turns red, the stale-install check is in, the question on `price_hist` is settled, the untested rules are tested or excused in writing, and the cited run from main exists.
