<!-- task:T2.7 | reviewer: test-engineer | verdict: pass | 2026-12-24T06:03:23Z | S-0001 -->
## Evidence checked

I ran every command myself and edited nothing on the branch: `git -C .claude/worktrees/agent-a1c916dd79daab484 status --porcelain` is empty, and HEAD is 034db7c before and after. Every run below is a registered scratch run (kind smoke) made from `git archive` copies in my scratchpad, each installed with `uv sync --locked --no-editable`. They record main-checkout commits (f27e6fb to b662794; main moved during the session), not the code that ran (Q-026), so none of them can be cited.

- **No test was weakened.**
  - `git diff --name-status <merge-base 5bc4ee0> 034db7c` lists only docs/env_spec.md, scripts/text_tokens.py and src/storegym/text.py. Nothing under tests/ changes, and neither do pyproject.toml, uv.lock or any conftest.
  - tests/sim/test_text_wrapper.py is blob ac4624f4 at c621450 (where T2.3b passed), at the merge base, on main and on the branch. tests/sim/simkit.py (f5d1dd0d), tests/sim/conftest.py (3893d056), pyproject.toml (a840d172) and uv.lock (27a29b46) are identical at all four. Its last change on main is c4e9f24, T2.3b's own commit.
  - The branch's tests tree is 925b78b3, the same as c621450's. `grep -nE 'skip|xfail|importorskip|deselect' tests/sim/test_text_wrapper.py` finds nothing, and `-ra` lists no skip or xfail in any run.
- **The documents are byte-identical to main after merge.**
  - `git merge-tree --write-tree main 034db7c` (main at f27e6fb) gives tree bd21215b, cleanly. `git diff --stat main <tree>` lists only scripts/text_tokens.py (+66) and src/storegym/text.py (+257/-4).
  - docs/env_spec.md: the blob is 80d88bc5 in the merge, on main, at be73a69 and on the branch. sha256 is b37e95c0..., as be73a69's message states.
  - docs/RESEARCH_PROTOCOL.md: the branch never touched it (ea319235 at the base and the tip), so the merge takes main's 7e5edad0, sha256 1ba0b880..., again as be73a69 states.
  - dbbabe4 to 034db7c changes only text.py's docstring (one hunk) and restores env_spec. The code is the same in both.
- **render and parse_observation are byte-identical to the merge base.** The branch only adds code after parse_observation (and one import line), so T2.2's parity code is the code T2.3 reviewed.
- **Gating file on the predicted merge tree:**
  - R-20261224-054918-dbda3d, `uv run --locked --no-editable pytest -q -ra -p no:cacheprovider tests/sim/test_text_wrapper.py`: **24 passed**, exit 0. These are the 15 T2.3b summary tests and T2.2's 9 parity tests.
  - R-20261224-054933-ebd6e7, the same under HYPOTHESIS_PROFILE=deep: **24 passed**, exit 0.
- **Full suite (D-0131), R-20261224-054942-7cb16d:** `pytest -q -ra tests` gives 325 passed and 19 failed.
  - 13 failures are tests/runner's (T2.8 not built).
  - 6 are T2.3c's k_min and shock-tail tests in test_loader.py and test_shock_tail.py, red on main until T2.3c merges.
  - None is in test_text_wrapper.py. Apart from that file and the package import, only test_bounds.py uses storegym.text, and it calls the unchanged render.
  - The 2 warnings are env.py's NaN in T2.3c's path.
- **Test the tests: 23 deliberate breaks of the merged text.py, 23 caught, each by the check meant to catch it** (R-20261224-055441-93398c; mutants.json and mutate_t27.py are in the run folder).
  - Each break is exact replacements, each of which occurs exactly once, in a fresh copy of src. Every run checked that storegym imported from the copy. The unbroken copy passes 24.
  - Check 1 (values):
    - revenue at float list x m instead of integer cents;
    - write-off without disposal (only the d = 0.08 case and the property go red);
    - holding including age 0;
    - holding / 365.25;
    - fee on the sent order instead of the clipped one;
    - headroom ceil instead of floor;
    - IP from o_{t+1};
    - day t read from o_t;
    - mean over T + 1.
  - Checks 2 and 5: profit taken from the reward turns all four invariance cases and the replay red. A Recorder that touches episode_record turns the static check red.
  - Check 4: _done not cleared on reset; the truncation check removed.
  - Counts: fallback_days summing three kinds; a negative count, an extra key or a fraction accepted.
  - Check 3: soldout_share to one decimal; units to two; a day count printed; money truncated instead of rounded; SKU fields reordered.
  - Parity: unit cost to the dime.
