<!-- task:T2.9c | reviewer: prof-stats | verdict: revise | 2026-12-28T18:54:16Z | S-0445 -->
## Evidence checked
By reading only. No test, fit, placement or hash was run or checked, and ./h check was not run by me.

- The package's part "Round 3: read this first", and the answers T2.9c-round2.md, whole, with the seven further gaps.
- protocol-round2-to-3.diff, whole.
- Around the changed blocks, in the placed text (t29c-lead5/after/protocol.md): H1 and the start of H3 in section 1, 7.1 (planned pairs), 7.5, 9.6, 13.2 and 13.4.
- On the page, third version: the table of leans, the reasoning of U25, U26, the note on code under U25, "Whose approval", the words for Hari, and the deviations lines of U25 and U26.
- D-0511, D-0513 and D-0516.

My findings of event 4625:

1. Any raise after a test score (blocking): settled in 9.6, 7.5 and 11.1. 7.1 has not followed, see the first finding.
2. H1 at cut 7 after a late raise (major): settled, and 9.6 and 7.5 agree.
3. The words for Hari on a late raise (minor): settled.
4. C3.2 and C5.2 among the leans (minor): settled.
5. Another first level on the nominal scale (minor): settled.

Answers on the points put to me:

- Point 7, 13.4: yes, the wider rule should take the place of the narrow clause. If llm-v1 is not run at all, no model can be established ahead, and a missing test again counts as an answer in our favour. After an early release the choice not to raise the cap can also be made with ppo's scores known, so nobody can call that case harmless. Words are in the fifth finding.
- Point 2, spending after a late raise: yes, that is what my sentence means, and I accept that a raise for tuning alone can leave H1 untested. Two things follow that the text does not have yet: the third and the sixth finding.
- The rounds (U25.2): I agree. The calculation reads cost only, one number holds for every prompted model, and no frozen prompt can differ for want of money.
- U26: I agree with it, and with its being an item that he can leave out. The rule on a late raise holds without it.
- U4.1, a median at or below 0: I agree.

A correction of my own. In round 2 I wrote that not testing H1 at cut 7 "can only take a claim away". That holds for our claim. It is not true of the opposite test, that a model is ahead of ppo, which is not made either. The fourth finding is about that.

