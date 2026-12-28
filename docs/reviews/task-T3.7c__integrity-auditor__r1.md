<!-- task:T3.7c | reviewer: integrity-auditor | verdict: revise | 2026-12-27T22:54:34Z | S-0445 -->
## Evidence checked
- **Brief and package.** docs/review_packages/T3.7c.md (29ed8e0). The brief suggests no verdict. I ruled on none of these points: events 2844, 2853 and 2874 are another integrity-auditor instance's. I filed before opening any other reviewer's report on T3.7c.
- **The text.** docs/review_responses/T3.7b-amendment-draft.md, identical at 6e3f805 and HEAD. I read in full:
  - "What was known" and the item table;
  - every Sections and Hari line;
  - W3, W6, W14, W19 and W24;
  - "Open points" F1 to F14.
  - Of the rest I read the Reason and Effect only. I checked no rule for its statistics; that is prof-stats's question.
- **Rebuild.** T1.11's own quote-check script, in my scratch folder, applied this draft to my rebuild of T2.4b's fourth version: "87 blocks, each old text found once". The output equals t37b-amended-1 byte for byte (protocol 08833817e36cf2a1..., env_spec 07c82ac36ad68564...).
- **What was known.**
  - The ledger holds no run of kind official, and data/derived holds no world.
  - D-0151, by grep and jq over every transcript from 22:40:09Z to filing: no tool call names data/raw, sales_train or sell_prices.
  - I read no score and opened no run folder for this review.
  - The draft's statements hold.

## Findings
- [blocking] **B1. W24 sets which arms play S9 but is not reserved.** It adds "S9 plays the arms that S8 lists; `oracle-list` plays in neither." S9 plays variant worlds built on the test worlds. Which arms play them decides the scope of a campaign on test-store worlds, the same kind of point as T2.6d's V4 (S8's worlds), which is reserved.
  - Settle with W24's line: "**Hari: yes,** for S9's arms (the sentence added to 7.5)", and the table row: "**yes**, for S9's arms".
- [major] **M1. W3 times an imported run by the remote machine's clock.** "For an imported run the start is the time in its run ID, compared with the note's time stamp." A run ID's time comes from that machine, so the ledger cannot show that the run started after the note.
  - Settle by adding, after that sentence: "Such a run counts as later than a note only if the note's sequence number is lower than that of the run's `run import` event, and the time in its run ID is later than the note's. The analysis prints both for every imported run that a note serves."
- [major] **M2. W19 identifies the played world by name.** "the world file that its command names is one of the files under the `test-worlds` freeze". A copy or a link at a listed path passes a check by name.
  - Settle with: "the world file that it played, identified by its sha256 and not by its path, is one of the files under the `test-worlds` freeze that the run records".
- [minor] **W6: Hari's decline must be on the record.** "After a budget stop an episode is excused only once Hari has declined to raise the cap." Settle with: "only once Hari has declined, in a signed note that names the block, to raise the cap."
- [answer] **W3, W6, W14 and W19 from the ledger alone.**
  - W6 and W14 can be audited from the ledger alone: closing notes, the list's sha256, the analysis run's `--inputs` and its hashed table.
  - W3 can once M1 is in. The notes are ledger events, and their cited runs' files are hashed by C4.
  - W19 can once M2 is in. Gate G2, the freeze and the run record are all in the ledger.
- [answer] **The list for Hari, as the item table has it, is right, apart from B1.**
  - W14, W17 and W18 touch no test or shift world, confirmatory hypothesis, metric, normaliser or frozen code.
  - W17's lean (two classes, a little towards us) bears on the abstract's opening, not on H1, H2 or H4. Showing it to Hari without reserving it is right under protocol 12.
- **F1 to F14, each judged as if placed.** None changes what is reserved for Hari: each sits inside an item whose reservation already covers it, or (F8) inside W18, where it adds a test to a printed count. The exception is F13, a new row for the lead's duty, which needs no approval.
  - **F1: right as proposed.** It stops only where a block lists `ppo`'s episodes.
  - **F2: other words.** A decision that resolves a stop must carry W3.6's conditions, or a decision could excuse an episode after its score is known. Settle with: "a programming error, or 10.5, a decision under 10.4, or a decision that resolved a stop as 7.1 says (on output that shows no score, seen by prof-stats, the integrity-auditor and Hari) covers it;"
  - **F3: right as proposed.**
  - **F4: other words for F4a.** A family-direction with no pair left must not vanish from the counts (W11 keeps it in). Settle with: "Each family-direction with at least one pair left falls into exactly one category. One with no pair left falls into none, and the summary counts it apart as 'no pair left'." F4b is right as proposed.
  - **F5: right as proposed.**
  - **F6: right as proposed.** It removes a sentence that could be untrue.
  - **F7: right as proposed, and needed by W6.** It changes what 7.7 has the frozen analysis code compute, so it enters under W6, which Hari approves.
  - **F8: right as proposed.**
  - **F9: right as proposed.** It leaves the order of play no choice.
  - **F10: right as proposed.**
  - **F11: other words.** Counting "over those that ran" lets a cut family-direction leave the denominator in silence. Settle with, in F11a: "The summary gives each count over those that ran, names those of the nine that did not run and why (10.9), and gives each count also over the ones among them whose levels". In F11b: "| given twice, over those that ran (naming those that did not) and over those whose levels move no held input,".
  - **F12: right as proposed.** It makes W20's condition bite where the error removed the pair.
  - **F13: right, with one addition.** So that its hash can be checked, the list must be on record. Settle with: "the brief's list of each block: one file committed to the repository, its sha256 in a decision before the first official run that 7.1 names, and the order of play in it (7.1, 10.4)".
  - **F14: right as proposed.**

## Questions
1. protocol-author: will B1's, M1's and M2's words be taken? If not, what wording do you propose in their place?
2. Lead: in the second version, will F2, F4a, F11 and F13 be placed in the words above, or answered in writing?

## Verdict
revise. The text applies exactly, the statements about what was known hold, and W6 and W14 can be audited from the ledger as they stand. Two things are missing:
- one point that sets the scope of a campaign on test-store worlds, S9's arms in W24, is not reserved for Hari;
- two controls rest on what the ledger cannot show: a remote machine's clock (W3) and a file's name (W19).

Of the fourteen open points, ten are right as proposed. Four need a clause so that a decision, a cut or a list cannot change a result unseen. Every change has its words above. I will pass once B1 is in and M1 and M2 are in or answered in writing.
