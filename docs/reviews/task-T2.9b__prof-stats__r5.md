<!-- task:T2.9b | reviewer: prof-stats | verdict: revise | 2026-12-28T08:10:10Z | S-0445 -->
Round 5. The supplement as committed at 60e03bc5a1517c069b88f6200ca01fb0e6b45ad2. Same context as event 3676, so W1 to W5 (in Y2.1, Y2.8, Y3.1 and Y8.1 to Y8.4) are my words and I do not judge them. I judge the lead's and the author's words in Y1.1, Y2.1 and Y3.1, Y6.1's brackets, Y7.1 and T3.7f's row in Y10.7.

## Evidence checked
- Read: the package's Round 5 section; docs/review_responses/T2.9b-supplement.md whole and T2.9b-supplement-round1.md whole; D-0381; events 3258, 3349, 3361, 3704; prof-or's report of round 4 (event 3675), because its words stand in Y7.1 now. I opened no report of this round.
- `diff`: both files in t29b-sup3/before/ equal main; the whole env_spec change; 10.3, 7.1 and 10.10 as placed in t29b-sup3/after/protocol.md. No change of the page since 60e03bc. The guard refuses me a sha256, so the two hashes rest on the package.
- For Y2.1: protocol 7.1, 7.7, 10.3; analysis/confirm.py (docstring, main) and analysis/records.py (without_record, why_open, and the search for earlier analysis runs in the rule on declared worlds).
- For Y7.1: env_spec 5.2 steps 0 to 5 with the threshold and its sentences, 5.3 item 7, L25; protocol 4.9, 8.1, 8.2, 8.4, 8.5, H4.
- `./h check`: C0 to C15 PASS. Nothing was run. The arithmetic below is by hand. No M5 value was read.

## Findings
- [blocking] G1, Y2.1, how the ledger shows a reading. "If an analysis run read the block before the later note" is met by every correction. 7.1's checks are an analysis run too (confirm.py, mode `checks`, refuses any other kind), they read the block, and by 10.3 a block cannot be closed without them. So such a run stands before the first closing note already. By the letter a slip that is put right within the hour, with no score seen by anybody, would bind every claim, need Hari, and make the paper print "corrected after a score or a profit had been read", which would be false. It favours no arm, but the condition is then empty, it contradicts 11.1's new row and the paragraph for Hari ("once a result is seen"), and two readers would decide a confirmatory test differently. It is also what D-0381 names as the sign that 3b is wrong. records.py already leaves out `checks` where it asks the same question elsewhere. Words in V1.
- [major] G2, Y2.1, second and third paragraph: they do not carry the condition of the first. As worded, a note without an outcome, and a note from before a repair, bind also if they were corrected before anything was read. The same gap is in "every combination of one note from each block" and in a block with three notes, where the first correction came before the reading and the second after it. Words in V2.
- [major] G3, Y2.1, "the outcome with the earlier entry": one entry at a time, or all entries of that note together? It can decide a yes. Made-up case at 0.025: ppo is ahead by 0.10 on 10 pairs and lost 2 pairs, each -0.15 at its lowest NS. The earlier note calls both `programming-error`, the later one both `machine-lost`. With one entry at a time, 11 pairs, p = 12/2,048 = 0.006 and the claim stands. With both, 12 pairs, p = 199/4,096 = 0.049 and it falls. The phrase was mine for runs that stayed; now it also carries the unusable notes. Together is right, because that is what the note said. Words in V3.
- [minor] G4, Y3.1's sentence for the paper: a profit counts as a score there, so it should say "and a score or a profit of theirs had been seen". And if the block also has several closing notes: "Each of the two is worked out under every closing note that binds (10.3)."
- [minor] G5, T3.7f's row (Y10.7): the check for a model that 4.5 still counts as ahead is missing. Y9 and event 3586 put it into T3.7f, and confirm.py still gives it to T3.7a. Add after "(10.3);": "a model that 4.5 counts as ahead on its earlier episodes, for 13.4's title;". Its tests should also hold: a correction with only 7.1's checks before it, which binds nothing; and G3's case.
- The points asked of me that are right as they stand:
  - 3b itself. I give up "binds nothing": a profit can be read from a run's files before any analysis, so a note without an outcome can still have been corrected with a result in view. The exception for an entry that the run's files contradict is right, since that entry could not have stood.
  - "Score or profit" in 10.3 and 11.1: right, given G1.
  - Two notes in one block and one in another: the rule holds. The sentence on combinations is not needed there, and "each of them" is each note of the first block with the only note of the second. For H3 with 2, 2 and 1 notes it is four combinations.
  - Y1.1's half sentence: right. 7.1's condition reads the cause and not the decision, so no test moves.
  - Y3.1's last two sentences: right, with G4.
  - Y6.1's brackets: I agree. They close a real gap of my wording: a day on which a policy ran out of its 5 seconds is a value worked out from a duration, and its action and score would have been excused with it. Such a difference now needs a reviewed decision that names the cause.
  - Y7.1: I agree with the replacement and with the lead's change. `heuristic` never corrects the book value, `pto` estimates online (4.9), and ppo can work out the book elasticity from price and cost (5.2, step 3). The condition on a factor of 3 is right: 8.2 adds a level only if the envelope's end lies beyond the outermost one, 1.96 s_i passes ln 3 = 1.10 only above s_i = 0.56, and parts 2 and 3 of the width do not read s_i. The clause on less variety under shift is right as a "may". That the 50% case is met less often is right and clearer than what stood there. "Any dependence between days" touches the levels' errors too, since step 5 takes them from the same covariance. I also accept that "the net sign is not known" went: "we expect ..., if any", with "reasoned and not measured", says the same without contradicting itself.

WORDS, to be placed as they stand.

V1, in Y2.1, in place of "That one had been read is shown by the decision, or by the ledger if an analysis run read the block before the later note; either is enough.":
"That one had been read is shown by the decision, or by the ledger if an analysis run that gives scores or profits of the block had begun before the later note and did not refuse; either is enough. 7.1's checks give none, so a run of them does not show it."

V2, in Y2.1, as the first sentence of the second paragraph:
"A closing note that was corrected before any score or profit of its block had been read binds nothing, here or below, and is not one of "each of them"."

V3, in Y2.1, third paragraph, in place of "the outcome with the earlier entry, on the repaired scores, is one more of those above. For an outcome with an earlier entry the paper's sentence says "with the entry of the closing note of `<date>`" in place of "under" it.":
"the outcome with all entries of that earlier note that still bind, taken together and on the repaired scores, is one more of those above. For such an outcome the paper's sentence says "with the entries of the closing note of `<date>`" in place of "under" it."

## Questions
1. G1: is there a run of kind analysis, other than `checks` and one that refuses, that reads a block and gives neither a score nor a profit? If so, V1's last sentence should name it as well.

## Verdict
revise, for Y2.1 only. All findings of my first report are placed or answered, and I accept the lead's change to W1. But the words added on how a reading is shown make the condition true in every case, so the rule no longer says what the page, 11.1 and the paragraph for Hari say it does. G2 and G3 are gaps in the same three paragraphs that would leave a confirmatory yes to the reader. V1 to V3 can be placed as they stand and touch no other block but T3.7f's row. With V1 placed, or other words that close G1, and G2 and G3 placed or answered in writing, I pass; I need only see that block. Everything else that was mine to judge is right.