## Findings
- [blocking] U25.4 and U25.5 (7.1), the planned pairs. 7.1 says that the design's number is "that of 9.6's second decision for P_LLM", that the analysis reads the pairs from the brief's list, and that it computes no test of the family if the two numbers differ. Case: after a late raise the list holds 24 pairs and 9.6 has H1 tested on 6. If the second decision's number is 24, 7.1 makes the 24 the planned pairs, against 9.6. If it is 6, the list does not match and 7.1 forbids the test. The page puts this down to the code (as_designed in analysis/confirm.py), but the code does what 7.1 says, so mending the code alone would make it break the text. The rule on an arm's own errors reads the same planned pairs. Words for U25.4: "P_LLM at the cost step of 9.6's second decision, or after a late raise of the cap at the step on whose pairs 9.6 has the tests made". Words for U25.5: "that of the same step for P_LLM (after a late raise the list holds further pairs; they are left out of the tests and do not count here)". In 7.8 (U25.8) the figure is then given for the n of that step too.
- [blocking] U25.2 and U25.7 with 13.2 and 13.4, a model that is played outside the list. Case: tier1-v1 is released early because there is no API key, and T4.3 comes after it. With the old cap cut 4 drops llm-C. Hari raises the cap, and llm-C is played as secondary. ppo is ahead of llm-A and llm-B, and llm-C is ahead of ppo. H1 is supported, since it asks only for the models on the list, and the abstract says: "These policies also closed more of the gap than each prompted language model tested". That is untrue, in our favour, and 13.4 lets a title stand that names prompting. The rule on the list is valid, because it goes by cost under the old cap. But it leans, and the page does not say so: fewer models to beat makes H1 easier to support, and a smaller k gives H3 a larger alpha. What settles it: (a) in 13.2, for this case, "each prompted language model on the plan's list" in place of "each prompted language model tested", followed by: "<model> was also played, after the budget had been raised with test results known. That comparison is secondary (these policies minus the model <difference>, 95% interval <lo> to <hi>)."; (b) in 13.4: "and no model that was played outside the list for that reason is ahead of these policies by its 95% interval"; (c) the lean in the item, the table at the head and the deviations line.
- [blocking] U25.14 (13.2), the sentence for an H1 that is not tested. It says that the budget, before it was raised, "would not have paid for six pairs". In the page's own case under U25 that is untrue: the old cap would have paid for 12 pairs, and the tuning paid for after the raise used that money up. Under the new rounds it will be untrue often, because without a raise the number of attempts is cut so that the pairs of cut 6 stay in the sum. Words that are true in every case: "There is no confirmatory result against <model>: by the plan's cost rule, six pairs no longer fitted into the budget as it stood before it was raised with test results known, after what had been spent by then (<decision ID>)." The words for Hari ("If not even 6 pairs could have been paid for before") need the same care, for instance: "If six pairs no longer fit into the old cap by then, ...".
- [major] U25.14, a model that is ahead when H1 is not tested. Case: ppo's scores on the pairs of P_LLM are poor. The cap is raised for tuning, the money is spent, and the step is cut 7. On all pairs played the model is clearly ahead, and the abstract says only that there is no confirmatory result. A finding against our own policies has left the abstract by a decision made with scores known. Words, after the sentence: "If the 95% interval of the secondary comparison on all pairs played lies wholly on the model's side, the abstract adds: 'In a secondary comparison on the pairs that were played, <model> closed more of the gap than these policies (<difference>, 95% interval <lo> to <hi>).' If it lies on the side of these policies, that is left to the results."
- [major] U25.15 (13.4), the wider rule. Words in place of its clause: "and the test of H1 was made against every model on 7.5's list, whatever kept it from being made (9.6, 10.4, 10.5)". If a model on the list has no pair left, the condition is then not met either, for the same reason. If you want that case left out, the text has to say so.
- [major] U25.2 (9.6), what the calculation with the old cap holds. The page says that everything spent by then counts, "whatever it was spent on". The placed text does not. It also does not say whether the work still to do for arms outside the list counts. Case: pac-B and llm-C are played only because of the raise. With their test episodes in the sum no step fits the old cap, and without them 12 pairs do. Whoever makes the calculation would then choose whether H1 is tested, with scores on file. Words: "In that calculation everything booked by then counts against that cap, whatever it was spent on, and of the work still to do only that for 7.5's list."
- [minor] The opening of the words for Hari. "None of these sixteen points" is followed by ten, two, one and two, which make fifteen. U26 is not placed. Add: "One (U26) is a promise of yours."

## Questions
1. After the first finding's words, does any other place take the number of pairs of P_LLM from "9.6's second decision" where the tested step is meant? I saw 7.1, 7.2 (which has its bracket on a late raise), 7.5 and 7.8.
2. Do you agree that a model on the list without any pair left should also bar a directional title? It costs only our own claim, but it can come from a provider's decision and not from ours.

Not checked: D-0512; the hashes, the placements, the ten tests and the commit of the page; analysis/confirm.py, where I rely on the page's reading of as_designed. U5, U10, U13 and U19 were read in the differences only, and their merits as rules for arms are prof-rl's. Unchanged blocks were not read again, except where a changed one points to them. Point 6 of the further gaps is prof-rl's.

## Verdict
revise. My five findings of round 2 are settled where they were made. What is left comes from the new rules for a late raise: they have not reached the section that says which pairs are planned, and two fixed sentences of the abstract can be untrue, one of them in our favour. The late raise is rare, but T4.3 after an early release is just the case for which 10.1 has the release. The words are given for each. They touch 7.1, 7.8, 9.6, 13.2, 13.4 and the words for Hari, and I need to see only those places again.
