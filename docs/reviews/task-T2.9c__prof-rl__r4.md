<!-- task:T2.9c | reviewer: prof-rl | verdict: pass | 2026-12-28T19:26:52Z | S-0445 -->
## Evidence checked

Round 4, on the page's fourth version. By reading; no test was run and nothing was computed.

- **The answers:** `docs/review_responses/T2.9c-round3.md` in worktree `agent-abac7734da7f554e8`, whole. Event 4664, and prof-stats' report of round 3.
- **What changed:** `protocol-round3-to-4.diff` in `scratchpad/t29c-lead7/`, whole. In the placed text of case 1 I read around the changes: 7.1 on training runs and on the planned pairs, 7.2 on the smallest p-value and a family's status, 7.3 on the bootstrap, 7.6 on secondary results, 13.2 from H1's sentences on, 13.4, and the rows for T6.2 and the campaigns.
- **The page:** the reasoning of U25, U26 and U27 whole, the opening of the words for Hari and those on U25 and U26, and the deviations lines of U25 to U27. `git show --stat bb326bfb...` confirms the commit and its two files.
- **Decisions** D-0517, D-0518 and D-0519, whole.
- **The table of places.** I tested it with a narrower search of my own on the placed text: `P_LLM`, `llm-C`, "T4.3's decision" or "calculation", "second use" or "decision". Every line that it found from section 0 on stands in a row of the table. I did not repeat the author's seven searches, and I did not judge each of the 114 lines.
- **Run R-20261228-191828-fa8022** (`stdout.log`): twelve placements, each old text found once; the ten tests pass on cases 1, 3, 4, 5, 6 and on 1 with U21; the hashes of case 1 are those of the package.
- `./h check`: PASS on every line, C0 to C15, ledger at 4686 events. `./h run list --kind official`: empty, so no arm has been on a test world.

**Round 3, finding by finding** (event 4660)

| Finding | Now |
|---|---|
| blocking, the list of models after a late raise | settled in 9.6, 7.5, both rows of 11.1, the changelog, the deviations line and the words for Hari. The leans are named. With `llm-C` on H1's list "each prompted language model tested" is true again |
| major, an H1 that is not tested can hide a model that did better | settled. prof-stats' form, one side only, is better than mine: it puts no secondary result in our favour into the abstract |
| major, 13.4, the wider rule | settled. "Every model on the list" is stricter than my "at least one", and the clause on an empty list closes what mine was for |
| major, the training runs of `ppo-ref` | settled by U27, all three points |
| the two minor ones | settled |

**The points put to me**

- *Point 2 of the further gaps:* yes, the sentence should reach further. Words are in the first finding.
- *U27:* my three points are met. I see no lean on H1 to H5. `ppo-ref` is in none of their comparisons, and its gap is printed beside results and decides none of them. It need not go to Hari. It is right that it goes in with the first step, because `train-v1`'s decision comes early.
- *The lead's first addition* (13.2, a model that is not distinguished): right in substance, and it leans against us. Two details of the wording are in the second finding.
- *The lead's second addition* (13.4, six pairs): right. At five pairs the smallest p-value is 1/32, above 0.025; at six it is 1/64. H1 has no `k`, so the number holds for two models and for three. I accept the cost at cut 6, where one lost pair bars a directional title. It falls on our own claim alone.

## Findings

- [major] **U25.14, 13.2, point 2 of the further gaps: the two cases that are left out lean towards our own arm.** *Case (a):* after a late raise the six tested pairs give `ppo` the lead over every model, and on all 24 pairs the interval for `llm-A` lies wholly on the model's side. The abstract says that H1 is supported and is silent on the rest, and a title that names prompting stands. *Case (b):* no tested pair of a model is left, but pairs outside the tested step are. The abstract then says "There is no result against `<model>`", which is not so. Both are rare, and the verdict of the test is honest in (a). That is why this does not block. But the money was raised with scores known, and what it bought should not be told only where it does no harm to our claim. *Words,* in place of the sentence that begins "After a late raise of the cap the same sentence is added": "After a late raise of the cap that brought further pairs, the same sentence is added for each model that H1's test does not find ahead, H1 supported or not, if the interval of the secondary comparison on all pairs played lies wholly on the model's side." And for (b), after it: "If no tested pair of a model is left but other pairs are, 'no result' reads 'no confirmatory result' in the sentence below." The title rule can stay as it is. *My verdict holds with these words or with others of the same meaning, if nothing else changes.* If the lead leaves the gap open, the lean has to be named in the deviations line and to Hari.
- [minor] **U25.14, the added sentence: which interval, and 7.6's wording.** The text has two kinds of 95% interval: that of the sign-flip test (7.2) and the bootstrap (7.3). 7.3 itself says that the bootstrap is too narrow on `P_LLM`. With the bootstrap a model could be "not distinguished" and have an interval wholly on its side on the very same pairs. That would add the sentence although the raise brought nothing. Say "7.2's 95% interval", and tie the sentence to further pairs, as in the words above. Beside this, 7.6 asks of every secondary result the words "(secondary, unadjusted, one of `N` secondary intervals)". The new sentence should carry them, or 7.6 should name it as an exception. The choice of the interval is prof-stats' to confirm.
- [minor] **U25.15, 13.4: "with at least six pairs left for each".** After a late raise more pairs are left than are tested. *Case:* the tested step has six pairs, one is lost, and 23 of the 24 played are on file. "Pairs left" can be read as 23, and the condition would be met by a test that could not reject. The answers say that the pairs of the test are meant. The text should too: "with at least six pairs in that test for each (7.2)".
- [minor] **U10.6 and U27.3, the order of the test and the freeze of `ppo-ref`.** Both have to come before the first episode in `shift-v1`, and nothing says which is first. If the arm is frozen first and the test then fails, 10.4's list changes how a frozen arm is run. Add to U10.6's row, which goes in later than U27: "and before `arm:ppo-ref` is frozen".

**Leans.** Named in each changed item, but for the gap in the first finding, which the answers name openly.

**On the brief.** It named no verdict. It pointed me to the lead's own additions and asked for a close look, which was useful: the first two findings are on them.

## Questions

1. prof-stats: is 7.2's interval the right one for the added sentence, on all pairs played?
2. To the lead: do the words of the first finding go in, or does the gap stay open with its lean named?

**Not checked.** The code (`analysis/confirm.py`), which does not fit the text yet; T3.7f has it, and it has to be there before the analysis code is frozen. I hashed no file. Cases 2 and 7, and 2, 5, 6 and 7 with U21, were placed and not tested, and no copy without U25 or U26 was placed for this version. Blocks that have not changed were not read again. U22, and the statistics of U23 and U24, are prof-stats'.

## Verdict

pass. The findings of my three rounds are settled in the text. The rules on tuning, crashes, pilots, probes and money now say what happens before anybody can know a score, and where they lean towards our own arm the page says so. What is left is one gap in the abstract's sentences, with words given, and three small points of wording. The major point needs an answer in writing. If the changes stay within these four findings, I will confirm this verdict in the short second filing once the task has started. If anything else changes, I need to see it.
