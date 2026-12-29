<!-- task:T2.7c | reviewer: prof-rl | verdict: pass | 2026-12-29T00:42:21Z | S-0445 -->
## Evidence checked
- Read: the package, T2.7c-tests.md, T2.7c-expected.md, D-0465, env_spec 14.2 (table and test list), protocol 9.4, 9.7, 9.8, and the whole of `git diff 765c862e bd5b104c -- src tests`. The source change is 21 lines of src/storegym/text.py.
- `./h check`: 17 lines, all PASS. `./h freeze verify`: 6 freezes intact; none covers text.py yet.
- `./h run show` of R-20261229-003640-4ce60d (11 of 11 breaks caught, unchanged copy 66 passed, red cases per break equal to the page) and R-20261229-003830-632cce (157 and 11 files compared, none different). Both from bd5b104c, clean tree, exit 0.
- Rerun by me in a scratch copy of HEAD: tests/sim/test_text_wrapper.py, 66 passed. The same tests on the source of 765c862e: 44 failed, 22 passed, as T2.7c-tests.md says. The tests commit (abfa95c2) precedes the code commit (c4b3f210).
- My own check of `_band` against exact fractions, for every count of every denominator from 1 to 400 and of 9,000 and 18,000: 0 mismatches.
- My own look at the package's doubt 1 (scratch, unregistered, exploratory; one constructed world of 50 SKUs, a random policy, 40, 90 and 180 days). For each candidate length from 20 to 399 days I asked whether every printed figure of a field can occur at that length, one field at a time. Units, price multiplier and order fees exclude no length. `soldout_share` at 180 days allows all lengths from 100 to 399, and of those below 100 only 80, 96, 97 and 99.
- Who makes the counts: experiments/arms/llm.py lines 51 to 57 and experiments/evaluate.py line 380. By their code each stays within its denominator. They stay whole numbers there, and `summary_values` keeps them whole too.
- Order of work: T2.12 is todo and depends on T2.7c. No code outside the tests calls the summary yet.

## Findings
- [minor] `soldout_share` does tell something about length: with about 48 different percentages in one summary it rules out nearly every length below 96 days. It does not single out 180, since every length from 100 up stays possible, so D-0465's aim holds at P02 = 180. If P02 were ever set near 90, this field would narrow the length and would need a coarser step. Worth one sentence where the field is described.
- [minor] `test_summary_band_limits` has no case for a count of 1, the first count above "none". The break none-up-to-one is caught by two other tests only, one of which draws at random. The two-lengths test catches it for certain (1 fallback day of 20), so the limit is held, but not by the test that is named for limits.
- [minor] In the two-lengths test the counts are supplied by the test in fixed shares and do not come from the play, and `WHY` is a declaration, not a measurement. What does show that no figure grows is `_check_text` against `_oracle`, which computes the means itself. The test's docstring says this fairly.
- [minor] A count above its denominator raises only when the summary is built, which is after a practice episode has been played and paid for. Refusing is right. T4.5 should have the eight counts on file before it builds the summary, so that a wrong count costs no episode.
- [minor] The same-bytes run could hardly have failed: the world and fitting programs load text.py only through the package's `__init__` and use nothing from it. That the program can fail at all (`--break`) was shown only outside the harness. The import structure and the small diff carry the point as much as the run does.
- No hint at a wanted verdict in the brief or the package. The package names its weak points openly.

## Questions
None that must be answered before a pass. For T4.5: does an episode that is broken off and played on count each day once, so that no count can pass its denominator?

## Verdict
pass. The five counts are printed as the bands of protocol 9.8 over the denominators of env_spec 14.2. The limits, 0 and all are tested for each field; I found the band function exact by an independent check and reproduced both the 66 passes and the 44 failures on the old code. Every other printed figure is a mean per day or a share of days. What is left in `soldout_share` rules out short episodes and does not give the length. I did not rerun the three whole test folders, the breaks or the same-bytes program, and I did not test what the money fields tell jointly, or together with what a playbook remembers. A deliberate probe through a playbook stays possible, and the protocol leaves that to the reading at the freeze.
