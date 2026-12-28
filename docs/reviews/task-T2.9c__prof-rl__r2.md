<!-- task:T2.9c | reviewer: prof-rl | verdict: revise | 2026-12-28T18:20:46Z | S-0445 -->
## Evidence checked

Round 2, on the page's second version. By reading; no test was run and nothing was computed.

- **The page:** `docs/review_responses/T2.9c-supplement.md` in worktree `agent-abac7734da7f554e8`. I read the head, U1 to U15, U19 to U21, U23 to U25, U12, U14, "What else", "Seen, not changed", "Whose approval" with the words for Hari, and the deviations table. `git show --stat 3f62f339...` confirms that this commit touches the page and its answers. I did not compare the file with the commit byte by byte.
- **The answers:** `docs/review_responses/T2.9c-round1.md`, whole.
- **What changed since round 1:** `protocol-round1-to-2.diff` and `env_spec-round1-to-2.diff` in `scratchpad/t29c-lead3/`, whole.
- **The placed text of case 1** (`t29c-lead3/after/protocol.md`): most of 4.2 and 4.3; 4.7's rule against end-games; 5.4 on small gaps; the part of 7.1 on official runs outside the test worlds; 8.8; 9.1; 9.4 to 9.7; 9.8 up to the policy's process; 10.1 to the start of 10.3; 10.4 from the second failure of an episode on; 10.5; the end of 10.8. In 10.10 and 11.1 I read the rows that changed.
- **Decisions** D-0503 to D-0508, whole. D-0509 and D-0510 were not opened.
- **Runs, by their files:** R-20261228-180951-20c7a4 (`stdout.log`): twelve placements, each old text found once; the ten tests pass on cases 1, 3, 4, 5, 6 and on 1 with U21; the hashes are those that the page names. R-20261228-171750-ac5d7c (`result.json`): 20 curve episodes, 66.17 seconds, so U10's 33 minutes for 600 episodes is right as hand arithmetic.
- `./h check`: PASS on every line, C0 to C15, ledger at 4624 events. `./h run list --kind official`: empty, so no arm has been on a test world. `harness/tasks.json`: T3.6 depends on T3.5, and T3.7 on T3.3 and T3.6 only. T2.9c is still `todo`.

**Round 1, finding by finding.** "Settled" means settled in the placed text and not only in the answers.

| Round 1 (event 4568) | Now |
|---|---|
| blocking, a reply of another model stands (U5.2, U5.1) | settled: 4.2, 9.1, 9.7, 9.8, 10.4, and the rows of T4.3 to T4.6 |
| blocking, `ppo`'s pilot (U13, 4.3) | settled for the threshold and for reruns; one opening on `E` is left (major 2) |
| blocking, cut 7's lean and the order of the loops (U25) | the lean is named everywhere; the order is fixed, but it does not do what it is there for (major 1) |
| major, an error of our account | settled |
| major, one wording for four cases; the settings of the call | settled for `pac`; the same gap is left for the reflection (major 3) |
| major, what the reader of the policy files looks for | settled |
| major, the larger test after a failure; `ppo-ref` | settled, but for a word (minor) |
| major, U4 stops at 0 | settled, but for one edge (minor) |
| the seven minor ones | settled |

**The points put to me**

- *Point 3 of the answers (a new `E`).* The rule is right. That attempts made under the old `E` stand is not harmless: major 2.
- *Point 4 (the row for T6.2).* Agreed. Without it no task carries the test. One word in it is ambiguous (minor).
- *Third departure (a rate limit).* Agreed, and the clause is better than my words. A limit that a larger request meets every time does not pass by itself, so it stays an error of the account and cannot be charged to the attempt.
- *The author's own rule on a late raise at cut 7.* I find it sound. It is the strict answer and leans against our own claims. Whether it goes beyond what the error rate needs is for prof-stats. Hari has to be told of it (minor).

## Findings

