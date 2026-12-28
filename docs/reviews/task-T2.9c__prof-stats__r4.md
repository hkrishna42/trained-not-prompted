<!-- task:T2.9c | reviewer: prof-stats | verdict: pass | 2026-12-28T19:26:38Z | S-0445 -->
## Evidence checked
By reading only. No test, fit, placement or hash was run or checked, and ./h check was not run by me.

- The package's part "Round 4: read this first", the answers T2.9c-round3.md, whole, and the rulings in event 4664.
- protocol-round3-to-4.diff, whole.
- Around the changed blocks, in the placed text (t29c-lead7/after/protocol.md): 4.5, 4.8, 6 (the draw of P_LLM), 7.1 (the condition for an arm's own errors), 7.2 (smallest p-value), 7.5, 7.6, 7.8, 9.6, 10.3 (closing notes), 10.4 (order of play), 10.5, 13.2 and 13.4.
- On the page, fourth version: the rows of U25 and U27 in the table at the head, most of U25's reasoning, the opening of the words for Hari and those on U25 and U26, and the deviations lines of U25 and U27.
- D-0517, D-0518 and D-0519.
- The table of places: I made a search of my own for P_LLM, llm-C, pac-B, the second decision, late raise and six pairs, and looked at 17 lines that the table does not list (among them S1, S7's row on dev scores, S8, 7.2 on intervals, 10.3's blocks and 10.8's sets). None takes the pairs or the list of a test from the wrong step. I also read the passages behind the rows on 4.5, 4.8, 6, 7.1, 7.2, 7.5, 7.8, 10.4, 10.5, 13.2 and 13.4, and they say what the table says.

My findings of event 4661:

1. 7.1's planned pairs (blocking): settled, and 7.8 and 4.8 follow. The six selected worlds with seed 0, then with both seeds, lie inside the full set, so the tested pairs are always among those played.
2. A model played outside the list (blocking): settled by prof-rl's form. The sentence "each prompted language model tested" is true again, since every prompted model that is played on P_LLM is on H1's list.
3. The sentence for an H1 that is not tested (blocking): settled, and true in the page's own case.
4. A model that is ahead when H1 is not tested (major): settled.
5. 13.4, the wider rule (major): settled.
6. What the calculation with the old cap holds (major): settled, with the condition on a raise that came with T4.3's decision or before it.
7. The count for Hari (minor): settled.

Answers on the points:

- The two lists in 7.5 and 11.1 (U25.7, U25.11, U25.17): right, and in agreement with 9.6. The list of H3 can only be a part of what T4.3's decision keeps, so no arm that was never tuned can come in.
- D-0519, the abstract's added sentence for a model that is not distinguished: I agree. It changes no classification and closes the next case of my fourth finding.
- D-0519, six pairs for the title: I agree, and the reason is right. H1 tests each model at 0.025 without a k; the smallest p-value is 1/32 at five pairs and 1/64 at six; the opposite test has the same level. The clause goes by the number of pairs and not by the differences, as it should.
- Point 2 of the further gaps: yes, the sentence should reach the other cases too. See the first finding. The two cases are rare, but both are left out in our favour, and words cost nothing now.
- C5.2 without a sentence like H1's: it can stay open. It costs our own claim only.
- U27: I see no comparison of H1 to H5 that reads ppo-ref. Its merits are prof-rl's.

## Findings
- [minor] U25.14 (13.2), the two cases left out. (a) ppo leads a model on the six tested pairs, and on all 24 the interval lies wholly on the model's side. (b) No tested pair of a model is left, but further pairs are, and there the model is clearly ahead; the abstract then says "There is no result against <model>", which is not quite true. "For each model" alone would also print the sentence for a model that the abstract already names as ahead. Words: "After a late raise of the cap the same sentence is added for every other model too, whatever its test gave and also if none of its tested pairs is left, unless the abstract already names it as ahead, if the interval of the secondary comparison on all pairs played lies wholly on the model's side. Where only untested pairs are left, the sentence before it reads 'There is no confirmatory result against <model>, because <reasons>.'"
- [minor] U25.14, the form of the added sentence. The words are mine, and they miss 7.6, which has every secondary result say that it is secondary, unadjusted and one of N. Words for the bracket: "(<difference>, 95% interval <lo> to <hi>; secondary, unadjusted, one of <N> secondary intervals)".
- [minor] U25.15 (13.4) and 10.3. If a block has more than one closing note, a model can have six pairs under one and five under another. 10.3 asks for every yes under each note but does not name a number of pairs. Words: "with at least six pairs left for each (7.2), under each closing note that counts (10.3)".
- [minor] The words for Hari on U25. They say that the abstract names a model that was clearly ahead only for the case that H1 is not tested. D-0519 has it also where H1 is tested on fewer pairs. Words, after the first point of the list: "If a model was clearly ahead of our method in all the runs that were played, and the test on the smaller number does not show it, the abstract says so."

## Questions
None that has to be answered before this pass counts.

Not checked: the hashes, the placements, the ten tests and the commit of the page; analysis/confirm.py, which does not follow the text yet (T3.7f has it, events 4641 and 4676, and the sentence and the six pairs of D-0519 are still to be added there); the rows of the table of places that I did not name above. The text of U27 was read in the difference only. Unchanged blocks were not read again, except where a changed one points to them.

## Verdict
pass. Every finding of rounds 1 to 3 is settled in the text, and I found nothing in the new words that is untrue in the ordinary case, or that lets a tested pair, a list or a level depend on a test score by a raise of the cap. The four minor points are at the author's discretion. This pass holds for the page as it is, and also if the words of the four points go in as given and nothing else changes; any other change to U25 I need to see. The code has to follow before the analysis is frozen, and this pass says nothing on that.
