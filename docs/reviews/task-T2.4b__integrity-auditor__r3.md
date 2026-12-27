<!-- task:T2.4b | reviewer: integrity-auditor | verdict: pass | 2026-12-27T22:05:30Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T2.4b.md, section "Round 3" (85c6977), and docs/review_responses/T2.4b-round2.md. The brief suggests no verdict. It names where the page departs from my words, and I judged that myself (below). I opened neither professor's round-2 report nor prof-or's event 2905.
- **The text.** The draft is identical at 1fb353b and HEAD, and the T1.11 draft is unchanged since 0ef2328. I read all of `git diff a6ba34d 1fb353b -- docs/review_responses/T2.4b-amendment-draft.md`:
  - the header;
  - the E10 table row and the Hari lines of E3 and E10;
  - E2.4, E8.4, E8.7 and E10.5, and E8's "What holds whatever E is";
  - the "Only gap 4 refused" bullet, four changelog rows and "The merge".
  - Nothing else changed.
- **Rebuild.** T1.11's own script, saved in my scratch folder, applied the fourth version to the first amendment's pair: "75 blocks, each old text found once". The output equals the author's folder t24b-amended-4 byte for byte: protocol 025db158...2bc2449 and env_spec aad2d811...cf20263, the values in T2.4b-round2.md. Against my rebuild of the third version, the protocol differs in 24 lines and env_spec in 11, all inside E2.4, E8.4, E8.7, E10.5 and the changelog rows.
- **The page.** Part E of docs/review_responses/T1.11-for-hari.md at 6803f9e, row by row against the text and against prof-advisor's event 2899.
- **D-0151, 21:54:17Z to filing.** grep and jq over every transcript for data/raw, sales_train, sell_prices and calendar.csv: one hit. The T2.6c agent wrote a scratch note (t26c_part2.md) that names calendar.csv; it read nothing. No data file was opened.
- **Events 2896 to 2905.** Event 2897 is another integrity-auditor instance's advice on T2.6c's V11, not a hari event. No event signed as Hari is in the range.

## Findings
- [closed] **B3.** E10's Hari line reads "for the world key (first bullet of E10.2, and E10.6) and for the rewrite of the test and shift worlds after a narrowed limit (E10.5)". The table row reads "for the world key and the rewrite". E10.5 carries ", which Hari approves under protocol 12, since it changes the test and shift worlds". The reason and the 5.2 changelog row say the same.
- [closed] **B4.** E3.10 is out of E3's Hari line, and "Only gap 4 refused" keeps it, with prof-stats's second review as the authority. The general rule and the bullet now agree: refusing gap 4 removes E3.2's world-ref_date sentence, E3.3, E3.5 and the E3.4 phrase, and E3.10 stays.
- [closed] **M3.** The page's E3 lean now reads "The first part makes the stores differ more: more changed conditions may be tested, and the trained policy gets more varied practice, which is towards us. The second makes them differ slightly less, which is against us. No overall direction is claimed." That is shorter than my words but has both directions and the net, as the text has them (E3's Effect: gap 5 against transfer, gap 4 "the other way", "No net sign is claimed"). The difference does not matter to me.
- [closed] **The two minors.** E8's row reads "an event, such as a holiday" and "the starting point of H4". That is H4's nominal comparison, C2.1, as the text has it.
- [closed] **prof-advisor's changes to part E agree with the text.**
  - The opening's third belief ("in any grocery sales often rise before a holiday") is in the text's "What was known" (prof-or's review, bearing on E8). The list of items the beliefs bear on, E1, E2, E4, E5, E6 and E8, is the union of the text's three lines.
  - E1's and E5's leans now state their conditions ("if sales stay where a lasting price change puts them"; "if clearance days sell poorly"). That fits the text's directions.
  - E10's row says Hari approves a narrowed limit, as E10.5 now does.
- [minor] **Reservations of the changed blocks, for the record.**
  - E2.4 now limits the clustered-SE counts to the selected specification. It is still a report, not reserved by protocol 12 on its own, and goes with the covariance bullet.
  - E8.4 and E8.7 add SNAP to `pto`'s zero start and have the paper state that start in every case. Both lie inside E8, which Hari approves whole.
  - No change is needed.
- [minor] **E8.4 now states a handicap older than the amendment.** The text says so ("older than this amendment, and nothing here creates it"), and the paper discloses it in every case. That is a disclosure in our disfavour of nothing, and it creates no choice. I note it only because the page's E8 row does not mention it. Hari loses nothing by its absence, since the row already names the calendar differences. Optional words for the row: "At the start of the comparison, forecast-then-optimise also begins every episode knowing nothing of event and SNAP effects; the paper says so."

## Questions
None.

## Verdict
pass. Both blocking findings of round 2 are settled in the words I gave, and the page now gives gap 4's lean towards us. The changes the two professors' second rounds brought (E2.4, E8.4, E8.7) stay inside items whose reservations are already right. The fourth version's quotes rebuild exactly to the hashes in the answers. Part E of the page now says what the text says, including the third unchecked belief, which the text itself records. No M5 file was opened during this round. I would put my name to this text going to Hari. It enters the documents only after his approval of the reserved points, and the merge must reproduce the two sha256 values above, with T1.11's decision numbers filled in, as "The merge" says.
