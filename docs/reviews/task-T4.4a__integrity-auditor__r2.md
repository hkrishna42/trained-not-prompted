<!-- task:T4.4a | reviewer: integrity-auditor | verdict: pass | 2026-12-29T18:37:39Z | S-0445 -->
## Evidence checked
- Read: the package (round 2 first); docs/review_responses/T4.4a-round1.md; T4.4a-expected.md sections 6 and 9; D-0578; the whole of experiments/llm_cost_rule.py at f89dc69d and its difference to 6e07d5bf; the difference of its tests; experiments/tests/breaks_t44a.py; protocol 9.5 and 9.6; the lead's notes on T4.4b (events 5167, 5196, 5398).
- History: page (146b1b1c), then red tests (f2a9cd8e), then code (1e8e0ac6), then the fault program (2dd8a05e). Program and tests have not changed between the merge and 66f4b5a7, from which I made my copy.
- Runs, both smoke, mock, commit f89dc69d, clean, from the main checkout: R-20261229-181909-8de943 has 363 passed; R-20261229-181945-cc16d1 has 83 entries, all "caught" with exit 1, and the sha256 of program and tests that I get for my copy.
- In a scratch copy (git archive): 363 passed. The first mode's functions are not in the difference; its three tests on fixed bytes pass.
- The rule again: my own version of 9.6, written in round 1 from the protocol, against again() on 60,000 random inputs (seed 20261229): 0 differ in step, attempts, go_on and tell_hari. In round 1 1,696 differed in tell_hari.
- Round 1's moves again on constructed logs: a forgotten arm, one run under two arms, a practice log of another model, a string or an unknown episode in left_out are refused, each with a message that names it. A dear whole episode left out still moves step 3 to step 1, and is now printed with 180 days, 48.60 USD and the decision.
- Scores: a marked text in every otherwise empty log field came out in no output and no refusal of the new code. It came out only when it stood in the charge, the model or the reserve itself.
- 14 faults of my own on the new code: 12 noticed, 2 unseen (finding 3).
- ./h check: no FAIL; one WARN, my waiver of today for a run of T2.9d.
- Probe programs: /private/tmp/claude-501/s/266707906230/scratchpad/integrity-auditor-T4.4a-r2/probe/. All costs in them are constructed.
- Not done: ./h check --deep and ./h scan --all (load); the author's 83 faults were not repeated, I read their run; the run of 1342 tests is not registered and I do not rely on it; no real call log exists; S1 to S7 are prof-rl's.

## Findings
The five majors of round 1 are closed: 1, 2 and 5 by a refusal or a corrected rule, 3 and 4 by what is printed and by the table of section 6.
- [minor] 1. One way round left_out remains. If the guard's two episodes, or the six of practice, stand in several runs and one run is not named, that episode is out of the mean without an entry. In my case the dear guard episode, in a run of its own that was not named, moved step 3 (12 pairs) to step 1 (24 pairs). If --inputs names the run it is printed as having given nothing; if not, the only trace is "Episodes 1" in the table. Two of six practice episodes pass in the same way. It needs a false statement on `runs`, which the table holds against the record of 9.5, so I do not count it as open. But the reader has to know the right number. The program could print "1 of 2"; a refusal would be wrong, since 9.5 allows a guard with fewer worlds. Until then the number of episodes belongs into the table of section 6 and into T4.4b's brief: guard 2 for the frozen version, practice 6, evaluator 2, or 1 from step 5 on. The note of event 5398 asks only for the runs that were broken off; it should ask for every run of the arm's guard, evaluator and practice.
- [minor] 2. The same holds if the evaluator is named although a guard was played: refused by nobody, shown only if --inputs has the guard's run. The table names the record for it.
- [minor] 3. Two faults that no test notices: a decision ID that only begins with "D-", and the sentence "He may raise the cap in place of the cut" taken out. The code is right in both.
- [minor] 4. An attempt may change the call parameters (9.5), and the log has them in `request`. The output does not show them, although they would help to tell which version was priced.

## Questions
None that has to be answered before the pass. Finding 1 asks the lead for one line in T4.4b's brief.

Answers to the package's questions:
- Are the five majors closed? Yes.
- Is what the program cannot check visible enough, with the table and the two persons? Yes, with the number of episodes added (finding 1). I take on the check before the second decision is on file: each stated entry against its record, and the runs of every arm against the run list, by episode.
- D-0578: refusing what a log contradicts and showing the rest is right. Can a cut still be chosen by what somebody has seen? Not in the rule, and no longer without a trace through left_out, absent or models. It can be done by a false statement, above all by a run that is not named; that is for the check against the records to find, and the output alone does not prove its absence.

## Verdict
pass. The program now refuses what the logs contradict, prints what it cannot know, and its rule agrees with my own reading on every input that I tried. What is left needs a false statement in the input, and each such statement has a record and a person to hold it against. The pass is for the program on constructed costs. It says nothing on a real calculation, whose input I check when it exists.
