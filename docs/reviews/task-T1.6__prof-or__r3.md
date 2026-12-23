<!-- task:T1.6 | reviewer: prof-or | verdict: revise | 2026-12-23T03:16:35Z | S-0001 -->
## Evidence checked
- `docs/review_responses/T1.6-round2.md`, read in full, including the Q1 to Q9 list for the protocol.
- `docs/env_spec.md` round 3, sections 0, 5.1, 5.2, 7.1, 10 to 13, 15 (the P11, P27, P28, P30 and P45 rows and the count), 16 and 17 (L4, L21, L24 and L25).
  - `git diff a996a8a 4d08e27 -- docs/env_spec.md` gives the round-2 to round-3 changes.
  - `git diff --stat HEAD -- docs/env_spec.md` is empty, so the reviewed file is the committed one.
  - The guard still blocks `shasum`, so I could not recompute the hash in note seq 364 (84b778a8...).
- Decisions D-0052, D-0053 and D-0061, read in full.
- Ledger events read in `harness/ledger/events.jsonl`:
  - seq 356, the parts of D-0045 that D-0052 keeps;
  - seq 359 and seq 364, the round-3 evidence, with seq 364 final;
  - seq 367, the correction note.
  - The brief says the evidence was "corrected by seq 365". Seq 365 is prof-stats's T1.5 review; the correction is seq 367. This is a pointer slip, not a problem with the evidence.
- Protocol v1.1, read with `git show 9ec7374:docs/RESEARCH_PROTOCOL.md`: sections 3.5, 4.7, 4.8, 5.1, 7.5 (S8, S9) and 8.3.
  - P1, P2, Q1, Q2 and Q5 have landed.
  - Q3, Q6, Q8 and Q9 are not in v1.1. The working copy carries uncommitted edits and an untracked D-0062, which I did not review.
- `./h task show T2.4` and `T2.5`: both are owned by calibration-analyst.
- `./h check`: 15 PASS and no FAIL.
- Arithmetic by hand, not results:
  - truncated masses: s = 0.5 gives 46%; s = 0.68 gives 59%;
  - the delta method: s ≈ SE(beta) / |beta|;
  - unit cost to the cent near the band edge (p = 3.00: c = 1.650 at b = 2.222, c = 1.655 at b = 2.23);
  - the corrected critical ratio in m8, which agrees with mine (0.427);
  - the |beta| bounds at the ends of P30's range.
- On the brief: it asks me to look first at three things. That steers where I look, not what I conclude, and I judged from the files.

## Findings

Closed from round 2:
- **B4(b) and (c).** The draw is defined in every case: one truncated inverse-CDF draw, with no redraw; r = 1 for edge and wrong-sign SKUs; a chain-wide estimate in test worlds, so the spread rule cannot erase real store differences.
- **B4(a), the labels.** Each SKU's elasticity has a source, P27 is a labelled ASSUMPTION with a range, the loader enforces both, and the paper's two sentences are fixed in advance.
- **M-L1(i) to (v).** All stated in 5.2, L4 and L21. The corner lever is now the draw limit, not the band.
- **M-a.** P1, P2, P4, P5, P6 and P8 are in protocol v1.1. S8 and S9 are registered. P43, P44 and P46 are declined in writing.
- **M-b.** D-0053, item 5 of section 11, L24, and protocol 4.7's ban on designers keying behaviour to train-window end dates.
- **m8, m9 and m10.** Fixed.
- **N2.** The variant mechanics in 12.1 are clean, and making `disposal_rate` observable is right.

- [blocking] B5. The 50% threshold and the source labels can be moved after the estimates are seen.
  - Under D-0036, G2 sets P30's values, inside its ranges: perishable g_hi from 0.40 to 0.55, non-perishable g_hi from 0.30 to 0.45.
  - Moving g_hi moves the inelastic edge 1/g_hi: 2.50 to 1.82 for perishables, 3.33 to 2.22 for non-perishables. That edge decides which SKUs are `data` and which are `edge_inelastic`, and so whether the store passes the 50% test.
  - T2.4 (beta_tilde) and T2.5 (the band) have the same owner, and nothing orders them. A band sourced after the estimates are seen is a forking path aimed at exactly the guard B4(a) asked for.
  - **What closes it:** a rule in 5.2, or in D-0036's G2 procedure, that does three things:
    - T2.5 fixes P30's values by decision (from sources, or at the G1 defaults) before any beta_tilde is computed or opened;
    - the 50% test and the source labels are evaluated at that band;
    - any later change to P30 is a decision that reports the source counts both before and after it.
