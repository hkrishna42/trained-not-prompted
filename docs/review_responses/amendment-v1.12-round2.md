# Sixth amendment, round 2: the second looks and what became of them

The second looks were made on version 3 (0a72e254): prof-or event 5282 (A3, A6, A8, A10), prof-stats event 5285 (all items), prof-rl event 5286 with its
correction 5287 (A1, A2, A5, A7, A11), integrity-auditor event 5288 (A1, A5, A7, A11) and 5281 (what the pages may tell). The page is
`amendment-v1.12-draft.md` beside this file, now final; its last section lists the changed blocks, and takes the place of the section "Joined
sentences" of which round 1 speaks. Decisions: D-0593 (lead), D-0594 and D-0595 (protocol-author).

**Agreed by all who had them, and unchanged:** A1, A2, A3, A10. A8 was agreed too, with prof-or's caution on "many items". A4 was agreed in round 1.

"Taken" means that the words given stand in the text, or joined with another reviewer's where the third column says so.

| Item | Point | Answer |
|---|---|---|
| A5 | prof-stats, prof-rl, auditor: `ppo`'s trainer reads files that could never leave the list | The auditor's words, by the lead's ruling; they name every file that the other two name |
| A6.2 | prof-stats: with a stretch tier the time cannot be met | Taken, the closed file included |
| A6.2 | auditor (5281): the printed reason of a refusal comes to that office too | Taken, one sentence |
| A7.1 | prof-stats (a), auditor (2): how the arm works out its answers is left out | The auditor's phrase, by the lead's ruling |
| A7.1 | auditor (1): scores of other arms on the same worlds | Taken |
| A7.1 | prof-rl: a repeated episode meets three refusals | Taken, with 10.8 as a fourth |
| A7.2 | prof-stats (b), prof-rl, auditor (3): too wide, no evidence, runs that do not stand | Taken, joined as the lead ruled |
| A8 | prof-or: "many items" is not counted | Gone. L28 says it in words, the row of 11.2 has the two medians with their run |
| A11 | prof-rl, question 1: whose fault an error in `llm.py` or `text.py` is | prof-rl's line, by the lead's ruling, with 5287. The page tells Hari that it is a choice and what the stricter line would mean |
| A11 | prof-rl: 9.4 needs a block; auditor, minor: a pointer there | A11.8 |
| A11.4 | prof-rl: only official runs that play an episode | Taken |
| A11.5 | auditor (a), silence; prof-stats (b), all runs or none | The auditor's first condition, by the lead's ruling |
| A11.5 | auditor (b), a repair that forgives an arm's error; (c), a package | Taken |
| A11.5 | auditor (d), another arm's score in view; prof-rl, question 2 | Taken: any arm on the same worlds; Hari approves, and a claim holds with the episode and without it |
| A11.5 | auditor (e), runs that ended ok; (f), a fault made on purpose | Taken; the search comes before the two agree |
| A11.5 | prof-stats (a), an episode that is not completed | Taken. 7.1's sentences say "its own errors", which would be untrue here, so one clause has them name a fault of the lab's own |
| A11.5 | prof-stats (c), auditor, prof-rl: the measure for the repair | prof-rl's form with the auditor's three things. The check is another one (below) |
| A11.5 | prof-stats (d): the comparisons without these episodes | Taken, for the case that no score had been read; otherwise prof-rl's stricter rule |
| A11.5 | prof-rl: a reply that never reached the log | Taken |
| A11.5 | auditor: what a search cannot show | Taken, in two sentences |
| A11 | prof-stats: the Effect line is not complete | Taken, there and in the deviations table |
| A11 | auditor, minor: a profit can be on file | Taken in the misuse table |
| harness | prof-rl, auditor: before the first official run, by 4.5's date | D-0593 supersedes D-0589. A7 names the date and what follows if Hari declines |
| 8.6 | prof-or, to the lead, outside the page: T7.1a's sentence on the larger shelf also names the order target | Not in this page; the words stand in event 5282 |

## Two rulings that met the frozen text

Version 4 (7b9b3f59) left two sentences open, and the lead has decided both.

1. **A11.5, the check of a repair.** Nobody can play the days of a test, shift or variant episode with the repaired code: env_spec 14.7 and protocol
   4.1 serve these worlds to official runs only, and 7.1 counts every official run in this ledger as an attempt. So nothing sealed is opened. The
   retry stops at the first prompt that differs, a test on a train world covers the other runs, and the auditor's proof on dev worlds stands beside
   it (D-0595). For a run that ended ok this shows less than playing it again would, and the text says so.
2. **A8.1, the figures.** env_spec says of its numbers "None is a result". L28 says it in words, and 11.2 has the medians.

## What has to change in code, beside the list of round 1

| What | Where | Before |
|---|---|---|
| the record, for every official run that did not end ok, of whether a fault of the lab's own ended it; `lab-fault` under 7.1's condition for own errors if the episode stays missing; a claim with and without the episode if a score had been read; the descriptive comparisons without these episodes; stop 10 as in A7.2 | the counting and analysis code (T3.7f) | T3.7a's freeze |
| finished dev episodes of a model or of policy-as-code are played from file in a run of kind `dev` (A11.5, D-0595); today only official and `tune` runs do so (D-0560) | the runner (T4.2e) | the first repair that A11 lets in |
| the seven points of event 5288, read by checks C4 and C7, the runner and the counting code in the same way | the harness, which only Hari changes (D-0593) | the first official run on any test or shift world |
| point 3 of that list refuses a change to the arm's own file or to the simulator. By A11 `llm.py` is not the arm's own and `src/storegym/text.py` is not the simulator, so the harness has to read both as A11 does | the same | the same |
