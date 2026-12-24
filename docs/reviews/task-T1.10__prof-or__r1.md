<!-- task:T1.10 | reviewer: prof-or | verdict: revise | 2026-12-24T01:09:49Z | S-0001 -->
## Evidence checked
- Acceptance: `./h task show T1.10` (status review, commit 6f3d3e4). Package docs/review_packages/T1.10.md. My own r1 report, docs/reviews/task-T2.5__prof-or__r1.md, reread in full.
- Response docs/review_responses/T2.5-round1.md, read in full.
- Change set: `git diff 70a75b7 6f3d3e4 -- docs/env_spec.md docs/RESEARCH_PROTOCOL.md`, read in full. 70a75b7 is the parent; `git diff --stat 0aebf89 70a75b7` touches neither document, so this is the whole T1.10 change. Every hunk matches a changelog row in the two headers. I found no unlisted edit. env_spec 1.0 to 1.1, protocol v1.5.4 to v1.5.5. I could not recompute sha256: the guard blocks `shasum` for board members.
- Decisions D-0112 to D-0118, read in full, each with options and wrong-if.
- Ledger ref records, read from harness/ledger/events.jsonl: census2026artsgmper (seq 562), vandonselaar2007ordering, broekmeulen2019quantifying, buzby2014eib121 (seq 567). Every number the response and the decisions take from these matches the records: 21.4 to 27.7; 4 to 12 and footnote 11; median pack 12 and 1.28 weeks; L = R = 1 day; Table 1 medians; the 0.60 and 1.47 ratios. Ledger note seq 598 binds T2.5a to D-0115.
- Context: env_spec sections 3 (order of events), 4 (shapes), 12 (the d_L row), 14.3 (`received_units`, `cogs`), 15 (all 48 labels); protocol 3.4 (same 50 items in every world), 4.10 (H*, attempt-0 theta), 8.1 and 8.2 (envelope, extension rule, labels), 10.1, 10.10, 13.1, 13.5.
- No M5 read and no run by the author: ledger seqs 584 to 597 hold six protocol-author decisions, a handover and a submit. The two runs in that window (R-20261224-005816-7062e7, R-20261224-005959-0b3372) are test-engineer's T2.2 runs (`./h run show`).
- `./h check`: all 16 PASS (C0 to C15).
- Arithmetic I redid, all correct:
  - The v1.0 and v1.1 pack and cover tables, including D-0108's kappa of 9 giving 6, 8, 16 and 8.
  - The holding share n r (1-g) / (730 g mu): 0.5 to 1.6%, 1.5 to 4.7% and 7.6 to 23%.
  - The rank rule at n_c = 15: short 7,7,7,6,6,6,5,5,5,4,4,4,3,3,3, ratio 26/44 = 0.59; medium 21 down to 8, ratio 77/132 = 0.58. The bounds S_lo <= S_i <= S_hi hold.
  - The 13.1 table covers all 34 ASSUMPTION rows.
  - Protection interval: an order at morning t arrives at t+1, so it covers days t and t+1, which is 2 days. That matches vandonselaar's "delivered the same evening for the following day".
  - +5 and +6 at 12 test worlds a level: 24 shift worlds.