- **Two consistent mislabels (render and parse changed together) are not caught, as I expected:** the pipeline offset 1 changed to 0, and history rows printed newest first. See the third major.
- **Scratch probes of what no test pins: 63 probes, 62 as expected** (R-20261224-060035-8026aa; probes.json and probe_t27.py are in the run folder).
  - **Labels:**
    - The last number of a "sold" row in o_{t+1} is day t's recorded sales, on all 8 days.
    - A day-0 order prints as "1: u" in o_1 and "2: u" in o_2. It arrives at age 0 in o_3 at lead time 3.
  - **Rules text against the simulator:**
    - Under the constrained regime, the non-perishable SKU's index changed only on days the text calls Saturday, over 16 days. The perishable SKU followed the request every day.
    - Q_max is 64, and RULES does not state it.
  - **parse_reply:**
    - Plain JSON, JSON with whitespace, one ```json fence and one bare fence all parse.
    - The whole reply falls back for: ```JSON, a fence closed on the JSON's line, prose before or after the fence, two fences, a BOM, a repeated key at either level, an array, and skus as a list.
    - Grid prices are read exactly, as a number, as "2.490" and as " 2.49 ".
    - Orders 3.0, "3" and "3.0" are read as 3. 65 and the number 1e2 are set down to 64. The string "1e2" is unusable.
    - Each per-field fault falls back for that SKU alone: $2.49, 2.5, 2.495, "2.49e0", -1, 2.5, true, null, NaN, a missing field, or an entry that is a string.
    - Labels S1 and s01 are ignored.
    - fallback_action gives list on o_0 and the level charged yesterday on o_1.
    - At a list price of 0.05, the tied prices map to levels 1, 3, 5 and 6, the levels nearest list.
    - The miss is C4 (first minor).
  - **count_tokens and RULES:**
    - count_tokens("") is 0, and 8,000 letters count 2,000.
    - The pieces of a rendered observation rejoin to the text, with no gaps.
    - render and RULES are pure ASCII.
    - RULES holds no 64, 365, 180, "episode", "remaining", M5 or store name.
    - count_tokens(RULES) is 798.
  - Two of my first expectations were wrong, and I corrected them before the registered run:
    - o_1 also holds the pre-episode pipeline;
    - cl100k's pattern splits "  sold" as " ", " sold".
- **Tokens per simulated day reproduce exactly.** R-20261224-060039-af7964 runs `python -m scripts.text_tokens` with seed 0 from the merged copy. Its metrics and all 180 by_day rows equal the author's R-20261224-054215-c85b5b:
  - observation tokens per day: mean 21914.105555555554, min 21105, max 22246;
  - rules 798, replies 903.0 per day;
  - the bytes term binds on 0 of 180 days;
  - replies parse back exactly.

  The world is bench.py's synthetic timing world, so these counts describe no store.
- `uv run --locked --no-editable ruff check src scripts/text_tokens.py tests/sim`: All checks passed. `./h check`: every check PASS (C0 to C15).
- I did not check count_tokens against cl100k_base. Neither tiktoken nor regex is installed anywhere on this machine, and I downloaded nothing.

## Findings

- [major] **The cited runs from main do not exist yet. Send me back for a second round after the merge, as with T2.3c.** These expected outcomes are fixed now, before those runs:
  - `pytest -q -ra tests/sim/test_text_wrapper.py`: 24 passed, with no skip or xfail.
  - `scripts.text_tokens` with seed 0: metrics and by_day identical to R-20261224-060039-af7964. This holds while scripts/bench.py stays blob 78751d50 and scripts/text_tokens.py stays 08782c48.
  - Each run's recorded commit has `:src` = ff3c6284, the merged tree reviewed here. If src differs, this pass does not carry over.
  - If the lead also runs the full suite: 325 passed and 19 failed at today's main, or 331 and 13 if T2.3c has merged first.
- [major] **This pass covers the observation mapping, the Recorder and the token report only.** parse_reply, fallback_action, RULES and count_tokens have no test under tests/ (known weakness 1). The acceptance text does not name them, and T2.7a holds them at G2, so T2.7 can close without them.
  - The pass note should say this, so that no one reads this pass as covering the parser.
  - T2.7a must pass before the G2 simulator freeze.
  - Any change to text.py that T2.7a's findings cause reopens this scope: rerun the gating file and the token run.
  - My 63 probes (R-20261224-060035-8026aa) are the starting input for T2.7a.
