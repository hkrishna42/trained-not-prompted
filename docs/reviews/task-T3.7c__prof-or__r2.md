<!-- task:T3.7c | reviewer: prof-or | verdict: pass | 2026-12-27T23:20:19Z | S-0445 -->
## Evidence checked
- The package's section "Round 2", `docs/review_responses/T3.7c-round1.md`, and in the second version of `docs/review_responses/T3.7b-amendment-draft.md` (00abe2f, unchanged on main): W13, W16, W17, W19, "What is mine", "If an item is refused" and "The merge".
- The amended pair `t37b-amended-2` in scratch: protocol 5.4 (its sentence on a score of 1), 7.5 (S4), the table of 8.5 and 8.6 up to H4a, in place; the rest of W13, W17 and W19 in the draft's blocks. Its env_spec against the first version's: only the threshold line and its changelog row. I searched the protocol diff between the two versions for every line on categories, crossings, the outermost level, markdowns and the mismatch.
- In `docs/review_responses/T3.7b-words.md` the section on round 1. Events 2950, 2960 and 2990 in full, and what 2951 to 2989 say on W19, world files and S4.
- `experiments/evaluate.py`: what a run writes about the world it plays.
- The integrity-auditor's report of round 1, its lines on W19 only, since W19.1 joins it with mine. I opened no report of round 2.
- `git diff --stat prereg-v1 HEAD` on both frozen documents: empty. `./h check`: 16 PASS.
- Not checked: the other items beyond where they touch these three, the sha256 values, the block script, T3.7b's code. I ran nothing, read no score of any arm and no M5 sales or price value, and opened no run folder. This context did not rule on W1 to W24. The package does not hint at a verdict.

## Findings
**My findings of round 1 are settled.**

| Finding | Where I read it |
|---|---|
| 1, the right store and not only the right world | W19.1, all four conditions, and "every world file" |
| 2, the outermost level when its test does not reject | W13.6, for N and for B |
| 3, U's count, and Z's | W13.7, W13.8, W13.16 |
| 4, H4b in M or Z | W13.6 |
| 5, a pricing share of zero or less | W17.2 |
| 6, no markdown levels | W17.2, W17.6, W17.7 |
| 7, short and medium shelf life | W17.7, W17.4 |
| F3a, F4b, F11 | W13.13, W13.15, W13.11. R's new name is better than mine |

The additions of events 2950 and 2960 are right too. In R most resamples start at or below zero, so an interval for the crossing would mean nothing, and the text says that it gives none.

- [minor] **1. W19.1 asks for a hash that no run writes down.** Each played world file is to be "identified by its sha256 and not by its path". `evaluate.py` records the world's ID and family, and the command gives the path, but no file holds the hash of what was read. Event 2853 had said so of the episode record. As it stands the condition can hardly be shown, so every such run becomes a stop. That errs on the safe side, which is why this does not hold up my pass. But the check costs one field. Words, protocol 5.1, identity row, in place of "`train_seed` (null unless the arm is trained), " (it occurs once in the pair, and once with T2.6d's text as well): "`train_seed` (null unless the arm is trained), `world_sha256` (the sha256 of the world file, taken by the runner from the bytes that it then plays), ". The runner writes it at T3.3b, before T4.4 freezes `evaluate.py`; a note on that task is enough.
- [minor] **2. N's new sentence does not survive S4.** The author asks (point 5 of "What is mine"). W16.1 would turn "not an established result" into "not an found at the 99.4% level result". The fault is in my sentence, so I would mend it there and need no exception in S4. Words, W13.6, in place of "so that its advantage remained there is an estimate and not an established result": "so that its advantage remained there rests on the point estimate alone". In S4 it then reads: "was not found above the planner at the 99.4% level, so that its advantage remained there rests on the point estimate alone".
- [minor] **3. W17.2, the store without markdown levels: my list was too short.** H*'s name in 4.10 and 5.4's sentence on what a score of 1 means also say "with expiry-triggered markdowns". Words, in place of "is left out of 13.2's sentences and of the store realism sentences below": "is left out wherever the paper names or describes H* or the reference planner's rule (4.10, 5.4, 13.2 and the store realism sentences below)". The case is unlikely.

**The author's own words in my three items: accepted.** "Here" in W17.4 is right, since the counts trigger a sentence in 13.5 but no question for Hari. So is "or what stands in its place above" in W17.7.

**The lead's join in W19.1: right.** My four conditions are whole, and the hash is stricter than my path.

**Did another repair break something in my field? No.** W16.5 keeps R and U out of the abstract, which fits W13. With W13.14 the categories still add up: B, N or Z where C2.1 is supported, R or U where it is not, M over all of them, and the family-directions without a pair counted apart.

**The merge, point 3:** I still support that W17 enters with T2.4b's text, before T2.4 reads M5.

## Questions
None that has to be answered before this passes.

## Verdict
pass. W13, W17 and W19 say what I asked for, in words that lean neither way or against us, apart from the two places the draft names. Three wordings can still improve, each with its exact text and place. None of them changes a test, a category or which rows count. My pass covers this text with or without them. If any goes in as given, a ledger note from the lead that names it is enough in place of a third round.
