<!-- task:T1.6 | reviewer: prof-or | verdict: pass | 2026-12-23T03:38:49Z | S-0001 -->
## Evidence checked
- Commit c5a7e58, as the brief names it.
  - `git show --stat c5a7e58`: env_spec, the round-5 response and D-0070.
  - `git diff --stat c5a7e58 -- docs/env_spec.md` is empty, so I read the committed file.
  - The guard blocks `shasum`, so I could not recompute note seq 404's hash (d253e7d8...).
- `git diff 214b18f c5a7e58 -- docs/env_spec.md`, every changed line:
  - section 5.2, steps 1, 4 and 5 (the loading, the tail-stable evaluation, the clamp);
  - the one-factor caveat in the exactness bullets;
  - the check before G2 (loadings and floored count);
  - section 13 (the draw order, e_i drawn for every SKU, shift and variant worlds on their base world's key);
  - P28, section 16 item 20, and L25.
  - Nothing else changed apart from decision IDs. No new mechanism was added beyond drawing e_i for every SKU, which is a stream-ordering detail.
- `docs/review_responses/T1.6-round5.md` and D-0070, read in full. Ledger note seq 404 read.
- `./h check`: 15 PASS and no FAIL.
- On the brief: it summarises the change ("B7 is answered with your definition"). I did not rely on that; I checked each changed line against my r5 finding.

## Findings
- **B7, closed.**
  - w_i = max(0, Corr(ln|beta_tilde_i|, ln|beta_tilde_d|)), from the selected model's own covariance or posterior draws, is the right definition.
  - It is 0 when the fit gives no correlation, and the floored count is reported.
  - It reduces to s_d / s_i under unit loading. Under partial pooling it is about (1 - lambda_i) s_d / s_i. The spec says both.
  - The one-factor caveat is stated correctly: w_i w_j reproduces the fitted item-item correlation only under a one-factor structure. D-0070's wrong-if covers the case where it does not.
  - The levels use the same definition.
  - The exactness argument does not depend on w within [0, 1], as the response says.
  - Flooring at 0, and 0 when the fit gives none, errs against the transfer hypothesis. That is the right direction.
- **m16, closed.** The clamp's effect is restated correctly (it binds only for |z| > 7.03, with probability about 2e-12), and the spec requires a tail-stable evaluation.
- **m17, closed.**
  - The draw order is explicit: departments by ascending ID, SKUs by position, then levels.
  - e_i is drawn for every SKU, so a change in one SKU's source cannot shift another's draw.
  - Shift and variant worlds use their base world's key for both streams. This makes the pairing that protocol 8.3 and S9 rely on explicit, and it was implicit before. Item 20 tests both points.
- [minor] m18. Carried, not for this review, as the brief says.
  - The protocol sentences T1 to T4 of the round-5 response must land in the committed protocol before the T1.9 freeze: cite D-0070 instead of D-0065, the loading wording in 16.1, the spread-label sentences, and the holdout-selected specification in 3.5.
  - T1.9 should check that.

## Questions
None for this task.

## Verdict
pass. docs/env_spec.md (commit c5a7e58) meets T1.6's acceptance text.
- It defines the order of events in a day, the state, the observation, the actions and their limits, the costs and accounting, termination, and what the agent cannot see, including what can still be read off in effect (item identity, the date, edge SKUs).
- Every parameter is labelled DATA, CITED or ASSUMPTION with a range, and each SKU's elasticity carries its own source label.

Over six rounds, the points that would have made a practitioner distrust the store have been fixed or stated with numbers:
- a free pricing gain over the list-price arm;
- unlabelled cost terms;
- array shapes too small for the ranges;
- the bounds described as more than they are;
- censoring parity in training;
- case packs that removed the hard perishable case;
- a margin band that could be chosen after seeing the estimates;
- a world draw that cancelled its own department component, or overstated it.

The operating parameters are still uncited until T2.5, and the paper must carry limitations L1 to L26. That is honest and correctly labelled, and I would put my name to this specification.
