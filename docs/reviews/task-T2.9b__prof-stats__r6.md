<!-- task:T2.9b | reviewer: prof-stats | verdict: revise | 2026-12-28T08:56:40Z | S-0445 -->
Round 6. The supplement as committed at 1624d3f8322ea37031f1c6d5e2d831fbbab29640. Same context as events 3676 and 3734: W1 to W5, V1 to V3 and G4 are my words, and I do not judge them. By the page's table I judge the unusable note in Y2.1, Y2.7, Y5.19 to Y5.22, the author's part of Y10.7, Y11.11 and Y12.1.

## Evidence checked
- Read: the package's Round 6 section; T2.9b-supplement-round2.md whole; the diff of the supplement from 60e03bc to 1624d3f whole; D-0389; events 3706, 3750, 3756. No file under docs/review_responses and no line of the protocol differs from 1624d3f on main.
- Copies: t29b-sup4/before/protocol.md equals main. env_spec.md is the same in t29b-sup3/after and t29b-sup4/after. Read as placed in t29b-sup4/after/protocol.md: 7.1's two conditions, the exception for the title, 10.3's second and third paragraph. Held against 7.1 (own errors, missing episodes, "completed", the stops), 7.5, 7.6, 8.4, 10.4, 13.2, 13.4 and 4.6. The two hashes rest on the package.
- `./h check`: C0 to C15 PASS. Nothing was run; the arithmetic is by hand. No M5 value was read. Of other reviewers I saw only the first lines of the auditor's report of 08:10 UTC, which is of round 5; I opened none of this round.

## Findings
- [blocking] K1, Y5.21, both arms of one pair. "A pair that is out for another reason as well stays out" lets a removed file bring a claim back. Made-up case, C3.1, 12 pairs at 0.0125: `llm-A-practice` is ahead by 0.10 on 11 pairs and lost the twelfth to its own error, where its lowest NS is 0.60 below `llm-A`'s result. 7.1 refuses the claim, p = 1,487/4,096 = 0.36. Now somebody removes `llm-A`'s file on that pair. For own errors the pair then stays out, because "the other arm has no episode there". For the removed file it stays out too, because the own error is another reason. What is left is 11 pairs, p = 1/2,048, and the claim is made. The sentence before it ("go in together with these") says the opposite, so two readers differ, and the literal one gives a removal a gain, which D-0389 rules out. The same question is open where files of both arms were removed on one pair. Words in U1.
- [major] K2, Y5.21 with Y5.1: a retry that is not used because the removal came to light later. Its NS has been seen. Does it count when the highest and the lowest are taken? By 7.1's "completed" (a run recorded as ok) it does, by "is not used" it does not. Case: the model's retry gave 0.90 and its other episodes at most 0.60. With the retry ppo is not ahead; then the removal is found, the episode goes in at 0.60, and ppo can be ahead. That is a yes after a score was known, and nobody need have meant it. Words in U2.
- [major] K3, the gap that the page names for `ppo`. The rule covers the arms that call a model and policy-as-code. If a finished record of `ppo` is removed, a decision can call the episode missing, and by 7.1 a seed "missing for another reason stays out of the average". So a removal of one of our own arm's poor records has no price in H1, H2 or H4, while that of a model's has one. That leans towards us, in the primary hypothesis too. It is the text in force and not new here, but this item is the place to close it. No bound is needed: these arms repeat, so the episode can be played again and must agree with what is on file. Words in U3, or a written reason why not.
- [minor] K4, Y5.21, the title where a model has both an own error and a removed file. Say that the own errors stay out there, as Y12 has it. Else the model at its highest result can still fall by its own error and free the title. Words in U4. The same words give the sentence that weakness 3 of the package says is missing.
- [minor] K5, Y5.21, two kinds of claim that its letter misses. (a) S10: "a pricing claim holds for a source" is named apart from secondary intervals in 10.3, so name it here too. (b) The interval of a slope (S2, `pac-A`'s curves) has no "arm in front". Words in U5.
- [minor] K6, Y2.1: an unusable note may excuse an episode that has a completed record. That record shows no "other cause", so by the letter the entry binds. After "show another cause" add "or a completed episode that counts".
- [minor] K7, T3.7f's row (Y10.7): complete but for the cases of K1 and K2. Add at its end: "and so have a pair on which one arm failed by its own error and the other's file was removed, and a retry that is not used".
- Right as they stand, on what the package asks:
  - One-sided tests: the extreme value is the right one. In 7.2's test a lower difference on one pair can only raise the p-value for "ahead", so among the values seen the lowest (or, for the other arm, the highest) is the hardest. For the same reason own errors and removed files may go in as one set.
  - Practical equivalence: right. Of the two tests one takes the arm's lowest NS and the other its highest, and the sentence says so.
  - H4 and its condition 1: they read `ppo` and `heuristic` only, so the point does not reach them, K3 apart.
  - Reruns: right. They are classified after the same condition, and a yes that comes from filling in a removed episode stays in the results, since 7.6 lets only own errors into the abstract.
  - Y12.1 says what 13.4 needs and nothing more. The claim, its sentence in the abstract and H1 keep their rule; only the bar on the title widens, and it can only cost us a title. A classical arm needs no such words, because the title needs H2 itself.
  - Y2.7, Y5.19, Y5.20 and Y5.22: right. By Y1.1 a programming error still comes before `file-removed`, and that is the order it should have.
  - Y2.1, the lead's version of M6: right, with K6. Entries together agrees with V3, and an entry falls only by a record that nobody writes by hand.
  - Y11.11: right. "With the number of attempts" and the half sentence on `sft-small` agree with event 3706 and with 4.6.

WORDS, to be placed as they stand.

U1, in Y5.21, in place of "A pair that is out for another reason as well stays out.":
"If both arms lost their episode on a pair, each to a removed file or, for the favoured arm, to its own errors, the pair goes back in with both scores. A pair that is out for any other reason as well stays out."

U2, in Y5.21, after "among the completed episodes of that arm on the comparison's planned pairs.":
"A result of the removed episode itself that is on file elsewhere counts among them, that of a retry which is not used (10.4) included."

U3, at the end of Y5.1's last point:
"If the record of a finished episode of such an arm was removed or changed and no copy with its hash is left, the episode is not called missing. It is played again after a decision that prof-stats and the integrity-auditor review and Hari approves, and the result must agree with every figure of the episode that is still on file. That is no second look, and the decision resolves the stops of 7.1 that name it."

U4, in Y5.21, in place of the point on 13.4:
"For 13.4 a model counts as ahead if the test that favours it rejects with the pair left out, or with the episode at that model's highest NS, in both cases without the episodes that it lost to its own errors. If only the second rejects, the results say: "With the `<n>` episodes of `<model>` whose files had been removed or changed (`<decision>`) scored at its highest result, `<model>` would be ahead of these policies, so the title claims no lead.""

U5, in Y5.21, after "in this way, on the same side.":
"A pricing claim holds for a source (S10) only if it does so in this way too. For a slope both scores are tried, one after the other, at every level."

## Questions
1. K3: if U3 is not taken, what does a claim need when a record of `ppo` is gone, and who may call that episode missing?

## Verdict
revise, for Y5.21 and one sentence in Y5.1. G1 to G5 of my last report are placed. The idea of the new rule is right for every kind of claim that the plan makes, and Y12 is right as it stands. But K1 is a case in which a removed file gives back a claim that 7.1 had refused, by the letter of the new text, and that is what the item exists to prevent. With U1 placed, or other words that close K1, and K2 and K3 placed or answered in writing, I pass, and I need to see only those sentences.