- [major] **The parity tests cannot see a consistent mislabel.** This gap is in my own T2.2 tests, not in the author's work. Both mislabel breaks stayed green (R-20261224-055441-93398c).
  - The docstring's "oldest first", "days since ordered" and "age 0 = arrived this morning" are correct today, but only my scratch probes A1 to A3 show it.
  - An LLM arm that reads mislabelled history would be handicapped while every test stays green.
  - I will add label-semantics tests (rows against the record, pipeline and age labels against an order's path) under T2.7a, or under a T2.2 follow-up if the lead prefers. Nothing for sim-engineer to do.
- [major] **T2.7's recorded evidence no longer describes the code under review.**
  - The done event names commit dbbabe4, says "docs/env_spec.md 14.2 to v1.3.6", and says "env_spec 14.2 points to it".
  - In 034db7c, env_spec is main's G1 text. The mapping exists only in text.py's module docstring, and 14.2 on main does not point to it.
  - The lead's note (seq 964) and the package are correct, but a stranger reading the task record would not be.
  - At close, the lead should record that the reviewed commit is 034db7c (merged src ff3c6284) and where the mapping is documented.
- [minor] **A JSON integer order of more than 4,300 digits makes the whole reply unparseable.**
  - Python's int-digit limit raises ValueError inside json.loads, so the day becomes a whole-day fallback (fallback_days_parse).
  - 14.2 says such an order is set to Q_max, and the same order as a string is set down (probe C4).
  - It is pathological, but it is a spec deviation. T2.7a should pin one behaviour and D-0180 should state it.
- [minor] **Fences (known weakness 3).** ```JSON in upper case, a fence closed on the JSON's last line, and a leading BOM each make a whole-day fallback. D-0180 accepts one fence so that formatting habits do not cost the prompted baseline, and these are the same kind of habit. Decide under D-0180's wrong-if (the T4.3 pilot), and have T2.7a pin the answer.
- [minor] **Exponents (known weakness 4).** The JSON number 1e2 is read (and set down to 64). The strings "1e2" and "2.49e0" are unusable. D-0180's "a string holding a decimal number" does not say which is meant. Record it either way.
- [minor] **RULES says "An order above the largest the store accepts is reduced to it" but never gives the largest.**
  - 14.2 forbids parameter values. Section 6, however, calls Q_max design knowledge "like the grid", and the grid does reach the model through the listed prices.
  - Q_max rarely binds before capacity (T2.9).
  - State 64 or drop the sentence: protocol-author's call, recorded for T2.7a.
- [minor] **Under the constrained regime, the per-SKU line lists "allowed prices" up to 1.20 x list** (price_range is [0, 7] in the array too), while RULES says no price is above list. The information is the same as the array's. The word "allowed" may cost the LLM arm price clips that RL does not suffer from wording.
- [minor] **order_set_down is reported for a SKU that falls back.** With an unusable price and an order of 99, the order sent is 0 but set_down is True (probe C3). This matches D-0178's "a reply's order exceeded Q_max". T4.5 should know that a set-down SKU-day can carry a sent order of 0.
- No finding on "Saturdays" (probe B1 confirms the simulator), on "oldest first" (P43 is not run, protocol line 3233), or on the token figure being a lower bound on cl100k_base (D-0179 says so, and render is ASCII).

## Questions

1. Will the lead send this review back for a second round once run-operator's cited runs exist?
2. **Shift worlds.** RULES says:
   - an order arrives "its lead time" after it was placed;
   - a unit with a shelf life of S days sells on S days;
   - a write-off costs "its unit cost".

   In d_L, f_S and s_c worlds these hold for the true values, while the message prints book values. Protocol 9.2 forbids saying anything about shift worlds, so I read this as intended: the manager believes the books, as the RL policy's features do. Can protocol-author or prof-rl confirm, for T2.7a's "states only what the observation and spec give an arm"?
3. **Unparseable replies and fallback_sku_fields.** An unparseable reply sets every per-SKU flag (probe C1). Who writes down, for T4.5, that such a day counts once as fallback_days_parse and adds nothing to fallback_sku_fields? And is fallback_sku_fields counted in fields or in SKUs?
4. **How will T2.7a check count_tokens against cl100k_base?** Neither tiktoken nor regex is available, and fetching either needs Hari's approval. Two options:
   - test vectors that Hari generates once;
   - regex as a pinned dev dependency, to compare the ASCII pattern with the original, by decision.

   Without one of these, D-0179's lower-bound claim rests on reading the pattern.

## Verdict

pass. The acceptance text is met by the merged src tree ff3c6284 (034db7c on the merge tree bd21215b), and I would put my name to that:
- The mapping is documented field by field in text.py's docstring and tested by the parity tests.
- Tokens per simulated day are reported, and they reproduce exactly.
- The 15 summary tests pass (D-0171) and catch 23 of 23 deliberate breaks.
- No test was weakened.
- Both documents are byte-identical to main after merge.

Not covered: parse_reply, fallback_action, RULES and count_tokens (T2.7a). The task should not be marked done until the second round confirms the cited runs.
