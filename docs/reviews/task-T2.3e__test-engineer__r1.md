<!-- task:T2.3e | reviewer: test-engineer | verdict: pass | 2026-12-28T10:26:23Z | S-0445 -->
Round 1. I read main at fc383de, whose code, tests and specification are those of the eight registered runs. I wrote none of this code and none of its tests.

Everything I ran myself is scratch: throwaway clones, made-up stores, no run ID. Those figures are not results and are not to be cited.

## Evidence checked

**The acceptance text, read as event 3540 reads it**

| Part | What I found |
|---|---|
| storegym holds the opening position and the capacity as env_spec 1.6.0, section 8, steps 5 and 6 says | Yes: questions 2 and 3 below |
| `test_qmax.py` passes without its xfail markers | Yes. No xfail is left in any test folder. The three conditional skips that remain have nothing to do with this task, and the runs' logs show no skipped test |
| All other gating tests pass | A bare `pytest --collect-only` finds 3531 tests, and the seven registered suites passed 1027 + 462 + 313 + 87 + 184 + 819 + 639 = 3531. `ruff check` is clean. `./h check`: 16 lines, all PASS |
| Cited runs come from main after the merge | Yes. All eight: exit 0, not dirty, files equal to the ledger's hashes, and no ninth run started for the task. Both merges are in all three commits, between which no code, test or configuration differs. The expected page was committed at 09:02 UTC and corrected at 09:10 (event 3780); the first run started at 09:13 |
| No test is weakened | None is: question 1 |

The tests came first: on the simulator of commit c1c5f61 the new tests give 15 failed, 14 passed, and the code (f68e0be) comes after that commit.

**Question 1, is a test weakened?** No.
- The old file's twelve cases, run on today's simulator, give 12 xfailed. Each fails only because nothing is refused; the rest of what they check still holds. No text in force asks for a refusal.
- The shift at s_D = +1 and the reset into another world are held by `test_a_demand_shift_that_lifts_capacity_past_64_cases_loads_with_64`, and every family with the sealed ones by `test_every_family_keeps_the_bound_sealed_worlds_included`. The rounding is held by `test_initial_state` only (finding 1).
- `test_initial_state` is stricter than before: it also checks the orders on their way, their arrivals and that the position is at most the capacity, at three values of Q_max.
- Beside the author's 13 breaks I made 23 of my own. 22 turn at least one test red; one does not (finding 2).

**Question 2, the cases by hand.** They come out. I worked out eight stores on paper from section 8, with my own numbers, before the first call: exactly 64 cases; one over; far over at a lead time of 7 days; the same at 1 + 6 days by the shift; a perishable; an item with a shelf life of one day; a shelf that is over by itself; an opening within 64 cases with a capacity above. Shelf by age, orders on their way, arrivals and capacity agree in all eight.

**Question 3, a store above 64 cases, or a SKU within them that changed?** I found neither.

| What I ran | Output |
|---|---|
| Steps 4 to 6 written a second time in whole numbers, from the text and without the kit's `opening()`, against env.py on about 15,000 random stores | No difference. In the last 3,000 stores: 10,482 SKUs, 2,475 with a cut opening, 6,427 whose capacity the bound sets, 227 that open at exactly Q_max cases |
| The same stores in the simulator from before the task, same actions | A SKU within the bound is the same in every observation and record. Later demand is the same for every SKU. Position is at most capacity, and capacity at most Q_max cases, on every day |
| Two stores of the official size (50 SKUs, 180 days, Q_max 64) at nominal, s_D = +1 and d_L = +2, +4, +6, 6 seeds each | 0 days with anything above a bound |
| One store reset 18 times | Opens as a new store does each time |
| The stores of the T3.1 comparison and of T3.3's lead-time run, which the protocol cites, reset in both simulators | Same first observation for every seed, at d_L = +2, +4 and +6 too. Highest capacity 19.7 and 49.2 cases. This agrees with event 3774 and weakness 4 |

