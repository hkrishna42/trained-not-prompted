<!-- task:T4.4a | reviewer: integrity-auditor | verdict: revise | 2026-12-29T16:19:21Z | S-0445 -->
## Evidence checked
- Read: the package; docs/review_responses/T4.4a-expected.md; D-0551, D-0511, D-0487, D-0473; event 4419; protocol 9.5, 9.6, 9.7, 10.5, parts of 10.4, the rows of 10.10; experiments/llm_cost_rule.py whole; the second mode's tests; the log format in experiments/llm_client.py; converse() in experiments/evaluate.py.
- History: merge 6e07d5bf and its commits. Page (5eee1311), then tests (498c5e26), then code (107df788). The change of section 3.3 is in 107df788 and is what section 8 says it is. The program is unchanged from the merge to 3011c5cc.
- Run R-20261229-161151-ae0669: smoke, mock, commit 16630d50, clean, 299 passed in its stdout.log. I ran the same file in a scratch copy at 3011c5cc: 299 passed.
- First mode: the program of daaabd9b, put into a scratch copy, gives the hashes that the tests hold (3 passed), and the 111 tests as reviewed at daaabd9b pass on the new program.
- The rule: I wrote 9.6's second use again from the protocol's text and compared it with again() on 60,000 random inputs (seed 20261229), about a third of them on a limit or one cent below. Step, number of attempts and go_on were equal in all of them. tell_hari differed in 1,696, all of one kind (finding 5).
- Scores: I put a marked text into every otherwise empty field of constructed log lines and into the context, and ran main() once with success and through twelve refusals. The mark came out in one case only: when it stood in charged_usd itself, the field for the cost.
- Twelve faults of my own in a scratch copy: eleven noticed, one unseen (finding 4).
- `./h check` in the main checkout: all PASS (C0 to C16).
- Probe programs: /private/tmp/claude-501/s/266707906230/scratchpad/integrity-auditor-T4.4a/probe/. All costs in them are constructed.
- Not done: `./h check --deep` and `./h scan --all`, because of the limits on load; no real call log exists to trace; the author's 45 planted faults were not repeated; S2 to S7 were left to prof-rl.
- Departures: I opened the tracker entry with `./h task show T4.4a` in the same step in which I first read the limits, which ask to leave it closed. It held the acceptance and the start record, no report and no opinion. My scratch copy is a `git clone --shared`, as the limits said when I made it; they now ask for `git archive`.

## Findings
- [major] 1. A forgotten arm changes the cut and nothing says so. On constructed logs with three arms the second decision gives step 3 (12 pairs). The same input without llm-B gives step 1 (24 pairs), and neither the printed text nor result.json has a word on llm-B. Section 6 lists this as something the program cannot check. It can still print which of the arms open at T4.3's step are not in the input, so that each absence has to be explained.
- [major] 2. The model behind an arm's cost is neither checked nor shown, although every log line has it (`model`, and `request`). One run named under both llm-A and llm-B is accepted, and moved step 3 to step 1 in my case. A practice log of another model than llm-A's is accepted for llm-A-practice. No model ID appears in the printed text or in result.json. The settings are compared within an arm only (line 191), never between arms.
- [major] 3. `left_out` can take a dear, complete episode out of the mean. With one guard episode at three times the other's cost, naming it moved step 3 to step 1. The printed table then shows 1 episode in place of 2 and no name. 10.4 leaves a pair out for both prompts, so a complete episode can be left out rightly, and a refusal may be wrong; but it has to be seen. Beside it: an entry that matches no episode is accepted silently, and so is a plain string in place of a list, which then matches by substring (line 172). This is the one input by which somebody who has seen the costs can choose the cut without naming a wrong run.
- [major] 4. What the program cannot check is not visible enough. The printed text gives source, episodes and days for each arm. It does not give the run IDs, the unspent amount, the fee, T4.3's step, `left_out` or `passed_over`. These stand only in result.json under second_use.input, and no test holds that they do: with `input` removed from what is written, all 299 tests pass. Section 6's list is also short: `step`, `last_step`, `declined_at`, `fee`, `iterations`, `usd_per_iteration` (typed by hand, "at T4.3's cost"), `left_out` and `passed_over` are equally stated and unchecked.
- [major] 5. At the second decision `tell_hari` is false when pairs are cut. From step 1 with an amount that reaches step 3, result.json says step 3, 12 pairs, tell_hari false. Line 303 compares with `last_step`, which this input may not have, and so with the step itself. 9.6 lets Hari raise the cap in place of a cut at exactly this point, so a recorded "no need to tell him" is wrong where it matters most. The printed text does not say that the step fell either.
- [minor] 6. Any 30-day episode, of any seed and world, is labelled "T4.3" (lines 197 to 199). It is open to the warning only.
- [minor] 7. The result is to be kept from the author of the prompts (known weakness 3; event 5167). Beside the run's folder there is a second way to them: an open question to Hari is printed by `./h brief` and in docs/sessions/LATEST.md. The brief of T4.4b should say by which route Hari is told, and in what words.
- [minor] 8. The program that planted the 45 faults is not in git, so "all 45 are noticed" cannot be checked. My twelve are no replacement.

## Questions
1. Can a cost from the wrong model, or one run under two arms, be refused from the log's own `model` field? If not, why not?
2. Which arms does the output name as absent, and where is the reason for each absence recorded?
3. How does a reader of the output learn that an episode was left out, which one, and under which decision of 10.4?
4. Against which file is `usd_per_iteration` held, and who does it, before the second decision is recorded?
5. What should `tell_hari` mean at "llm-v1"? If it has no meaning there, why is it written?

Answers to the package's questions to me:
- Can a score reach the person who tunes? Not from a log through the output, the messages or the refusals, as far as I could provoke it. Free text typed into `left_out` is echoed in result.json. The step and the number of attempts can reach them by the run's folder and the brief (finding 7).
- Can a cut be chosen by what somebody has seen? Not in the rule: the order is fixed and nothing leads back up. Through the input, yes (findings 1 to 3).
- Is what cannot be checked visible enough? No (findings 1, 2 and 4).

## Verdict
revise. The arithmetic is right, the first mode is unchanged, and I found no way for a score in a log to come out. I found no fabrication and nothing that stops the project. But this program sets the number of pairs of H1, H3 and H5, and three slips or choices in its input move the cut from 12 pairs to 24 with little or no trace in what it prints, while the log already holds part of what would show them. I would pass it once absent arms, the model, the runs and the left-out episodes are shown (or refused where the log decides), with a test that holds the input in the result; once the list in section 6 is complete; and once tell_hari is right or absent at the second decision. A written answer with evidence can take the place of any of these changes.
