<!-- task:T1.4 | reviewer: integrity-auditor | verdict: revise | 2026-12-23T01:31:28Z | S-0001 -->
## Evidence checked

Round 2. I read docs/review_responses/T1.4-round1.md, docs/data_licence_memo.md at a403717 (HEAD has no further change to it), D-0026, and ledger events 253 (D-0026), 254 (note to Hari) and 256 (the round-2 evidence). The lead pointed me to event 255 for the evidence, but 255 is the T1.1 review. The evidence note is 256.

- `./h check --deep`: 15 PASS, no FAIL (257 events, chain intact). `./h scan --all`: exit 0.
- Author's transcript (agent-ad5d798f76add7442.jsonl, tool calls 01:20:34Z to 01:28:41Z): the round-2 reads ran 01:21:55Z to 01:24:53Z, matching the stated 01:21 to 01:25 window. The S9 Drive viewer shows "Sign in", so the author was not signed in. No data file was fetched. The Dominick's manual was opened in the viewer but not saved. INFORMS returned 403. There were 32 dunnhumby checkboxes.
- Against my own copies of the sources from round 1 (the Kaggle page API text for S1 and S3; S9 read from the organisers' Drive copy):
  - Rule 8.B as now quoted in section 3 matches S1 word for word (only the markdown link is removed), and S3 is identical.
  - These quotes match the source: 8.A "developed in connection with or based upon ... relevant to the Competition" and "during the Competition Period"; 7.C "to develop and test your models and Submissions"; 8.C "the model to generate the Submission"; A.1 "and the source code used to generate the Submission" and "that in no event limits commercial use of such code or model containing or depending on such code"; B.1 both phrases; B.3 "have accepted and are subject to the Kaggle Terms of Service at www.kaggle.com/terms in addition to these Rules"; B.4 "For the purposes of Prizes"; B.5 "prior to the Entry Deadline".
  - The S1 timeline says Entry Deadline June 23, 2020 11:59pm UTC and End Date June 30, 2020 11:59 PM UTC.
  - S9 says "open access article under the CC BY license"; "initial training data set became available to download on the Kaggle platform"; "rules of the competition, prizes, and additional details were all made available on Kaggle and the M5 competition's website"; "generously made available by Walmart"; 42,840 series.
- New checks this round:
  - kaggle.com/docs/competitions (S4b), rendered in headless Chrome.
  - The M5 Accuracy "Timeline" page (Kaggle page API, page id in competition 18599).
  - dunnhumby page source: 32 `type="checkbox"` and 32 "I have read and agree to the".
  - pubsonline.informs.org/page/mksc/online-databases: HTTP 403.
  - Zenodo API, record 12636070.
  - docs/RELATED_WORK_SEED.md lines 41 and 102.
- Round-1 findings:
  - [blocking] 8.B cut short: **resolved**. The quote is in full, "nothing about ... models" is gone, the two readings are labelled as the author's, and the note in event 254 gives Hari the full text.
  - [major] 8.A backwards: **resolved**.
  - [major] S9 content claimed without reading: **resolved**. It was read, and what the memo says it contains is accurate.
  - [major] 7.A overreach: **resolved**. The row is split and the Source column added.
  - All six minors: resolved or honestly disclosed. Dominick's is correctly attributed to my check, not the author's.
  - Questions 1 and 2: answered. Question 3: see the blocking finding below.

## Findings

- [blocking] **S4b is quoted as saying "only" one thing, but it says two. The line left out bears on the question it was read for, and a second source on the same point was not read.**
  - Memo section 3 says: "S4b ... It says only: 'You must accept the rules before downloading data or submitting.' It says nothing on late acceptance." Section 5 ("Accepting the rules in 2026") says: "No text in S1, S3, S4 or S4b addresses accepting the rules after the deadline."
  - S4b's next line, which is in the author's own tool result at 01:22:36Z, reads: "Timeline: Watch for the Rules Acceptance Deadline and the Submission Deadline."
  - The M5 Accuracy Timeline tab, which B.1 incorporates into the Rules ("incorporate by reference the provisions and content of the Competition Website"), reads: "June 23, 2020 - Entry deadline. **You must accept the competition rules before this date in order to compete.**"
  - Both statements weigh against the reading that accepting the rules in 2026 gives Hari the 7.A grant. That is Q-020 part 3, which decides whether T2.1 can acquire M5 at all. The memo and note 254 weigh the question as "supported by the fact that Kaggle offers it and undercut by B.5's deadline", without these two texts.
  - This is the same pattern as round 1's blocking finding: a source summarised as narrower than it is, on the very point put to Hari. Neither text settles whether a data grant attaches after the deadline. The Timeline line is about acceptance "in order to compete", so leaving the point for Hari remains right.
  - To pass: quote both lines, correct "says only" and "No text in ... S4b", and add both to a ledger note for Q-020 part 3.
- [major] **A third-party copy of M5 that carries a stated CC BY licence is not addressed, although another document leaves its terms to T1.4.**
  - Zenodo record 12636070 (API, read today): published 2024-07-03, creator "Kaggle", description "Taken over from Kaggle", `license: cc-by-4.0`.
  - It is already in the project's references (ledger event 211, `zenodo2024m5copy`). docs/RELATED_WORK_SEED.md line 102 says "T1.4 decides the terms".
  - The memo's reasoning covers only copies with *no* stated terms ("A copy with no stated terms gives no wider right"). It does not cover a copy that carries a licence the uploader could not grant.
  - D-0026's "acquire via Kaggle only" already rules the copy out in practice, so this is not blocking. But T2.1, or a reader of the references, could take the CC BY label at face value. Answer in writing, with one row or line in sections 3 or 4 naming the record and saying why its licence field gives no right.
- [minor] The task record still carries the round-1 evidence (`commit: null`). The round-2 evidence is only in note 256, and it cites 991d094 while the round-2 work is at a403717. Closing the task should cite a403717 (or later).
- [minor] Section 4 says the Dominick's viewer "could not be scrolled". The response says "clicks inside it were refused (embedded frame)". These are consistent with the transcript, but use one description.
- No fabrication, substitution or stand-in data. Every new quote I checked appears at its source with the stated meaning, except the S4b "only" above.

## Questions

1. With the M5 Timeline line ("You must accept the competition rules before this date in order to compete") and S4b's "Rules Acceptance Deadline" added, does the memo's account of Q-020 part 3 change? How will Hari see the corrected version, given that note 254 cannot be edited?
2. What does the memo say about the Zenodo copy (record 12636070, CC BY 4.0 by a third party), and will D-0026's "Kaggle only" be stated to cover it explicitly?

## Verdict

revise. The round-1 blocking finding and all three majors are properly fixed. Rule 8.B is now quoted exactly, the two readings are clearly labelled as the author's own and are sound, S9 was read and is accurately reported, and the Source column makes rule text and reading distinct throughout. I have one blocking finding left. The memo says S4b "says only" one thing when its next line refers to a Rules Acceptance Deadline, and the M5 Timeline tab says the rules had to be accepted before June 23, 2020 "in order to compete". Both bear directly on Q-020 part 3, and Hari should weigh them. Fix those two statements, add both texts to the ledger for Q-020 part 3, and answer the Zenodo point. I expect to pass on that.
