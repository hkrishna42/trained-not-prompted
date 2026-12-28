<!-- task:T2.9b | reviewer: prof-stats | verdict: revise | 2026-12-28T09:34:12Z | S-0445 -->
## Evidence checked
- Text judged: `docs/review_responses/T2.9b-supplement.md` at a187f263a463936411df7501fcc7ba0af067607d. Read: Round 7 of the package, all of `T2.9b-supplement-round3.md`, event 3770, and the whole diff from 1624d3f8322ea37031f1c6d5e2d831fbbab29640. I judged only words that are not mine.
- Changed blocks read in place, in `t29b-sup6/after/protocol.md`: 7.1, 10.3, 10.4, 10.6, 10.8 and 13.4 whole, H1, H4 up to its counts against, S15, and the reasons for an empty comparison in 13.2.
- `diff` of the placed protocol of round 6 with this one: it differs only where the changed blocks stand. `git diff --stat a187f26` on the supplement and the protocol: empty, so main has the same text.
- `./h check`: every line PASS, C0 to C15, at 3,816 events.
- The p-values below are exact sign-flip counts worked out by hand on made-up differences. No world, score or sales value is behind them.
- Not checked: the two hashes in the package (the guard refuses the command to board members), any code (none follows these rules yet), and the page for Hari as such. No test suite and no registered run was started. I have not opened the other reports of this round.

## Findings
- [blocking] L1, Y5.21, the four ways for the title, where both arms failed on one pair. U1 (my words) puts a pair back only for removed files and for own errors of the FAVOURED arm. In the title's test the favoured arm is the model, so a pair that `ppo` lost to its own errors is "out for any other reason as well" and stays out. The new sentence says that `ppo`'s episodes are "scored", but not that the pair comes back; Y12.1 does say so. Two readers differ, and the literal reading lets a removal free our title. Made-up case, H1, 12 pairs at 0.025: the model is ahead by 0.10 on 9 pairs and behind by 0.10 on 2. All ten seeds of `ppo` lost the twelfth pair to one error in our code, and the model's result there is 0.60 above `ppo`'s lowest. By Y12.1 the test rejects, p = 67/4,096 = 0.016, and the title is barred. Now somebody removes the model's file on that pair. If the pair stays out, all four ways have the same 11 pairs, p = 67/2,048 = 0.033, and the title is free. With the pair back in, p is 0.016 again if the model's highest NS is as far above. It is rare, since all ten seeds must fail, but it is K1's fault again, on the title. Words in X1.
- [major] L2, Y5.1, point 6: one way is left in which a removed file helps us, in H4. If `ppo` fails T3.6's test, an episode that it loses to a removed file is missing. 7.1 then asks the same TEST to reject with it at the lowest NS. But H4's condition 1 also needs an ESTIMATE of at least `δ`, and section 1 asks for that a second time only after a programming error. So C2.1 may reject both ways while its estimate is at least `δ` only without the removed episode, and H4b can be supported. In round 6 I wrote that the point does not reach H4, K3 apart; with point 6 it does. Words in X2.
- [minor] L3, Y5.1 with Y5.24: `ppo` passes the test at T3.6, but a replayed finished record differs from what is on file. The campaign stops, and once the cause is found "the new record counts" (7.1), without exception. If the cause is that the arm does not repeat after all, that is a new draw, which the exception must not give. Words in X3.
- [minor] L4, Y5.25: 10.3 says "that somebody removed or changed", while 10.4 and 7.1 say "was removed or changed". A finished record lost to a disk after the block is closed would be played again by 10.4 and forbidden by 10.3. Words in X4.
- [minor] L5, Y5.26, weakness 3 of the package: one sentence settles which record a rerun is held against. Words in X5.
- [minor] L6, Y2.7: the pointer in 13.4 does not name the rule on `ppo`'s removed files, which stands in 10.4 and not in 7.1. Words in X6.
- Right as they stand:
  - Point 1, the three exceptions: narrow enough, with L3 and L4. They reach only a finished record, only an arm whose answers repeat, and only after a decision that Hari approves. The replay must also be under the frozen arm (stop 10). Without a new draw there is no second look. That no new closing note is needed is right, because no entry of it changes.
  - Point 2: right. A difference has to stop the campaign, or "must agree" would mean nothing.
  - Points 3 and 4 (Y5.2, Y11.13): right for the statistics. Calling such a file changed gives no new draw, and claims then have to hold with the value that speaks against them. `api_calls` counts lines from file and so does the retry's own log, so the two sides count the same thing.
  - Point 5, apart from L1: right. The four ways only add bars to our title, so they need no correction for their number. The model's own errors stay out of all of them. The three cases for the printed sentence cover every outcome in which the first way does not reject, and do not overlap.
  - Point 6 for the title: right. A known result of the removed episode counts, and if the model's file is gone on the same pair, U1 covers it, since each arm lost it to a removed file.
  - Y12.1 from "If only that rejects", Y5.23, Y10.2, Y10.3, Y10.5, Y10.7 and Y10.16: right. T3.7f's row already names the pair of L1, and with X1 its test has one expected answer.

WORDS, to be placed as they stand.

X1, in Y5.21, in place of "Each of the two is also tried with the episodes that `ppo` lost to its own errors scored at its lowest NS, and one of the four is enough.":
"Each of the two is also tried with the episodes that `ppo` lost to its own errors scored at its lowest NS and with their pairs back in the set, and one of the four is enough. Where the model's episode is scored at its highest NS, this includes a pair on which the model's file was removed and `ppo` lost its episodes to its own errors: it goes back in with both scores."

X2, in Y5.1, before "For the title (13.4), an episode that `ppo` then loses":
"H4's condition 1 (section 1) then also needs its estimate to be at least `δ` with every episode that `ppo` lost to a removed or changed file scored at the lowest NS that 7.1 takes for such a file, together with those that it lost to its own errors."

X3, at the end of Y5.1, after "A difference stops the campaign until its cause is found, as below.":
"If the cause is that the arm's answers do not repeat after all, the new record is not used. The episode is then missing with the cause `file-removed`, and what this section says of policy-as-code holds for the arm."
And in Y5.24, in place of "and the new record counts": "and the new record counts, unless 10.4 says that it is not used".

X4, in Y5.25, in place of "to replace a finished record that somebody removed or changed (10.4)":
"to replace a finished record that was removed or changed (10.4)"

X5, in Y5.26, after "except to replace a finished record (10.3, 10.4).":
"A rerun of a run with a replaced record is compared, for that episode, with the new record."

X6, in Y2.7, in place of "or `ppo` one to its own errors);":
"or `ppo` one to its own errors; 10.4 if `ppo` lost one to a removed file);"

## Questions
1. L2: if X2 is not taken, why may H4b rest on an estimate that is at least `δ` only without a removed episode of `ppo`, when an episode lost to an error in its code may not be left out in this way?

## Verdict
revise, on the supplement as a whole at a187f263a463936411df7501fcc7ba0af067607d. My findings of round 6 are placed, and the exceptions for a replaced record are sound. What is left is where the lead's new tries for the title meet my own sentence on a pair that both arms lost: read literally, a removed file can free our title, which D-0389 is there to prevent. X1 closes it. X2 has to be placed or answered in writing; the rest is at the author's discretion. With X1 placed as given and L2 placed or answered, I would pass, and I need to read only those sentences for it.
