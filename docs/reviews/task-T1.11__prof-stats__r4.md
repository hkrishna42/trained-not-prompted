<!-- task:T1.11 | reviewer: prof-stats | verdict: pass | 2026-12-25T20:18:44Z | S-0445 -->
## Evidence checked
Scope: round 4, on main at f14dfd8: item B2, block D6.2, and the lines B2 changes in A2.2, B3.1 and B3.2. My passes on D5, D6.1 and the other items stand and are not reopened. Code marks are left out of the wordings below; set them as in the draft.

Read in full: the package, the Round 3 part of docs/review_responses/T1.11-round1.md, git diff e6dba95 main on the draft, D-0296, and events 2535, 2541, 2542, 2543 and 2545. In the amended scratch copy (t111-amended-r4/protocol.md): 4.5, 4.6, the first part of 5.4, 7.8, 8.7, 9.5, 10.1, 10.6 and 13.2, and every line that a search for dev scores returned. I compared the changed lines in r3-to-r4.diff with the list in the package: they lie in the places it names and nowhere else.

Run by me, read-only: ./h check shows no FAIL; git diff --stat be73a69 main on the two frozen documents is empty.

Not checked: no test, no run and not the quote script (159 of 159 is the author's figure). The 0.74 standard errors and the two of 16 cases are prof-or's figures, which I did not recompute. The code was read in round 3 and not again. I read no other round 4 report. I read no output of T3.3's cited runs.

A note on filing: the harness refused a first submission of this report. Its check matches any bullet under Findings that begins with the word blocking, and one bullet began so to say that my round 3 finding is settled. I read the check (tools/harness.py line 599), reworded that bullet and added this note. No finding, tag or verdict changed.

## Findings
My round 3 findings are settled.
- What is run again (my one blocking finding of round 3): settled. (a) Tuning decisions are worked out again, and only an arm whose decisions stay the same keeps its attempts. (b) By default the other arms' official runs are made again, so nothing asks for what the harness cannot do.
- The three majors of round 3: settled. The pairs are fixed, the sentence takes the pooled shares, 'never did' is gone, and repair comes before the fallback, with a last date for each trigger.
- The minors of round 3: all taken. None of my points was lost where another's words were used.

The rule that no frozen arm is tuned again once an official run exists is prof-rl's and is right. A new loop would give an arm a second look at the test worlds. I had not seen that in round 3.

Remaining points:

- [major] B2.1, Tuning: the list of decisions that are worked out again leaves out two. 9.5's guard freezes the kept prompt only if its mean paired difference in NS over attempt 0 is positive on two fresh dev pairs. A repaired D changes the weights of those two pairs and can turn that sign, and so change which prompt H1 is tested against. The configurations of the stretch tier are also chosen by dev score (4.6). The sentence begins 'Every decision that read a dev score', but the list after the colon is what will be carried out and counted in the fixed sentence. 'the keep rules (4.2, 9.5), the early stops (4.2) and the flatness rule (4.3), each with its noise terms' becomes: 'the keep rules (4.2, 9.5), the guard on the prompt (9.5), the early stops (4.2), the flatness rule (4.3) and the choice of configuration in 4.6, each with its noise terms where it has them'.

- [minor] B2.1, official runs of the other arms. For an arm that calls a model, the result after the repair differs from the one before in two ways, the yardstick and the draw. If the conclusion changes, the reader cannot tell which did it. 'and the scores of the earlier ones are printed beside them' becomes 'and the earlier ones, scored with the repaired reference arms, are printed beside them'.

- [minor] 5.4 against 4.5. 5.4 says of the fallback: 'This rule reads only T3.3's validity checks, never an arm's score.' By 4.5 the fallback can now also follow from 'an arm beats the hindsight bound on a pair', which reads an arm's profit. That comparison is harmless, but the sentence is no longer exact. It becomes: 'This rule reads only T3.3's validity checks and 4.5's list of validity failures, never a comparison between arms. One item on that list compares an arm's profit with the hindsight bound.' This needs one new block.

- [minor] B2.4. 'As the share on which the planner played a rule of the heuristic's kind' should say which share: 'with both shares, as the part on which the planner played a rule of the heuristic's kind'. And 'have no markdown' should read 'have a markdown step of zero', since a plan whose base price is already the lowest allowed one never marks down either.

- [minor] B2, 'Said first' and the text for Hari. Under the fallback only the 0.9 trigger is named. The bound's gap is larger than the planner's, so by A3.1 the rest holds too. Add to the last bullet of 'Said first': 'The bound's gap is larger than the planner's, so practically equivalent, converged and H4's condition 3 are easier to meet as well, and condition 1 is harder.'

## Questions
Answers to the package's questions:
1. Do 4.5 and 5.4 contradict each other? Only in the sentence named above.
2. Can I put my name to the joint rule on what is run again? Yes, with the two decisions added to the list.
3. Can the shares in 5.4 be computed one way only? Yes for every share. The two wordings under B2.4 make the joint figure and the count exact as well.

I have no question that must be answered before the merge.

A2.2: accept. The two sentences agree with 5.4: a share that moves is not read as a better or worse planner, and a change in D may still be partly the planner's. B3.1: accept. The question of time reads cost only and is settled before any compared arm has a dev score. B3.2: accept, as far as the statistics go. D6.2: accept. It drops a cause that the share cannot show.

## Verdict
pass, for B2, D6.2 and the changed lines of A2.2, B3.1 and B3.2. The rule for a faulty yardstick is long, but it fixes which runs count while no score exists, it prints both versions, and it says where it can favour us. The pass assumes that the major is taken with the words above before Hari approves B2, or answered in writing with evidence. Taken verbatim, neither it nor the minors need to come back to me. If T3.3's round 2 or its cited runs change the planner, B2 comes back. Nothing enters the documents before Hari has signed G1 and approved B2.
