<!-- task:T1.2 | reviewer: prof-advisor | verdict: pass | 2026-12-23T02:03:36Z | S-0001 -->
## Evidence checked
- Read the response (docs/review_responses/T1.2-round1.md), the lead's package (docs/review_packages/T1.2.md), the ledger note at seq 300, and D-0029 and D-0030.
  - The package lists the known weaknesses and does not steer toward a verdict. Saying that RQ2's rewording is out of scope for this task is correct.
- `git log -- docs/related_work.md`: round 2 is committed as a769a3e on top of 06cfad0. `git diff --stat 06cfad0`: +442/-83.
  - I read the whole revised document: sec. 1 (all four RQ sections), the new rows in sec. 2, sec. 4, sec. 5 (items 1-7), and the round-2 log in sec. 6 and 6a.
- `./h check`: 15/15 PASS.
- Ledger seq 282-297: 16 new reference records.
  - Verified no: nambiar, cohen, bijvank, inderfurth, qi2023, gijsbrechts, brandimarte. These match the "abstract only" and "unread" labels in the text.
  - gioia2023perishable: the record says it has no misspecification test and that its sibling SSRN paper is unread. That is honest.
- Re-opened sources to check the new claims against them:
  - DeepStock, 2603.19621v2, deployment section:
    - the pilot is described as "cherry-picked to be problematic", on 10% of international SKUs;
    - full deployment by Oct 2025 to more than 1M SKU-warehouse pairs;
    - the April 2025 comparison is against a simulated incumbent counterfactual;
    - no offline-versus-field gap is reported for the same policy.
    All four match the doc.
  - Razumovskiy et al., 2604.13998v1:
    - 1,215 non-oracle cases, aggregate loss 0.42% (Table 1);
    - worst error type 2.26% over 135 cases (Table 2);
    - price sensitivity graded at three levels but correctly specified.
    All match the doc and its graded-misspecification table.
  - Round 1 checks still hold for Shen (Table IV same-model and cross-model rows, the second attempt on seed 1, Table V's Gemini single run), Verma Sec. 6.6 and gym-invmgmt Sec. 4.1-4.3. The round-2 text now reports each of them correctly.
- Searched for an open copy of Brandimarte and Gioia (SSRN 4084025).
  - I found only the EconBiz record and the authors' 2023 C&OR paper, which the scout read and recorded.
  - I found no open copy of the SSRN paper, so the "unread, routed to Hari (Q-022)" status stands.

## Findings
- **Round-1 blocking finding 1 (RQ2 label): resolved.**
  - RQ2 is "done as worded", with its scope stated, in both the table and the heading.
  - The same-model comparisons are separated from the cross-model ones.
  - The double-counted residuals are withdrawn.
  - The narrower question is stated in a form that could come out either way, with evidence that it could.
- **Round-1 blocking finding 2 (RQ3 search venues): resolved.**
  - The OR-venue search is run and logged in sec. 6 Round 2: 10 Crossref queries filtered by ISSN, 12 OpenAlex queries (4 restricted to SSRN), and Semantic Scholar citation chasing over 246 papers.
  - The incomplete queries are listed for a rerun (sec. 6a), and D-0030 corrects D-0029's count.
  - Besbes and Zeevi now leads a conceptual-precedents paragraph.
  - Verma is described as performing our operation.
  - "Open" and "most novel" are gone.
  - What remains unread (Brandimarte and Gioia; ReStock) can only narrow RQ1, RQ3 or RQ4 further. It cannot move any of them to "open". It is now a G1 matter under Q-022, not a T1.2 one.
- **Round-1 majors: answered with evidence.**
  - The three deployment rows are added, and the RQ1 text now covers the field line.
  - Sec. 5 items 2-6 answer what the paper rests on, what it is if RL loses, the prior that no break-even appears in range, who acts on the result, and what a sim-to-sim study adds over field evidence.
  - The trace-replay argument is sound and testable: history contains no demand at prices never charged. It gives RQ3 a defensible reason to exist next to the deployments.
- [minor] **The RQ1 summary line overstates the field evidence.**
  - It says "Trained RL against tuned OR is well established in inventory, including field deployments".
  - The field comparisons are against incumbents (at Tmall, an incumbent DRL or predict-then-optimise system), not against tuned textbook heuristics. DeepStock's pilot was cherry-picked by its own account.
  - The body already says this ("against incumbents rather than tuned textbook heuristics"). The one-line summary should match.
- [minor] **Sec. 5 item 3 says that if RL loses at nominal, RQ3's break-even becomes "undefined".**
  - A reverse crossing is possible. A domain-randomised policy could degrade more slowly than a tuned heuristic and overtake it under shift.
  - The four outcome categories proposed for T1.5 do not name this case. "Non-monotone" does not cover it.
  - Carry it to T1.5.
- [minor] **gioia2023perishable and dehaybe2024drlnonstationary are recorded and read, but appear only in the search log.**
  - Add one line each to the RQ3 list "Nothing else in what I read meets the criterion", saying why each falls short. The ledger records already say why.

## Questions
These are for T1.7 and G1. They are not conditions of this pass.
1. The narrower RQ2 adds a restriction to the LLM arms on top of RQ1 and RQ3. Does RQ2 survive as a separate question, or does it fold into RQ1 as "the strongest fair LLM arms"? Decide at T1.7, with the four outcome stories written out.
2. If Q-022 returns Brandimarte and Gioia with a graded, per-level robustness test of base-stock rules, what does RQ3 still claim? The candidates I see are a trained policy, joint pricing, LLM arms, and a located break-even. Write the one-sentence contribution under that outcome now, so G1 does not wait on it.
3. If ReStock turns out to compare a fine-tuned small LLM with deep RL and closed-source LLMs on real replenishment, how do the RQ1 and RQ4 positioning lines in sec. 5 change?

## Verdict
pass. The acceptance text is met:
- a 23-row closest-work table with the required columns and an honest "Read" column, built from logged arXiv, OpenReview and GitHub searches since 2024, plus OR venues;
- a plain verdict on each RQ, checked against the sources it rests on: RQ2 done as worded; RQ1, RQ3 and RQ4 partly done.

The round-1 blocking findings are fixed in substance, not in wording. Every new number I spot-checked matches its source. What is still unread is disclosed, cannot make any RQ more open, and is routed to Hari through Q-022 before G1. I would put my name to this document as the novelty basis for the proposal defence. The three minors are for the author or for T1.5 to take up.
