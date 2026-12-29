<!-- task:T2.8 | reviewer: test-engineer | verdict: pass | 2026-12-29T17:59:45Z | S-0445 -->
## Evidence checked

Round 2. Read: the package; docs/review_responses/T2.8-round1.md; page sections 3 to 8; D-0585, D-0586, D-0587, D-0601; the diff of ladder.py, cover_split.py and their tests since round 1; result.json, stdout.log and the harness's record of R-20261229-174552-ed945c. Tests ran on a copy of HEAD (534952fc, by `git archive`) in scratchpad/test-engineer-t28-r2 with mg-22-env, whose installed storegym equals src/storegym (`diff -rq`, no output).

1. **The run against section 8.** Commit b88511e0, clean, exit 0, the command on the page, the three named inputs, the same six freezes as runs 1 to 4. `full_set` true, `replayed` 180. Against R-20261229-154813-15cd02 (compared by program): `per_world`, `inputs`, `world_families`, the clip table by class and every metric that both runs have are equal; `full_set` is the only new metric. No code under src, no arm and no runner changed between runs 1 to 3 and this one, and nothing under src, experiments, analysis, tests, scripts or configs changed between b88511e0 and HEAD.
2. **The ladder, recomputed again** from the three episodes.jsonl by my own program: 36 of 36 worlds strictly in order, 180 and 179 of 180 pairs in the two orders, 177 clipped of 1,620,000 SKU-days, and the new run's means within 1e-6.
3. **The rule for what opens.** I wrote D-0585, D-0587 and D-0601 out a second time and compared with `capacity_groups()` on 20,000 random constructed tables, with open and closed totals and none to three open classes: 0 differences.
4. **What opened.** medium 5 items and short 5 items, both open; non_perishable 1 item, closed; the total 11 items, closed. Given these numbers of items, D-0585 allows this result and no other: what is left after the open classes is one item, so the total gives its number only. No `share_bound` stands beside the closed class or the total, and no field but the four of D-0601 stands in any group. The log holds `metrics` only.
5. **Tests.** test_ladder.py: 36 passed in 96.32 s. test_cover_split.py: 25 passed in 4.04 s. Together the 61 of the package.
6. **Faults.** 19 planted by me, one at a time, without the six ladder tests that play a run. The nine that survived round 1 are now all caught, each by a new test. Of ten new ones on the repaired lines nine are caught: four items open a group; items counted by world; the rule on the remainder gone; the total keeps `share_bound`; `sku_days` back; exactly 1 per cent in words; a verdict on a part of the set; figures over all covers; lost over sales instead of demand. One survives, see the findings.
7. `./h check`: 17 lines, all PASS.

**Correction to my report of round 1:** its point 7 says that I ran part of the test file for the last seven faults of ladder.py. It was the last eight. Counts and findings there do not change.

## Findings

Round 1: the blocking finding is resolved by the new run. The three major ones are answered: D-0586 replaces D-0537 and limits the wording, and the missing tests exist and catch their faults. The five minor ones are done.

- [minor] **The lost sales must not be read as sales lost to the shelf.** The figures are what `basestock` loses on SKUs with a short cover, for any reason. Capacity bound on less than 1 per cent of those days, and the arm never reads its capacity, so it holds no order back because of it. For comparison, the arm loses 8.5 per cent of all demand units over the whole stores (from run 3's records). The short covers are also selected by demand that is high against capacity, and capacity comes from the same 28 days that the arm first estimates from. The decision on P39 and any text should say this beside 11.1 and 18.5 per cent, and that the binding share is that of one simple policy: an arm that holds more stock can meet the limit more often.
- [minor] **Section 8's expectation was wrong for the class short, and the result should be written as such.** It expected short closed and the total open; short opened and the total closed. The page left the decision to the program's own count and said that this analysis takes more covers than the count's run, so the rule was not bent. A line after the run should say what came out, and that D-0585's sentence on the total with a remainder of five did not come true.
- [minor] The condition on pairs in `full_set` has no test. With only the 36 worlds asked for, the 30 tests I ran stay green, and the other six use two worlds. A constructed set of 36 worlds with fewer than five seeds would catch it. The code is right today and the run has 180 and 180.
- [minor] Page section 7 has a broken sentence where the `g·h` check was taken out: "The program checks plays no arm."

## Questions

Answers to the package's:
1. Is what opened the fixed rule and nothing else? Yes (points 3 and 4).
2. Is the second sentence of the acceptance met? Yes. It asks for groups of five SKUs or more. Both classes that have five give how often capacity binds and what is lost; "less than 1" per cent is an answer to "how often" and is enough to judge D_cap against a limit of 5 per cent. The closed class is under five, and the total is closed to protect it.

Open, not mine to settle:
3. D-0601 names as its own test whether the lost units and the lost share give the number of cases back. I did not try, as my limits ask. It rests on the integrity-auditor's look at the record.
4. Not checked: the world files, blobs and by_sku.jsonl, all closed to me. So the items per class, the lost units and the lost share are the program's; I checked its rule and its code on constructed stores and not on the study's worlds.

## Verdict

pass. The order holds on all 36 train worlds by the rule fixed before the runs, the short covers are reported for every class of five items or more under a rule recorded before the run, and the count of growth and chance follows D-0561 with its wording limited by D-0586.