- [major] M-E1. Fixing edge SKUs at r = 1 (D-0052's wrong-if), from an operations view.
  - It is the right trade, since any draw below the inelastic edge would bring back B2's static corners. But three consequences are not stated.
  - **(i) Uncertainty is inverted.** The SKUs whose elasticity the data failed to identify get no world-to-world uncertainty at all, while the identified ones are drawn. The reported truncated mass covers `data` SKUs only. For P27 SKUs the nominal worlds leave out all of the uncertainty, and the paper must say so beside the truncated-mass figure.
  - **(ii) The source is readable in effect.** Section 11 says an arm cannot read "which source a SKU has". But b_hat = p_ref / (p_ref - c) can be read off the observation. For an edge SKU it equals 1/g_hi or 1/g_lo exactly, and those band values are designer knowledge (protocol 4.8). With continuous estimates, an exact match identifies an edge SKU.
  - So at nominal, every arm can know the true price response of every edge SKU exactly, which may be up to half the store. That helps model-based arms (`pto`, `heuristic`), which is conservative for H2. But it means the nominal worlds test no elasticity learning on those SKUs. Correct section 11, and state the consequence in L25.
  - **(iii) Report by source.** RQ3's elasticity family is the only place where P27 SKUs meet a misspecified elasticity. Results split by source (protocol Q3 and Q6, still open in v1.1) are therefore needed, not optional. The spec should say so, and G1 should check that the protocol carries them.
- [major] M-E2. The 50% threshold counts labels, not precision.
  - A `data` SKU needs only its point estimate inside the band. An estimate of -2.5 with a standard error of 2.0 (t = 1.25) is labelled DATA. Its s_i is about 0.8, so the truncated draw is nearly uniform on the limits and about 65% of its stated uncertainty falls outside them.
  - Calling that "calibrated to the data" in the fixed sentence overstates.
  - Either add a precision condition for `data`, fixed now (for example, s_i at most some s_max, with the weak in-band SKUs labelled ASSUMPTION and counted against the 50%), or have the fixed sentence and T2.4's report give the count of `data` SKUs above a stated s_i.
  - I accept 50% itself as a value fixed in advance. With B5 and M-E2, it means something.
- [major] M-E3. The log-normal summary (L25) states the wrong consequence of independence.
  - With department pooling and item shrinkage, the estimation errors of items in the same department are largely shared. Independent draws per item cancel across 50 SKUs, so the store-wide price response barely varies between worlds.
  - Two things follow:
    - (a) the nominal worlds represent almost none of the department-level elasticity uncertainty, which is the part that matters for a store's profit;
    - (b) protocol 3.5's spread label, based on the mean over SKUs of log|beta|, will have a very narrow train range, so nearly every elasticity level will be labelled "outside".
  - L25 says only that stores differ less in price response than real stores do.
  - Either draw a shared department component (from the pooled estimate's standard error) plus an item-specific part, or state (a) and (b) in L25.
  - The same applies to the demand-level draws within a store, which censoring biases in common.
  - The log-normal shape itself is fine at |beta| >= 1.82 (the lowest edge in P30's range). D-0052's own wrong-if, a bootstrap check, covers it.
- [minor] m11. D-0052's text says the spread limit is "raised" to reduce corners. Protocol v1.1 section 3.5 copies "raising". Spec 5.2 and the response correctly say "narrowing". Record a ledger note against D-0052, as seq 356 did, and pass the word to protocol-author for v1.2.
- [minor] m12. Text-wrapper parity requires exact values with prices to the cent. Unit cost is p_ref (1 - 1/b_hat) to full float precision in the arrays. Say that the simulator rounds the book unit cost to the cent, in both views. That also blurs the edge detection of M-E1(ii) near the edge.
- [minor] m13. Item 5 of section 11 points the date audit to "section 16, item 20". It is item 21.
- [minor] m14. The bounds after any shift in 5.2 and 12 ([0.51, 28.8]) hold only at P30's defaults. At the ends of the range, P27 runs from 1.82 to 10.0, so the bounds are about [0.42, 43]. The cap still limits demand below list, and above list 1.2^-43 is about 4e-4. Restate them as bounds at the defaults, or give them at the range ends.

## Questions
1. B5: where does the rule ordering T2.5's band before T2.4's estimates live, and who checks it at G2?
2. M-E1(ii): will section 11 say that edge SKUs can be identified from book cost, and that their nominal elasticity is then known exactly?
3. M-E2: does the `data` source get a precision condition, or does the report count `data` SKUs with a large s_i? What is s_max?
4. M-E3: do you draw a shared department component, or state the consequences in L25? If you state them, what does that do to protocol 3.5's spread label?
5. Q3 and Q6 (results and counts by source): will they be in protocol v1.2 before G1?

## Verdict
revise. Round 3 settles the mechanics I asked about:
- the draw is defined in every case and always terminates;
- every SKU's elasticity has a source label, and the loader enforces it;
- the date leak is admitted and audited;
- the variants are clean;
- the protocol cross-references match v1.1 except where noted.

Fixing edge SKUs at r = 1 is the right trade against B2's corners, and the 50% threshold is acceptable as a value fixed in advance.

One problem stops a pass (B5): the band that decides which SKUs count as data can still be chosen within its range after the estimates are seen, so the 50% guard can be moved. The fix is one ordering rule. M-E1 to M-E3 need written answers:
- what r = 1 means for uncertainty and observability;
- precision in the `data` label;
- what independent draws do to world-level spread.

With B5 fixed and those answered, I expect to pass T1.6.
