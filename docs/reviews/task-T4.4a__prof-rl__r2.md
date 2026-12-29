<!-- task:T4.4a | reviewer: prof-rl | verdict: pass | 2026-12-29T18:35:06Z | S-0445 -->
Round 2. The tracker entry and the integrity-auditor's report stayed closed. As in round 1: the second use of 9.6 goes back to my own ruling (event 4419); I wrote neither the program, the page nor D-0578. All costs below are constructed.

## Evidence checked
- **Opened:** the package, docs/review_responses/T4.4a-round1.md, the whole page T4.4a-expected.md, D-0551, D-0578, the lead's notes on T4.4b (events 5140, 5167, 5196, 5398), experiments/llm_cost_rule.py, parts of its tests, protocol 10.4's outage limit.
- **Runs from main**, both at f89dc69d, not dirty, exit 0, mock: R-20261229-181909-8de943, 363 passed. R-20261229-181945-cc16d1: `breaks` 83, `caught` 83, `survived` 0, `error` 0, `selections_passed_unchanged` 17. `git diff --stat f89dc69d HEAD -- experiments src` is empty.
- **`./h check`:** no FAIL; one WARN on C4, waived.
- **My own copy** (`git archive HEAD`, scratch folder prof-rl-T4.4a-r2): the author's tests, 363 passed.
- **The sum again.** A new sum of mine against `again()` on 20,000 random inputs in the new form (absent arms, passed-over arms, three fees, `declined_at`): step, number of attempts, `tell_hari` and `go_on` agree on all; steps 0 to 7 all reached.
- **Whole program on constructed logs**, second decision from step 4 (`llm-A` 0.09, `llm-B` 0.036, practice 0.12):

| Case | Unspent | Step, pairs | What the output shows of it |
|---|---|---|---|
| no outage | 650 | 4, 12 | mean 0.0900 |
| 18 fallback days in one episode, which stand | 650 | 6, 6 | mean 0.1215, asked again 0.00, nothing else |
| 19 days, asked again | 800 | 4, 12 | mean 0.0900, asked again 13.68, 4 outages |
| an outage from day 0, its run among `--inputs` | 800 | 4, 12 | a line: the run, "guard", 13.68 |
| the same, its run not named | 800 | 4, 12 | asked again 0.00, nothing else |
| a dear guard pair | 800 | 6, 6 | mean 0.1950 |
| the same, left out under a decision | 800 | 4, 12 | a line: `w2/1030`, 180 days, 54.00, D-0601 |
| the dear guard played, the evaluator's run named, the guard among `--inputs` | 800 | 4, 12 | a line: the guard's run, 70.20 |
| the same, the guard not among `--inputs` | 800 | 4, 12 | the word "evaluator" in the table, nothing else |

- **Refused, as claimed:** a left-out name that is in no log, and a left-out episode of the evaluator.
- **Not checked:** the 83 planted faults were not run again by me; the author's 1342 tests are not registered and I did not repeat them. No real call log exists. The folders of T2.9's runs stayed closed.

## Findings
- [major] **Two statements that the input makes are not printed, though section 6 says that the program prints each of them.** (a) That no guard was played, if an arm stands at the evaluator's cost. 9.6 allows the evaluator only then. In my last case this choice gives 12 pairs in place of 6, as a silent `left_out` did in round 1, and it needs neither a decision nor a reason. (b) That `--inputs` names every earlier run. If one is missing, the table says "asked again 0.00", which reads as a finding and is only what the named runs show. The program cannot know either. The table of section 6 and event 5398 give both to a person, so I do not block. But that person needs the line in front of them: "llm-A stands at the evaluator's cost: the input states that no guard was played", with a reason or decision as for `absent`; and "asked again" worded as "in the runs named". Answer in writing before the first calculation, and at the latest have it in place before the second decision.
- [minor] The output shows the "under" side of S1 and not the "over" side. In my second case 18 standing days halve the pairs, and the reader sees only a higher mean. The log has `counted_as`, so the amount booked for transport fallbacks that stand can be printed beside the one for calls asked again. Hari is told of that step and could then see its cause.
- [minor] S1's row says "after up to 18 days". 10.4's limit is a tenth of the days of one episode, so each episode of the guard can have 18. Say "in an episode".
- [minor] The amount asked again covers the runs behind the arm's cost of a day. Outages in the runs of attempts that were not kept do not show there. One sentence on the page is enough.

**The package's questions.**
1. *My two majors of round 1:* closed. The row of S1 is right in both directions, but for the word on episodes. `left_out` now needs a decision, refuses what 10.4 does not leave out, and is printed with its days and cost.
2. *Can a reader judge whether the free tenth still holds?* Yes, for the runs that are named. With the amount asked again, the days, the mean and the number of outages, a reader can compare the share lost so far with the tenth. In my case it is 13.68 on 360 days at 0.09, so 42 per cent of the mean's cost, against a tenth that is 11 per cent of the limit. For runs that are not named, see the major finding.
3. *D-0578:* option (b) is right. Refusing whole episodes would stop a correct calculation.
4. *Can a cut still be chosen by what somebody has seen?* Not silently through `left_out`, a forgotten arm or another model's run. It can through the choice between guard and evaluator, and through an untrue reason in `absent`, which is at least printed. Only the check against the records closes these.

## Questions
1. Who compares, for each arm that stands at the evaluator's cost, the record of 9.5 that no attempt was kept, and where will the output ask for it?
2. Will the brief of T4.4b have the auditor list the arm's broken-off runs from `./h run list` before reading "asked again"?

## Verdict
pass. The acceptance is met. The sums agree with a second calculation of mine on every input that I tried, the two major findings of round 1 are closed, and what used to move the step in silence is now refused or shown. The remaining major finding changes no sum. It concerns two statements that already have a person and a record assigned to them but no line in the output, and I ask for a written answer before the first calculation.
