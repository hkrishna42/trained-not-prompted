<!-- task:T3.4 | reviewer: test-engineer | verdict: pass | 2026-12-25T03:40:06Z | S-0445 -->
## Evidence checked

The question for this round was whether round 2's conditions are met. I worked on a fresh scratch copy of 8518013 (`git archive`), one process at a time, with the author's locked scratch venv. My runs are review checks, not registered runs, so they may not be cited as results.

**What changed since round 2.** `experiments/ppo` is still tree 3a0a137 and `src` is still 8493afb, so nothing the cross-check rests on has moved. For this task only `test_ppo.py` and `breaks_t34.py` changed. I read the whole diff of both.

**Condition 1: B1 has a test that is red on n08, n09 and n20.** Met. `test_one_rollout_equals_sb3s_own_collect` compares a whole rollout with SB3's, and it now also asserts that V differs between steps and between rows. I ran the three breaks from my own round 2 definitions: each is caught, by this test.

**Condition 2: M1 to M5 are answered.** Met, all by tests.
- R-20261225-032112-abc720, read from `breaks.json`: 24 of 24 caught, the 19 missed in round 2 among them, code status clean, on the same `experiments` tree (6eebb69) as 8518013.
- The 24 breaks in `breaks_t34.py` are mine text for text (compared by script).
- I reran one break for each of M1, M2, M4 and M5 (n02, n07, n13, n24). All are caught, by the tests the response names. For M3 I read the two tests and the run's record for n11 and n12.

**Condition 3: a registered run from main shows the new file passing.** Met. R-20261225-033328-e85815: 45 passed, exit 0, dirty false, commit 8518013. On my copy: 45 passed in 21.70 s, none skipped.

**Was anything weakened?** Two existing checks were replaced rather than extended.
- The one-minibatch comparison with SB3 became a comparison over 4 minibatches and 3 epochs. In round 1's break run it was the only test red on P1, P2 and P3, and the 49 were not rerun against the new file. So I ran P1, P2, P3, P5, P6 and P7: all six are caught, P1 to P3 by the new comparison alone.
- "A different seed gives different final weights" became "different initial weights at learning rate 0", plus distinct episode seeds. That is stronger.

**Other checks**
- `./h check`: 16 PASS, no FAIL.
- R-20261225-031948-343020, the failed first attempt at the break run, stopped on a TypeError before any break ran, as the response says.

**Not checked**
- I did not rerun the other 17 of round 2's breaks, or the other 43 of round 1's against the 45-test file. Outside the two replacements above, the existing tests only gained assertions, so I do not expect a change there.
- I did not look for new kinds of breakage, as the package asks. I did not rerun the cross-check.

## Findings

No blocking or major finding. Round 2's B1, M1 to M5 and m1 to m3 are closed.

- [minor] **m1.** The response says the new minibatch test is red on round 1's P1 to P3, but no registered run shows it: the package and the expected-outcome file say the 49 were not rerun. The statement is true, as I checked in scratch. If it is ever cited, run `breaks_t34.py P1 P2 P3` under `./h run exec` first.
- [minor] **m2.** The last paragraph of `T3.4-expected.md`'s run 1c says each set of tests was written against "the breaks that caught it". It is the tests that catch the breaks. The package's weakness 8 has it the right way round.

## Questions

None that block. My round 2 question 1 is answered: a ledger note under T3.5 takes the author's text into its brief, so its first registered run records every episode's store, seed and world, and fails if a world is missing. T3.5's reviewer should check that, with D-0269 and D-0271.

## Verdict

**pass.** The acceptance text is met: a shared per-SKU policy with bounded actions, both now tested; unit tests of returns and advantages that fail when the bootstrap is wrong; and a cross-check that agrees by 4.3's rule, on code that has since changed only in ways shown to move none of its numbers.

This pass covers `experiments/ppo` at tree 3a0a137. It does not say the tests would catch every fault. The cross-check's sensitivity is still unknown, and the agreement is within 0.05 on curves that are still rising, as the package says.
