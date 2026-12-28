<!-- task:T2.9b | reviewer: prof-stats | verdict: pass | 2026-12-28T10:44:14Z | S-0445 -->
## Evidence checked
- Text judged: `docs/review_responses/T2.9b-supplement.md` at 1a8f6d01550013c5cce6fc62e43d4dd94c20b8f9, on top of my readings of rounds 4 to 8. Read: Round 9 of the package, the diff of the answers page `T2.9b-supplement-round4.md` from 930caa020f8dd83a1db7eb246bd4366835e26e1a, and event 3913.
- `diff` of the two placed protocols (`t29b-sup7/after` and `t29b-sup8/after`): three places differ, the version line, one row of the changelog, and the point "A run that is set aside" in 10.4. env_spec is the same in both. This is what the package says.
- `git diff --stat 1a8f6d0` on `docs/review_responses` and the protocol: empty, so main has the same text.
- 7.5's paragraph on the count and 7.6 on the order of the sentences, for the question on Z1.
- `./h check`: every line PASS, C0 to C15, at 3,914 events.
- Not checked: the package's two hashes (the guard refuses the command to board members), the author's scratch script on the three details, and any code (none of the lab's follows these rules yet). In the diff of the supplement I did not read the end of Y5's notes for reviewers; the text to be placed I read in full. No test suite and no registered run was started. I have not opened prof-rl's report of round 8.

## Findings
- [minor] N1, Z1, the sentence and the count: I agree that both are settled on T3.7f's page of expected values; the text does not need them. The rule that decides the yes is in the text, and only the wording and a count are open. My condition is that they stand on that page before its code is written and before any score exists, as event 3913 says, and I will hold the page to it. My proposal for the page:
  - The count: these further tests are in it. By 7.5 a test is one p-value set against an `α` for a printed classification, and they are that, like the further tests for own errors.
  - The sentence for a claim, in the abstract too where the comparison is there: "On the episodes that count, the test put `<A>` ahead of `<B>`. It no longer did once the `<n>` episodes of `<arm>` whose runs had lost a file (`<decision>`) were scored at their known results (`<estimate>`, `<level>` interval `<lo>` to `<hi>`), so we do not make the claim." The comparison is then classified as if the test had not rejected. A slope, H4's two conditions and practical equivalence need their own form, as they have in 7.1 and 8.6.
  - The sentence for the title: "With the `<n>` episodes of `<arm>` whose runs had lost a file (`<decision>`) scored at their known results, `<model>` would be ahead of these policies, so the title claims no lead."
- [minor] N2, the changelog row for 7.1 and 10.4 (Y10.5) does not name Z1's rule. No reason for another round; add it only if the text is opened again for something else.
- Z1, Z2 and Z3 are placed as I gave them and where they belong.
- How Z1 is read: yes, as I meant it. Every try of 7.1 is made with the pair out, and once more with the pair back at its known result. The second time is the analysis as it would have been without the loss, so the loss can give nobody a yes. The three details:
  - 1, the known result is among those that give its arm's lowest and highest NS the second time: right. Otherwise an own error could be scored above a result in the same set.
  - 2, several such episodes come back together: right. All of them back is the set that was observed. Single combinations are nobody's data, and two losses can each be harmless alone and take a claim away together.
  - 3, a loss of the other arm on the same pair decides the second time by rows 1 to 4: right. If that loss has any other cause and no known result, there is no difference to work out, and the pair stays out.
- Row 10 of tables 2 and 3 follows from Z1 in every cell. The cell on S10 rests on "What stays open": a source has no second try. I accept that limit for a secondary result, since it is named.
- The two phrases of prof-rl: right for the statistics. A further run from file is no new draw, and the entries on days and calls from file differ by design.
- The corner in "What stays open" (a failed run with a finished episode loses its call log, and its one retry fails too) needs three faults on one episode, and the first score is still printed beside. I accept it as named.

## Questions
None that has to be answered before the text is signed.

## Verdict
pass, on the supplement as a whole at 1a8f6d01550013c5cce6fc62e43d4dd94c20b8f9. M1 of round 8 was the last finding that stood in the way, and Z1 closes it: an observed result no longer leaves the analysis at no cost. My blocking and major findings of the earlier rounds are placed or answered. What the text cannot see is named in it. The pass is on the words; that the code follows them has still to be shown by T3.5b's and T3.7f's tests before the first official run.