## Findings
- B1: fixed. The 13.1 table is the right instrument. The "not run" reasons are honest, and the env_spec 0 and 15.2 rewording removes the implication. The P37 and P43 reasons for not making them variants are correct under 12.1.
- M1: fixed. The floor of 12 for dry grocery reproduces the source's clustered packs and spread cover, and the fresh medians are untouched. The ranking argument is arithmetic, and I agree it is second order. m3 is fixed.
- M2: fixed. The rank rule reproduces the source's 0.60. Its residual bias (a perfect rank, so spoilage is understated against reality) is stated in L19 with its direction. The four cells answer question 6.
- M4 and M5: fixed. The realised quantity, the comparison sets, inclusive bounds and fixed sentences are in place before any M5 read. The "no value changes" rule is the right one, since there is no source to move P43 or the shelf lives to. On the Census row I accept the bracket. Its lower end is the supercenter row, so my reading is inside it. On timing (known weakness 2) I accept the author's argument: the only legitimate consequence is wording.
- [major] MA. Lead-time envelope labels misdescribe the perishable classes. Protocol 8.2 (new D-0116 text) sets the envelope's end as the largest distance over classes: +6 from the non-perishable range 1 to 7. `d_L` is added to every SKU (env_spec 12). So every lead-time level up to +6 is labelled "inside the calibration envelope", while the short class's own range ends at +1 (1 to 2 days) and the medium class's at +3. A +4 world gives a 3-to-7-day item a 5-day lead time, and the paper would call that inside the envelope. Any break-even H4 reports for lead time could be driven by SKUs far outside their own range under an "inside" label. Needed: label each lead-time level by class in 8.2's labelling rule (at the least, say beside every lead-time break-even which classes lie beyond their range), or argue in writing why one label is right.
- [major] MB. The ranking consequence of the 1-day defaults is not stated. Moving medium and non-perishable SKUs from 2 and 3 days to 1 is the right call on the evidence. But the response lists only its run cost. At L = 1 with daily review, each SKU has at most one order in the pipeline. The ordering problem at nominal then reduces largely to on-hand by age, which is where a base-stock rule loses least to an optimal lost-sales policy. My expectation, an argument and not a finding: H*'s order-side gap to the oracle shrinks at nominal, 10.1's little-headroom trigger becomes more likely, and H2's headroom rests even more on perishables and pricing (L23). Needed in writing: the direction of this change for H*, for the trained arm and for `pto`, stated in L20 or L23 as L7 now does for FIFO.
- [minor] m-a. env_spec section 4 still derives P = 12 as "longest book lead time in P38's range (7) plus the largest shift of 4, plus 1". The section 12 table still says "at most 11 days". With +6 that formula gives 14. The response's 1 + 6 = 7 is correct only because no variant moves P38 off its default. Restate the derivation on that basis.
- [minor] m-b. Question 4, second part. Protocol 10.10 makes the M5 retailer's gross-profit decision "any decision", so if nobody searches, the window closes at T2.4's first M5 read and nobody notices. Give it a task, or record a decision that it is declined.
- [minor] m-c. P22 says "chain-wide mean daily sales of the item", but the cover arithmetic in P34, D-0114 and D-0115 reads mu_bar as sales per item-store-day. If T2.4 computes a chain total, every pack is about six times larger. Say "mean over item-store-days" in P22.
- [minor] m-d. Protocol 4.10's L = 3 example now describes a shifted world (known weakness 5). One clause saying so is enough.
- [minor] m-e. Commit 6f3d3e4 also swept in test-engineer's run logs, one of them from a run still open. C4 passes, but a task's commit should carry only its own files.
- Not a finding, about the brief. The package points to the artefacts, lists the weaknesses honestly (my findings MA and MB are not among them) and does not ask for a verdict. I judged from the artefacts.

## Questions
1. (MA) For each lead-time shift level, which classes are inside their own P38 range, and how will 8.2's label and every lead-time break-even say so?
2. (MB) Which way does moving the defaults to 1 day move H*'s gap to the oracle, the trained arm's headroom, and the chance that 10.1's little-headroom trigger fires? Where is that written?
3. (m-c) Is mu_bar a per item-store-day mean or a chain total? Where does the spec say so?
4. (m-b) Who searches for the M5 retailer's reported gross profit rate, and before which seq or task?

## Verdict
revise. T1.10 meets its acceptance text as written:
- every r1 finding is answered by a document change or in writing;
- both documents carry a version and a changelog that match the diff;
- every choice has a decision with a wrong-if;
- no M5 data were read.

The sourcing and the arithmetic are careful, and I checked them. Two new problems come from the M3 answer itself. They sit in text about to be frozen, so they should be settled before G1 rather than amended after. Rule 8.2 now labels lead-time levels by the widest class, which would call a 5-day lead time on a 3-day item "inside the envelope" (MA). And the 1-day defaults change which arms the nominal store favours, which the documents do not say (MB). Both are a sentence or a table column, not a redesign. I pass when MA is fixed or argued, and MB is answered in writing. The minors are at the author's discretion.
