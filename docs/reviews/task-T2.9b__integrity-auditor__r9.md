<!-- task:T2.9b | reviewer: integrity-auditor | verdict: pass | 2026-12-28T08:56:09Z | S-0445 -->
## Evidence checked
- **Commit under review:** docs/review_responses/T2.9b-supplement.md at 1624d3f8322ea37031f1c6d5e2d831fbbab29640, identical at HEAD.
- **Brief and answers.** docs/review_packages/T2.9b.md, section "Round 6", and docs/review_responses/T2.9b-supplement-round2.md: the integrity-auditor's section and the table of blocks. The brief suggests no verdict. I filed before opening any other reviewer's report of this round.
- **Words I do not judge.** The search sentence of Y5.1 is my own (B7), so I leave it to the others. M6 stands in the lead's version.
- **My own statement.** I read no M5 value, worked out no world key, hash or draw, and ran no test.
- **Rebuild.** The text in force is unchanged since e85690b. T1.11's own script applied the page to it: "74 blocks, each old text found once". Result: protocol b9aa188e9ddf26db..., env_spec 9dc983dc9ef92ebb..., the package's hashes.
- **Read:** Y2.1's sentences on an unusable note; Y3.1; in Y5.1 the rules on searches and decisions and the point on a removed file; Y5.2; Y5.19 to Y5.23; Y11.13; "For Hari".

## Findings
- [closed] **B7.** A file that a person or agent removed or changed, for an arm that calls a model or for policy-as-code, is a deviation. The episode is not played again, and a retry played before it came to light is not used. A claim that involves the arm must also reject with the episode at the result that speaks against the claim: its arm's lowest NS where the test favours that arm, its highest where it favours the other (Y5.21). For the title, a model counts as ahead if it is ahead without the episode or with it at its highest. So a removal can give neither a second try nor a claim, nor free the title. The search is made before every `files=lost` retry and before any decision that leaves an episode missing. Such a decision is reviewed and approved like one that leaves a retry out. That D-0389 replaces my second sentence is right: by my words, the arm whose episode is there could have been the one counted as losing.
- [closed] **M6.** Y2.1 now says it in one way: all of the unusable note's differing entries, taken together, make one more outcome, and an entry is left out only where the runs' exit code, `infrastructure_failure` flag or recorded status shows another cause. The author's added sentence is right: such records cannot contradict `file-removed`, and only the search of 10.4 can.
- [closed] **Y3.1** is right. If an early run's scores were seen, each result is also worked out with them in place of the later ones, and a yes must hold under both outcomes, under every binding note.
- [minor] **"The folder is committed" clashes with D-0307 (Y5.2).** For a store built from M5, `episodes.jsonl`, `by_sku.jsonl` and the file of days played hold single items, and D-0307 keeps them out of git. Settle with: "and the folder is committed before the new run starts, apart from the files that D-0307 keeps out of git, whose sha256 the note gives."
- [minor] **"For Hari" does not say that Y8 rests on his signed answer to Q-042.** Settle by adding after "Six changes need your approval.": "Y8 also rests on your signed answer to Q-042."
- [answer] **Is B7 closed by the rule in point 1?** Yes (above). The one route left is the one Y5.23 names and the page tells Hari: a removal that nobody can see, because it was made outside the session logs.
- [answer] **Can I carry out what Y5.1, Y5.2 and Y11.13 ask, and by when?** Yes, each before the retry starts, or before the decision that it serves. Each rests on three things being there when it is due:
  - the session logs, which 3.5 (L3) keeps until every block is closed;
  - the run folders' files, by their hashes in the ledger or the note;
  - for Y5.2, the provider's per-call records or its totals, which are not known before T4.3. The text has me say which was done, or that neither could be.
- [answer] **Is one signature valid?** Yes, if it names this supplement by its full commit, names Y1, Y2, Y3, Y5, Y9 and Y12 as reserved under protocol 12, adds the signed answer to Q-042 for Y8, and comes after every reviewer of this round has passed.
- [answer] **Are the 213 words for Hari true?** Yes, as far as the text goes, with the minor on Y8.
  - "Only you can give episodes up" holds: a decision that leaves an episode missing is approved like one that leaves a retry out.
  - "Second tries remain where a removal goes unseen" is the honest limit.
  - "One lean our way: ... 18 days" matches Y5.1's outage rule and the package.
  - "This can only cost us a title" matches Y12's direction.

## Questions
None that hold the text.

## Verdict
pass, on the supplement at 1624d3f8322ea37031f1c6d5e2d831fbbab29640.
- B7 and M6 are closed, B7 by a rule that is better than mine, and Y3.1 is right.
- What the text asks of me can be done before each retry or decision. The one dependency is the provider's records, which are not known before T4.3, and the text says so.
- The approval is valid as described, and the page for Hari is true but for one omission. Two minors have their words.

Not checked by me: the statistics of Y5.21 and Y12 (prof-stats'), the outage and call-log rules for their field (prof-rl's), Y5.11, Y5.12 and the Y10 rows, and the two documents in full.
