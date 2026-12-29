<!-- task:T4.4a | reviewer: prof-rl | verdict: pass | 2026-12-29T16:20:30Z | S-0445 -->
## Evidence checked
- Opened: the package; docs/review_responses/T4.4a-expected.md; D-0551; event 4419; experiments/llm_cost_rule.py; the second-use part of experiments/tests/test_llm_cost_rule.py; the log format in experiments/llm_client.py; protocol 5.5, 8.10, 9.1, 9.2, 9.5, 9.6, 9.7, 10.4, 10.5 and the row of T4.4a in 10.10.
- Order of work, by `git log`: hand cases 5eee1311, tests 498c5e26, code 107df788.
- `./h run show R-20261229-161151-ae0669`: 299 passed, commit 16630d50, not dirty, a mock run. `git diff 6e07d5bf HEAD -- experiments` is empty. `./h check`: no FAIL.
- In my own copy (`git archive HEAD` into scratchpad/prof-rl-T4.4a): the author's tests, 299 passed.
- An independent sum. I wrote 9.6's sum and rule again without calling the program's parts (after I had read the program) and compared step and number of attempts on 20,000 random inputs: all moments, all steps, three fees, loops ended, arms missing. 0 disagreements; every step from 0 to 7 was reached.
- Twelve planted faults of my own, one at a time: all twelve were caught. Among them: S1 the other way, a file line priced at 0, no fee, a total on the limit refused, cuts 2, 4 and 5 opened, cut 5 opened while tuning, attempts worked out with 12 pairs, a fall below `declined_at` not asked. The author's 45 are not in git, and I did not see them.
- The cost of a day on constructed logs (guard of two episodes, 0.09 a day, a failed try booked at 0.36):

| Case | Mean |
|---|---|
| no outage | 0.09 |
| 18 days of transport fallbacks, which stand | 0.1215 |
| 19 days, asked again by a further run | 0.09; the 13.68 booked for them appears nowhere in the output |
| two whole guard episodes, one dear | 0.195 |
| the same, the dear one named in `left_out` | 0.09 |

- Through the whole program, from step 4 with 800 unspent: the last two rows give step 6 with 6 pairs, and step 4 with 12 pairs.
- A disclosure: the second use of 9.6 goes back to my own ruling (event 4419), and D-0551 cites it. I did not write the program, the page or D-0551. T4.4a's tracker entry stayed closed until this was filed.

## Findings
- [major] S1 is the protocol's reading, but the page gives its lean wrongly and the output hides what it leaves out. (i) The page says that the other reading "takes pairs from everyone for one bad day of a provider". So does this one, up to the outage limit: 18 days of transport fallbacks stand, are booked at the reserve, and raise the mean by 35% in my case, while 19 days raise it by nothing. That follows from "booked" in 9.6 and "the days that were used" in 5.5, so the sum is right; the lean is under or over, by the length of the outage. (ii) D-0551 would be wrong if "the free tenth does not hold the outages", yet the second use prints neither the money booked for calls asked again nor how many outages the tenth holds, which the first mode does print. The program has the logs of the runs it plays from. Correct the row of S1, and show that amount beside each arm's mean, or say in writing who works it out before each calculation.
- [major] `left_out` takes any episode without a word. It accepts a whole, paid one, an episode of the evaluator (10.4 leaves out only a pair of the guard, or a practice episode), and a name that is in no log. It can move the second decision from 6 to 12 pairs, which decides whether H3 is confirmatory. The printed table shows only one episode fewer; the name stands in the echo of the input in result.json. A whole episode can rightly be left out, because 10.4 leaves a pair out for both prompts, so refusing is not the answer everywhere. But the print should name what was left out and its cost, and the end of section 6 should list it among the things that the input states and the program cannot check, with the decision of 10.4 to hold it against.
- [minor] Three more slips pass in silence although the program holds what would show them: one run named for two arms; an input that no arm reads (B's guard among --inputs while B's evaluator is named, against "if no guard was played"); an arm of the step that is not in the input. In my case a forgotten llm-B gave 12 pairs in place of 6. One printed line, "not in the sum" and "inputs not read", would do.
- [minor] S3: "over, by less than 6 days" is not certain. 9.7 gives the reflection its own limit on output and its own reasoning setting, so it can cost more than a day; the page's own constructed case has 1.00 against 0.12. With six calls it hardly matters. Correct the sign.
- [minor] The program that planted the 45 faults is not in git, so nobody can repeat that claim. My twelve support it and do not replace it.

## Questions
1. Before each calculation, who sees how much was booked for calls that were asked again, and where?
2. Which record does the auditor hold `left_out` against, and where does the output name it?

Answers to the package:
- S1: yes, it is the protocol's. 9.6 asks for the mean booked cost of the version's episodes, 5.5 counts for an episode with days from file what was booked for the days that were used, and condition 4 of event 4419 leaves outages to the free tenth. First finding for its lean.
- S2: right, by 9.6's "with the cost per day of the version kept so far".
- S3: right as a rule; its sign is not certain.
- S4: right. 9.6 keeps "every guard" in the sum before a round.
- S5: right. A change in either direction is told, against the calculation before.
- S6: right. 9.6 says "the same calculation", whose cuts are 1, 3, 6 and 7; at cut 7 the attempts fall for every prompted model alike.
- S7: right, by 9.6's own words.
- Fair chance for the prompted arms: the number of attempts falls for all prompted models together, the program never picks one, and it asks again when the number falls. Fewer attempts still lean towards `ppo` in H1; 9.6 already has the paper say so.

## Verdict
pass. The acceptance is met: the sums, the limits, the open cuts, the number of attempts and the three things that the warning says agree with a second calculation of mine on every input that I tried, and the readings S1 to S7 are the protocol's. The two major findings change no sum. They concern what a reader of the output can see, and I ask for a written answer to both before the first calculation, which is the one before round 1.
