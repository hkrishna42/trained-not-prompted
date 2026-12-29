<!-- task:T2.7c | reviewer: test-engineer | verdict: pass | 2026-12-29T00:46:24Z | S-0445 -->
## Evidence checked

I wrote none of the tests or code under review. `./h task show T2.7c` prints prof-rl's verdict line under the acceptance text, so I saw that it is a pass before I judged. I did not open that report.

**Read:** the package, the diff 765c862e to bd5b104c of `src/storegym/text.py` and `tests/sim/test_text_wrapper.py`, both check programs, `T2.7c-tests.md`, `T2.7c-expected.md`, env_spec 14.2, protocol 9.7 and 9.8, D-0465, U15, and the counting in `experiments/arms/llm.py` and at `experiments/evaluate.py` line 380.

**The rule is in force.** sha256 of docs/env_spec.md is a379da07..., of docs/RESEARCH_PROTOCOL.md 0cadaeca...: the two that the T2.9c supplement gives for the text with U15. `./h freeze verify`: protocol v4 intact. T2.9c is done; T2.12 and T4.5 are todo, so the change is in time.

**Tests first.** abfa95c2 (tests, 19:12) touches no source; c4b3f210 (code, 19:19) touches no test. The test file has not changed since abfa95c2. I ran it against text.py of 765c862e: 44 failed, 22 passed, as claimed.

**Registered runs**, by `./h run show`: R-20261229-003053-568156, -003338-129b3c, -003515-d233d4, -003640-4ce60d and -003830-632cce all have commit bd5b104c, clean, exit 0. The breaks run: 11 of 11 caught, base 66 passed. The same-bytes run: 157 and 11 files compared, none different. `./h check`: 17 lines, all PASS.

**My own runs**, in a scratch copy of HEAD (6a0708a8), Python of the scratch environment, outside the ledger:

- Unchanged copy: 66 passed.
- `_band` against my own words by exact fractions, every count for every denominator from 1 to 400 and for 9000 and 18000: 107602 pairs, 0 wrong.
- The official size (50 SKUs, 180 days), which no test of the summary plays: 8 counts around the limits for each of the five fields, 40 cases, 0 wrong; one above the denominator is refused for each field. The whole text agrees with the tests' oracle, with the episode's own clip counts (3924 and 2244).
- The clip counts that the policy really caused, in one made-up world at 20, 40 and 180 days, for two policies: the same words at all three lengths.
- Nine further breaks of text.py. Seven are caught: fallback days over SKU-days, notes over SKU-days, days plus one, write-offs summed, order fees summed, actions kept over a reset, a line with the number of days. Two stay green (first finding).
- The package's doubt 1, on that official-size episode: of the lengths 20 to 400, 304 fit all 50 printed sold-out shares, the smallest is 95, and 180 is among them. With the order fee known, `order_fees` excludes one of the 381 lengths by itself and none beyond the shares.

**Each clause and what holds it**

| Clause | Held by |
|---|---|
| bands, no whole numbers | exact-fields test, band_limits |
| the denominators of 14.2 | band_limits, one field at a time, the others "none" |
| limits, 0 and all | band_limits, at 20 and at 23 days |
| no figure that grows | the oracle divides by the days; my two summed breaks are caught |
| one policy, two lengths, same words | the two-lengths test (20 and 40 days) |
| counts stay numbers | band_limits and the agreement test on `summary_values`; the runner is not touched by the change |
| same bytes | R-20261229-003830-632cce |

**Not checked.** The guard refused two inline scripts of mine that named the ledger and the run folders. I did not repeat them by another route. So I did not read event 2888 itself, nor open the runs' logs: the pass counts of the three test folders (1069, 496, 667) are the package's, and I confirmed only their exit status and commit. I did not rerun those folders or the same-bytes program. Its `--break` outcome is from an unregistered run by its author. That Hari signed U15 I take from the protocol freeze and the two hashes.

## Findings

- [minor] No test plays the summary at the size at which it will be used. Two of my breaks stay green, 66 passed each: the days capped at 60, and the SKUs capped at 10, in `_denominators`. The code has no such fault today (my official-size run above). One case with `K.official_size_world()`, checked with `_check_text`, would hold it.
- [minor] The two-lengths test sets its counts itself, in proportion to the length, and does not use the clips that its policy causes. The words were the same with the real clips when I tried it. Taking `price_clips` and `order_clips` from the record would make the test say what the acceptance says.
- [minor] The new ValueError prints the denominators, and one of them is the number of days. No model reads it today. T4.5 should keep the text of this error away from the reflection call.
- [minor] The printed sold-out shares show that an episode is not short (at least 95 days in the case I measured). They do not tell 180 from any length above about 100. That is weaker than what D-0483 accepts for the mean multiplier, so I ask for no change. It was one world and one policy, and I did not examine the SKUs' profits together with what a playbook remembers.

## Questions

- For T4.5: will the runner hand the summary the record's own `price_clips` and `order_clips`? The Recorder does not compare them with the view's flags (the package's weakness 4), so a test of that hand-over belongs there.

## Verdict

pass. Every clause of the acceptance is held by a test that failed on the old code or by a registered run, and the breaks show that those tests can fail. The faults I could plant that no test sees depend on the size of the episode, and at the official size the present code gave the right words in every case I tried. The four findings are at the author's discretion.
