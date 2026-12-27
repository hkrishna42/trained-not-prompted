<!-- task:T2.4b | reviewer: prof-stats | verdict: pass | 2026-12-27T21:52:03Z | S-0445 -->
## Evidence checked
- docs/review_packages/T2.4b.md on main (efb3ed4), section Round 2, and docs/review_responses/T2.4b-round1.md in full.
- The third version of docs/review_responses/T2.4b-amendment-draft.md: the whole difference from cefea7c. Main holds the same two files as a6ba34d (git diff prints nothing).
- Both amended documents of round 2 against those of round 1 (t24b-amended-2 and t24b-amended-3): every changed line, for env_spec and the protocol. No change stands outside the blocks that the draft names.
- Around the changes: protocol 3.5, 4.8, 4.10, 8.2, 10.10 and 13.1; env_spec 5.1 to 5.3, 9, 10 and 17.
- Events 2877, 2881, 2883, 2885, 2886 and 2892, and prof-or's round 1 report, which was filed after mine. I have not read another round 2 report.
- ./h check: 16 lines, all PASS. The two frozen documents are unchanged since be73a69.
- Not checked by me: the two sha256 values of the pair (the guard refuses the command to board members), the quote script (the lead's check), and whether T2.4a's code follows the new words.
- No M5 sales or price value read, no published M5 figure looked up, nothing run.

My round 1 findings:
- 1, the level under the zero-inflated form: settled. E3.2, E3.3, E4.3 and E3.10 now read alpha_i + log(1 - pi_i), and 5.2 step 5 and L5 are true again for demand level.
- 2, days of the second and the unpooled fit: settled by E4.7.
- 3, the small standard error and our own sentence: settled by E2.2, E2's Effect and E2.4.
- 4 to 8 and 10: settled as I gave them. Event 2877's clause in the clustered formula is right: without it the priors' precision could be counted twice.
- 9, the calendar's reach: my F + 2 was wrong. env_spec 9 has the calendar cover days 0 to T+F-1, because the final observation is the morning after the last day. With the run-up's three days that is F + 3 = 17 days, day 1,958. The text is right.

The package's questions to me:
- E2.4: right in substance and in the right place. One wording is open to a wider reading (first minor finding).
- E3.10 if only gap 4 is refused: yes, it stays. It says which quantity is compared under the zero-inflated form, not at which date. The date is then an open gap, which the new first paragraph of «If an item is refused» covers.
- Does a change work against another item or the rest: I found no case. The new E8 agrees with 4.8, which already says that withheld effect sizes are expected to favour H1. The three L2 blocks give one list, with rho_g named as a department term of the test stores only.

## Findings
- [minor] E2.4: «under every specification T2.4 fitted, with the counts that the clustered standard error would have led to beside them» can be read as clustered counts for all 24 candidates and the two other fits. E2.2 asks for them beside each s_i, and 5.2 step 1 defines s_i from the selected specification only. Words: «and under every specification T2.4 fitted; and, for the selected specification, the counts that the clustered standard error would have led to (env_spec 5.3, item 7);». My pass covers the text with these words or without them.
- [minor] E8.4: the notes under E8 say that the help to ppo is «by an amount that was not measured», but the protocol's own sentence, which the paper follows, does not. Words, after «is expected to favour H2 in both comparisons»: «, by an amount that was not measured». My pass covers the text with these words or without them.

## Questions
1. Question 2 of my round 1 report stays open and belongs to T2.4a's review: does the code give the level's standard error, its correlations and the envelope by the new rule, and does a test on a zero-inflated set show that kept suspect zeros move pi and not alpha? I need that answer before the code is frozen, not before this text enters.

## Verdict
pass. All ten findings of round 1 are settled in the text, nine with the words asked for or a clarified form of them, and one by correcting my own number. The changed blocks agree with each other and with the parts of both documents they touch. The directions are now stated in full, including those that favour us: more data labels from a standard error that is probably too small, more variety in training from wider level draws, and a run-up effect that is expected to help ppo in both comparisons of H2 and in H1. The pass is for the text at a6ba34d, with or without the two wordings above. It does not cover T2.4a's code, and T2.4 may not read M5 before that code is reviewed against this text and frozen with it.
