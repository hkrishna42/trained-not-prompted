<!-- task:T2.6d | reviewer: prof-stats | verdict: revise | 2026-12-27T22:40:51Z | S-0445 -->
## Evidence checked
- The package docs/review_packages/T2.6d.md and the acceptance text (./h task show T2.6d).
- The draft docs/review_responses/T2.6c-amendment-draft.md, whole. git diff --stat eaebb89 HEAD shows no change to it on main.
- diff -U1 of t24b-amended-4 against t26c-amended-1, both documents, every hunk, and around them in the amended pair: protocol 1 (scope), 3.1 to 3.5, 4.1, 4.3, 5.1, 5.4 (what D is made of), 6, 7.1, 7.2, 7.5, 8.1, 8.2, 8.4, 8.6, 8.8 to 8.10, 10.10, 11.2; env_spec 5.1, 5.2, 5.3 item 1, 12, 13, 14.7, 16 item 20, L25.
- docs/review_responses/T2.6c-words.md, T2.6c-gaps.md (Part 2 as context), T3.7b-words.md (W6, W24), and events 2875, 2879 and 2886.
- Every line of the amended protocol that names the test worlds, P_test, a world ID, S8 or a count of pairs, by grep.
- ./h check: 16 of 16 PASS.
- Arithmetic redone by hand: 36/48 x 35/47 = 0.56, so 0.44 for V2; D + N + D + N = 2 (D + N) for V3.
- NOT checked: the sha256 of the pair and the byte comparison (the guard refuses hash tools to board members). I rely on the lead's statement for both.

Statements asked for. I have read no M5 sales or price value and no published M5 figure. I have worked out no world key, no hash of a world ID, and not which worlds any format of the ID would pick. I read no score and opened no run folder. Nothing was run.

Independence. The rulings of events 2875, 2879 and 2886 are signed prof-stats and were made in another context. This context did not rule on V1 to V17. It did rule on T3.7b, whose W6 and W8 are what V6 and V1 lean on. I have not read another reviewer's report on T2.6d.

## Findings
- [blocking] V4 leaves the row-count check of protocol 7.1 wrong for S8. 7.1 asserts that the episode records per arm and campaign equal what sections 4.1 and 8 expect. For tier1-v1 that is 4.1's 120, or 1,200 for ppo. S8 runs in the same campaign, and neither section counts its episodes. V4.1 now says that wherever the protocol counts over the test worlds it means the twelve in the free regime, which settles the reading: all of S8's episodes, 2,040 if pac-B runs, are listed as extra records, and a missing one is not found by this check. This is the check that shows the reader that nothing was dropped. The gap is older than V4, but V4 fixes S8's pairs and is the place to close it; after the freeze it would be a deviation. It is weakness 7 of the package, and I want it settled here.
  Words, protocol 7.1, a new sub-bullet under "Row-count check", before "For shift-v1": "- **For tier1-v1** the two pricing regimes are counted apart, by pricing_regime. In the free regime the count is 4.1's. In the constrained regime each arm that S8 lists (7.5) and that runs has 12 x 10 episodes, and ppo ten times as many, for its 10 training seeds. oracle-list has none there." In the check's first sentence "(sections 4.1 and 8)" becomes "(sections 4.1, 7.5 and 8)". 7.1 joins V4's "Sections" line, the header's list of changed sections (R1) and V4's changelog row (R4). Set code marks as the document does. The author checks that T3.7c's text quotes neither passage. Direction: none; no result changes.
- [minor] V9.1, <mass> for the demand levels: "the mean over the item-stores and windows of all nominal worlds" can be read in two ways, because the two draws of a test store-window share one mass. A mean over worlds counts it twice, a mean over item-stores and windows once. The generator's interface takes "once". Words, env_spec 5.2, after "of all nominal worlds": ", each item-store and window counted once although two test worlds share it, in per cent,".
- [minor] V2.1: "with the world's own zero share" says whose zero share is meant, but not whose level. Somebody could take the fitted level for alpha_i and leave out the draw, and the two draws of a store-window would then count as one value twice. Words, protocol 3.5, in place of "with the world's own zero share": "each at the world's own values, its draw included".
- [minor] V10 makes a list in protocol 11.2 incomplete. L25 now says that dispersion and zero shares come from the test stores' own fit, as L2 does. 11.2 says that the test worlds differ from the train worlds in three things only, and under "the store" it names list prices, demand level, trend and calendar effects. Words, 11.2, first item: "the store (its own list prices, demand level, trend, calendar effects, dispersion and, under the zero-inflated form, zero shares);".
- [minor] V6.1, for the integrity-auditor to decide: the sentence that begins "This covers" names only what T2.4 and T2.6 make. The test stores' rows in the raw sales file show the same levels, and an arm's author could open that file. L3's own words, "test-store data", cover it, but the search at the freeze is "for these paths". Words, after "that env_spec 5.1 and 5.3 ask for": ", and the test stores' rows in the raw sales and price files".

What I looked for and found in order:
- V1: one format, one string order, and the base world's ID for every rule that hashes or orders. The suffix is free, and no rule reads it.
- V2: closed range, three forms of the label, the count at zero shift, and the same count at s. No test reads it.
- V3: one call, one generator, one order. Section 13 gives the integer for "params". Two people would draw the same numbers.
- V4: apart from 7.1, every count, average and pick stays at twelve: P_test, the six worlds of P_LLM, level 0 of the shift curves, S11, S13, S14, what D is made of, and condition 1 of H4. S13 stays right although naive's S8 episodes carry static_profit too, because its summary is over P_test.
- V6: its blocks 4 and 5 are those of W6, and the frozen analysis code may read what the label at s needs.
- 8.2's envelope for demand level uses the train-and-dev stores only, so the extension decision can stay open without showing a number of a test store.
- V10: agrees with env_spec 5.1 (one set of department effects for each fit; the zero share enters the level's standard error).
- V15: one reading, and level 0 to J of 8.4 agrees with it.
- The directions stated for V1 to V4, V9 and V10 are right as far as I can tell.

## Questions
1. Will the row-count check carry S8's episodes in the words above, or in others that give a count for each arm and regime? If in others, which?
2. Does T3.7c's text, as it now stands, quote or change either passage of 7.1 that the first finding touches?

## Verdict
revise. The text settles what it set out to settle, in words that two people would code alike, and it keeps H1, H2 and H4 on the twelve free-regime worlds. One gap in my own field stays open: the protocol's check that no episode is missing or extra would misreport every S8 episode. One sub-bullet closes it. With that bullet in the text I pass; the four minor points are at the author's discretion and do not hold the verdict. I can confirm a new version by its diff alone.