- [blocking] **U25.2, 9.6, "A raise that comes after a test score": the rule covers two dates of a raise, and the text itself has a third.** It holds if Hari raises the cap "at this decision or at T4.3's". But 9.6 also sends him the question while prompts are tuned ("nothing more is spent until he has decided (cut 7)"), and so does a budget stop in tuning (10.4, 10.5). *Case:* he has released `tier1-v1` early, and `ppo`'s scores on the pairs of `P_LLM` have been read. Before attempt 5 not even cut 6 fits. He raises the cap, by much. At the second decision everything fits 24 pairs, and no raise is made "at this decision". By the letter H1, H3 and H5 are then tested on pairs that were bought with `ppo`'s scores known. That is the defect that this rule was written against, and it is D-0503's own sign that it is wrong. The changelog row and the row in 11.1 already promise more than the rule gives ("a raise of the cap after a test score changes no tested pair"). *What settles it,* in 9.6: "If any score or profit of an official test run had been computed when Hari raises the cap, at whatever time before the first official run of `llm-v1`, H1, H3 and H5 are tested on the pairs of the step that the second decision's calculation gives with the cap as it stood when the first such score was computed, and that step decides which of them are confirmatory." The rest of the paragraph can stay. 7.2's and 7.5's "without a raise that came after a test score" then fit as they are.
- [major] **U25.2, the order in step does not share the loss at cut 7: the first model by name takes all of it.** My words of round 1 asked for the order and missed this. The text says that the work the calculation was made for is left out "as 10.4 says", and 10.4 says that the loop then ends; after that "the calculation is made again for what is left". *Case:* two models, and attempt 3 of `llm-A` does not fit. Its loop ends with attempts 0 to 2. The six attempts that it loses, twelve full episodes, are no longer in the sum, so attempt 3 of `llm-B` can fit, and `llm-B` plays all eight. `llm-A` is also the prompt behind the practice arm and the other side of C3.2 and C5.2. So one model is hit first after all, by its name, and the words for Hari ("So that no model is hit first by our choice") say more than the rule does. *What would settle it:* "If he does not raise it before an attempt, the largest number of attempts that fits, the same for every prompted model, takes the place of 8. It is worked out from the same costs, with every guard and the practice episodes kept in the sum." This also keeps the guard and practice from being what is lost. Another rule fixed now would do, or a written reason for the present one with this lean named.
- [major] **U13.5, point 3 of the answers: attempts of `heuristic` and `pto` under an old `E`.** The item says that the rule on the pilot leans "against `ppo` where only some seeds crash, and otherwise nowhere". *Case:* attempt 0 of `ppo` crashes late, `pto` goes on with attempts 1 to 8 at the first `E`, and the new pilot is rising and doubles `E`. Eight of `pto`'s attempts then had half the fitting budget that every attempt of `ppo` has. That leans towards `ppo` in C2.2, under a headline of equal budgets. If the new `E` is smaller, it leans the other way. T3.6 follows T3.5 in the task list, so waiting is already the plan, but the text does not say so for a pilot that is made once more. *Words* for the end of the block: "No attempt of `pto`, and none of `heuristic` from 6 on, starts before that pilot is read." It costs waiting time only. If the author prefers that such attempts stand, the lean has to be named in the item, the table and the deviations line.
- [major] **"Seen, not changed", point 2: the settings of the reflection's call.** The page now closes this gap for `pac` and leaves it open for the practice arm. U5.3 on the same page makes it cost something: a reflection that times out leaves the playbook as it was, so the arm loses one of six lessons, against C3.1. With nothing fixed, whoever runs it can also change the reasoning setting after the first summary has been read. *What settles it:* place the author's own words in 9.7: "Its time limit, its limit on output and its reasoning setting are fixed with the prompt", and add to them "before the first practice episode". T4.5's row then asks for the settings beside the prompt's hash.
- [minor] **U25, the words for Hari on a late raise.** They say that "the tests keep the smaller number". At cut 7 there is no smaller number, and none of the three is tested. Add: "and if not even 6 pairs could have been paid for, those comparisons are not tested at all".
- [minor] **U5.13, a second name that turns out to be the same model.** A reply under another name is never used "until a decision shows" that the model is the same. The text does not say whether the reply that is already in the log then stands. Whoever decides can have read it, a policy file for instance. Add: "Such a decision holds for calls made after it. A reply logged before it stays unused."
- [minor] **U4.1, a median at or below 0.** On a dev world where `D` is 0 or less on three of the five seeds, a tenth of the median is no positive number, so a pair with a `D` of a few dollars is not "small". That is the world the rule should pass over first. Add: "or that median is 0 or less".
- [minor] **U10.1 and U10.6, "before its first official run".** The checkpoints of `ppo-ref` come out of training runs, and the page itself speaks of the final policy of `ppo` as "trained in official runs". If those of `ppo-ref` are official too, the test cannot come before the first of them. Say "before `arm:ppo-ref` is frozen", or "before its first episode in `shift-v1`".
- [minor] **U19, the cost of one iteration.** The item says that T4.3 "should" measure an iteration with the settings that are then fixed. No block asks for it, and U25 now carries T4.3's figure into the second sum. Add to T4.3's row: "one iteration of `pac` with the settings of 9.8's call".
- [minor] **U25, what a missing raise does to `pac`.** By 10.4 a loop of `pac` that waits at the cap ends with the version kept so far, which leans against C3.2. The item, 9.6 and the deviations line name H1, C5.2 and C3.1 only.

**Does each item name its lean?** Yes for U1 to U5, U10, U15, U19 to U21, U23 and U24. Not fully for U13 (major 2) and U25 (major 1 and the last minor). U16 to U18 have not changed in the diff, and I had nothing against them in round 1. I still prefer U20 to U21.

**On the brief.** It named no verdict and pointed me to the text. The author's list of weak points was useful, and the blocking point is not on it. Part of the text rests on my own words of round 1, and in major 1 those words were not good enough.

## Questions

1. If Hari raises the cap while prompts are tuned and a test score is on file, on which pairs are H1, H3 and H5 tested? Please answer with the sentence of the text that says so.
2. At cut 7 before attempt `i` of the first model, how many attempts does each prompted model end up with, and is that what is wanted?
3. Can an attempt of `pto`, or one of `heuristic` from 6 on, start before a pilot of `ppo` that is made once more has been read? If so, which way does it lean?
4. Are the training runs of `ppo-ref` official runs?

**Not checked.** U22 and env_spec's new sentences beyond the diff, and the statistics of U23 and U24, which are prof-stats'. The harness patch behind U6. The code (`keep.py`, `llm_client.py`, `evaluate.py`), which I read for round 1 and not again. No file was hashed by me; I compared the hashes on the page with those in the run's log. Cases 2 and 7, and 2, 5, 6 and 7 with U21, were placed and not tested, as the page says. Nothing on the page has code yet, so whether the rules can be built as written is not shown.

## Verdict

revise. The second version is much better: the three blocking findings of round 1 are answered in the text, and most of the rest is closed in words that I would sign. One hole is left in the rule that keeps the pairs of H1, H3 and H5 apart from known test scores. A raise of the cap during tuning is a case that 9.6 itself creates, and the rule does not reach it. It opens only after an early release by Hari, but the rule was written for exactly that case, and one clause closes it. The three major points are of the same size: a sentence each, or a written reason. With these answered I expect a short third reading of the changed blocks only.
