<!-- task:T2.10 | reviewer: prof-stats | verdict: pass | 2026-12-29T16:55:50Z | S-0445 -->
## Evidence checked
**The conflict, as before.** The role of prof-stats had a hand in T2.10a's rules (events 3132, 3156, 3366, 3591, 3804, 4249; D-0374) and passed the fit under this report (event 4824). By D-0577 this pass covers two things: each verdict against the frozen rules, and the page's figures and sentences against their runs. Whether the rules are good, whether G2 can wait for T2.10b, and the sentence on the quarters are prof-or's. I have not opened prof-or's report of this round.

**Opened.** The package; `T2.10-round2.md`; the whole difference of the page from 778e5e84 to HEAD; event 5253; protocol 8.6 (the sentences on mean prices and on what the levels do not cover) and the row of 11.2 on the exaggerated response; env_spec 5.2, "What clipping does"; the calibration report's lines on the lean.

**Nothing else moved.** Between 778e5e84 and HEAD no file changed under `analysis`, `src`, the definitions or the run. Six freezes intact, `./h check` without a FAIL. So the verdicts and compared numbers are those of round 1, where the frozen rules gave the printed verdict in all 18 open rows that have one.

**The rule on the links, worked out again** from the printed digits, with the root of (1 + r) / (1 - r):

| Row | Link | Widened interval | Limit |
|---|---|---|---|
| high days, group 4 | 0.467 | -0.003 to 0.015 | 0.016 |
| zero days, group 1 | 0.151 | -0.009 to 0.016 | 0.027 |
| zero days, group 2 | 0.664 | -0.033 to 0.039 | 0.050 |
| zero days, group 5 | 0.872 | -0.050 to 0.018 | 0.050 |
| daily sales, group 1 | 0.488 | -0.090 to -0.017 | 0.050 |

Each sentence of the page on these rows holds. In group 5 "a difference is there" would go from a link of about 0.52, so "well below" 0.872 is right.

**My three major findings of round 2.**
- *Links.* Met. The page tells the two looks apart, puts 0.151 on the interval it belongs to, and writes group 5 as a condition with both cases. The auditor's correction makes the second case more careful than my own wording was.
- *The 8 percent.* Met. 27.2 / 8 is 3.4. The bound, its limits and "it does not tell how many" stand together. "Unlikely" is a judgement, and the page calls the comparison a bound and no verdict.
- *The lean.* Met. The page says that a caution is taken back, that this came after the result was known, which texts in force say otherwise, and that D-0580 is a draft without Hari's approval. The signed part names our own trained policies.

Both minor ones are met.

**Not checked.** `blobs/`; the Gruen and Corsten guide, which I know from event 5228 only; the draft of the amendment itself. No test was run, since no code changed.

## Findings
- [minor] Section 1.1: "any lead that an arm earns by cutting prices ... is too large in the simulator". That holds in money. The study's score divides by the gap between naive and oracle, and env_spec 5.2 says that this gap grows too, because the oracle gains from the same cuts. So the sign is not shown for a lead in NS. I asked for this sentence and left that out. "In money" would make it exact.
- [minor] Section 1.1 names the calibration report's section 5 for the lean towards H1 and H2. Its section 6.1 says it as well ("the lean is towards H1 and H2"). If T2.6e's repair changes both places first, the bullet has to follow, since it says what "texts in force still say".

## Questions
None that must be answered before the pass.

## Verdict
pass. The acceptance asks for generated figures on daily sales, zero days, the weekday pattern and the price response, and for plain words on where the simulator is unlike the data. The figures are there and agree with their run. The opening names the four unlike rows, the long runs and the level of demand, and the page says what it cannot settle and why. I would put my name to it as an account of what these 180 days show.

What the pass does not cover: the count on dependent weeks (T2.10b) has not been made, so the intervals of the rows with strong links are probably too short. The test stores were not compared. The held-out days also chose the model. The page says all three.
