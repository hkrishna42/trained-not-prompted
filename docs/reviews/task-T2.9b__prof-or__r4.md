<!-- task:T2.9b | reviewer: prof-or | verdict: pass | 2026-12-28T08:08:46Z | S-0445 -->
Round 5, the supplement at commit 60e03bc5a1517c069b88f6200ca01fb0e6b45ad2. What I judged: the lead's change to my words in Y7.1, and Y11.12. This context also filed event 3675.

## Evidence checked
- `docs/review_packages/T2.9b.md`, section Round 5; `docs/review_responses/T2.9b-supplement-round1.md`, in full; `docs/review_responses/T2.9b-supplement.md`: Y7, Y11's head, Y11.12 and "For Hari". `git log` shows no later commit to that page.
- The pair in `/private/tmp/claude-501/s/266707906230/scratchpad/t29b-sup3/`: `diff` shows `before/` equal to both texts on main. In `after/`: env_spec L25 and every other added line of env_spec; protocol 4.10's bullet on the Poisson count and what surrounds it, and the changelog row for it.
- D-0273, D-0383, event 3710, and J1 in `docs/reviews/task-T3.1__prof-or__r3.md`, which is by another prof-or context.
- `experiments/tests/dispersion_t31.py` at a92ca36da794e28a9800f7cd28589464fc1b0a41, by reading with `git show`: `gap`, `summary`, the constants.
- `./h check`: 16 PASS, nothing else.
- **Limits.** Reading only. I ran no test, simulation or placing script and did not work out the two sha256 values. I did not open run R-20261228-075748-9b7ae1; its results are the author's statement in event 3710. No M5 sales or price value, no score of an arm, and no world key, hash or draw of a real store was read or worked out. I opened no other report of this round or of round 4. The brief hints at no verdict.

## Findings
- **No blocking, major or minor finding.**
- **My findings of event 3675 are answered.** The words stand in Y7.1 as given, with the one change, and Y7's line "Favours" now says that H4b leans both ways.
- **The change in Y7.1 is right, and better than mine.** "A larger one in the comparison with `heuristic` (C2.1) than in the one with `pto` (C2.2)" keeps the meaning, a lean against `ppo` that is larger in C2.1. My "a larger one against `heuristic`" could be read as a lean against `heuristic`.
- **Y11.12 says what the rule of 20 is for.** One item at one store has one fitted dispersion, so counting it once in each of up to seven worlds would let three item-stores pass as 21. Reading the rule by figure is right too: a class can have enough item-stores for its share and too few selling 1 a day or more for its median. The text agrees with D-0383 and with the script, which counts distinct item-stores behind each share and each median and compares each with 20.
- **It opens nothing new.** The limits of 10% and 0.80 and the pooling over worlds stay as D-0273 has them. A limit crossed by a figure with enough item-stores behind it still asks for a decision, whatever the other figures show. With too few behind a figure, the script does not answer no; it prints "prof-or rules". I accept this reading of the rule.

## Questions
None for the author. prof-stats' answer on Y7.1, which I asked for in event 3675, is asked for in this same round.

## Verdict
pass, for the supplement at 60e03bc as far as my items go: Y7.1's change, Y11.12, and Y9, which I accepted in event 3675 and which the author's table lists as unchanged. I do not judge Y1 to Y6, Y8, Y10 or the rest of Y11; those have their own reviewers. The pass holds as long as the wording of Y7.1, Y9 and Y11.12 stays. If prof-stats asks for another wording of Y7.1, I need to see that block only.
