<!-- task:T1.4 | reviewer: integrity-auditor | verdict: pass | 2026-12-23T01:36:38Z | S-0001 -->
## Evidence checked

Round 3. I read docs/review_responses/T1.4-round2.md, `git diff a403717 3263f06 -- docs/data_licence_memo.md` (the full round-3 change; HEAD has no further change to the memo or the response), ledger events 266 (second note to Hari) and 268 (round-3 evidence), and D-0026 (unchanged).

- `./h check --deep`: 15 PASS, no FAIL. `./h scan --all`: exit 0.
- Author's transcript (agent-ad5d798f76add7442.jsonl): round-3 reads ran 01:32:03Z to 01:32:47Z, matching the stated window. They covered the S1t and S3t Timeline tabs, S4b, the S2 data tab (signed out) and the Zenodo API. Nothing else was fetched and no data was downloaded. Note 266 was filed at 01:34:27Z and note 268 at 01:35:15Z, as stated.
- Against my own copies of the sources:
  - **S1t and S3t** (Kaggle page API, "Timeline" page of competitions 18599 and 18600): both read "June 23, 2020** - Entry deadline. You must accept the competition rules before this date in order to compete." Both contain "11:59 PM UTC". The memo's quote matches both.
  - **S4b** (kaggle.com/docs/competitions, headless Chrome): the three lines the memo quotes are there word for word ("users can access the complete datasets at the beginning of the competition, after accepting the competition's rules"; "Rules Tab: You must accept the rules before downloading data or submitting."; "Timeline: Watch for the Rules Acceptance Deadline and the Submission Deadline.").
  - **B.1** "which incorporate by reference the provisions and content of the Competition Website" and **B.3** "Kaggle is an independent contractor of Competition Sponsor": both match S1.
  - **S2**: the "Please sign in or register to accept the rules" text and the "Late Submission" button match my round-1 render.
  - **S11** (Zenodo API, today): title, 2024-07-03, creator "Kaggle", "Taken over from Kaggle", `cc-by-4.0`, owners `[{'id': '1154422'}]`, file `m5-forecasting-accuracy.zip` 48,009,163 bytes, DOI 10.5281/zenodo.12636070. All match.
- Round-2 findings:
  - [blocking] S4b "says only" and the unread Timeline: **resolved**. Section 3 quotes S1t, S3t and S4b in full and says plainly that round 2 was wrong. Section 5 ("Accepting the rules in 2026 (Q-020 part 3)") now separates what the texts say, what is known and what is not known, and marks the weighing as the author's reading. The weighing is fair: the Timeline line, S4b and B.5 are on the "against" side, Kaggle still offering acceptance on the "for" side, and the point is left to Hari. Section 6 adds what follows if Hari concludes that a 2026 acceptance gives no rights. Note 266 brings Hari's view of Q-020 up to date and says that it replaces note 254's part 3.
  - [major] Zenodo copy: **resolved**. S11 is in section 3. The reasons its CC BY label gives no right are labelled as a reading, and each one rests on a quoted source (B.3, S2, 7.B, S4). The memo states that D-0026 rules out this and any other mirror, and that `zenodo2024m5copy` must not be cited as a licence or a data source. Not filing a new decision is reasonable, since D-0026's choice already covers it.
  - Minors (event number, closing commit, Dominick's description): resolved.
- Acceptance text, checked against the memo as it now stands:
  - Governing terms quoted at their source with URL and date: section 3, with S1, S1t, S3, S3t, S4, S4b, S9 and S11 all dated.
  - What may be published (code, fitted parameters, aggregate figures): section 5, each row marked as rule text or reading.
  - Fallbacks with their terms: section 6.
  - Ends in a question for Hari: section 7 (Q-020, with notes 254 and 266).

## Findings

- [minor] The S4b row in section 2 says "every line on rules, acceptance or deadlines is in section 3". The page has others: "Only allowed if specified by the competition rules" (External Data), the writeup and simulation submission deadlines, and the Team Merger Deadline. None of them bears on acceptance or data use, and section 3's own wording ("three lines on rules and acceptance") is accurate. Narrow the section 2 wording when convenient.
- [minor] Section 5 "What is known" lists "access to the data after acceptance, in 2026". What was observed is that Kaggle *invites* acceptance in order to see the data. That access follows acceptance is inferred, since nobody has accepted the rules. Consider "offers acceptance as the route to the data".
- [minor] When the task closes, `./h task done` should cite 3263f06 (or later), not 991d094. The task record still holds the round-1 evidence. The round-2 and round-3 evidence is in notes 256 and 268.
- No fabrication, substitution, selective quotation or stand-in data remains. Over three rounds every quote I checked appears at its source. Each place where a source had been summarised as narrower than it is has been corrected, and Hari has been told in the ledger.

## Questions

None that block. Hari's open points are in Q-020 as amended by notes 254 and 266. They are not the author's to answer.

## Verdict

pass. The memo now meets the acceptance text, and I would put my name to it as an accurate record of what the sources say. Every quote traces to its page with a URL and time. Rule text and the author's reading are kept apart throughout. The two hard questions, how 8.B and 7.A interact for fitted models and whether a 2026 acceptance carries the 7.A grant, are set out fairly, with the evidence on both sides, and left to Hari, together with the ledger notes he needs to read before answering Q-020. The three remaining findings are minor wording and record-keeping points. This pass covers the memo's accuracy and completeness. It is not a view on whether M5 may be used, which is Hari's decision under Q-020.