The second writing of the rule is what weakness 1 of the package asks for: I read the text the same way, and the code agrees with it. On weakness 3: over 20 seeds, one to three of T3.3's 50 SKUs reach the bound at s_D = +1, where the package says two or three.

f68e0be also changes point 5 of section 2.10 in `T2.6c-gaps.md`, which the package does not list. The change is right: `check_world` gets no rule for Q_max.

**Not checked**
- How often the bound bites on the study's own stores. They do not exist yet; T2.6b counts it.
- The sixteen earlier runs that would come out differently (event 3774 c). I counted the list and did not derive it again. The same goes for T3.1's shifted and drawn-elasticity stores and for T3.2's cases.
- The suites outside tests/sim: I read their registered logs and did not run them again.
- The older break lists: all 162 edits in the six files still find their text exactly once, but I did not run them.
- `random_policy` from Q_max 3 up (weakness 5): by reading only.
- That run-operator had not seen the expected values. No file can show it.

## Findings

None is blocking and none is major.

- [minor] **1. The rounding has no fixed example any more.** The old file had one, `test_capacity_is_counted_in_cases_rounded_up`, with a pack of 4 and its precondition checked. If the code let a capacity of 64.5 cases stand, only `test_initial_state[8]` and `[2]` would notice in all of tests/sim (2 failed, 1025 passed). They notice through the random stores that happen to have such a capacity, 4 of 82. Any edit of that test draws other stores (event 3771). I tried nine wordings of its docstring and the break was caught each time, so the risk is small. An opening cut under a lead-time shift also rests on random stores there, 6 of 82. One fixed example with a part-case capacity just above Q_max, under a lead-time shift, would settle both.
- [minor] **2. No test resets one store twice when its opening is cut** (env_spec 16, item 8). I made a break in which the second reset starts with the room that the first one left over. All 1027 tests of tests/sim stay green. The committed code is right, because `left` belongs to one reset. `test_qmax.py` does reset one store twice, but that store opens at 27 of its 64 cases, so nothing is cut. One extra `reset` before the episode in `test_initial_state` is enough: I tried it, and the test passes on the code and fails on the break at Q_max 8 and 2.
- [minor] **3. The red team's `tests/redteam/scripts/p11_qmax.py` can only print zeros now.** It prints the share of SKUs whose capacity is above 64 cases. I ran it on both simulators: before the task the shares went up to 0.896, now all six are 0.000. Whoever runs the red team's scripts again could read that as "Q_max never binds". Event 3774 names the script, and I found no owner for it. The two `naive.py` docstrings named there have one (event 3802).
- [minor] **4. Two corrections to the record.** Nothing rests on either.
  - The package speaks of four cases by hand in event 2442. The event has three, and one condition on all three. The fourth, a shelf that is over by itself, is the test author's reading (event 3657, point 1). I read section 8 the same way: the receipts are filled first, and they too keep only what fits.
  - The message of ace436a gives 9 stores with `n_min` above Q_max, 33 with a capped SKU and 33 with a cut one. The committed test draws 10, 37 and 26. Event 3771 corrects the same kind of slip for 3f26101.

## Questions

1. For the test author: can findings 1 and 2 go in with the next change to tests/sim, before T2.12 freezes the simulator? After the edit, what the test draws has to be measured again.
2. For the lead: who takes `p11_qmax.py`? One sentence in its docstring, or a comparison with a Q_max out of reach, would do.

## Verdict

**pass.** The acceptance text is met as event 3540 reads it. The simulator does what env_spec 1.6.0, section 8, steps 5 and 6 says, by a second writing of the rule that is independent of the code and of the kit. The tests failed before the code and pass after it, and no rule in force has lost its test. A world or seed that opens above Q_max cases, or a SKU within them that comes out differently from before, would change this verdict. I looked for both and found none.
