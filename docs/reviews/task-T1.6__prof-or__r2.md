<!-- task:T1.6 | reviewer: prof-or | verdict: revise | 2026-12-23T02:55:44Z | S-0001 -->
## Evidence checked
- `docs/review_responses/T1.6-round1.md`, read in full, including the P1 to P11 list for the protocol.
- `docs/env_spec.md` round 2, read in full, sections 0 to 19 (1,032 lines).
  - It is committed in a996a8a ("T1.6 round-1 fixes"). `git diff --stat HEAD -- docs/env_spec.md` is empty.
  - The guard blocks `shasum`, so I could not recompute the sha256 given in ledger note seq 343 (62f7a543...). The response header still says round 2 is "uncommitted"; that is stale.
- Decisions D-0043 and D-0045 to D-0051, read in full.
- Ledger note seq 343 and handover seq 344, read in `harness/ledger/events.jsonl`. The handover's risks line names the same Lerner-clipping risk I examine below.
- `docs/RESEARCH_PROTOCOL.md`, sections 3.5 (draws and the spread rule), 5.1 (line 405), 8.1, 8.3 and 16.2.
  - `git diff --stat HEAD` shows the protocol carries 169 uncommitted changed lines. protocol-author is editing it now, so I read a version that is still moving.
  - As read, 8.3 still says "five family-directions" are visible at day 0 (the response's P1). Line 405's profit assertion still omits the three new terms (P2). Lines 160 and 432 still cite D-0031, which D-0046 has superseded.
- `./h check`: 15 PASS and no FAIL.
- Arithmetic, done by hand and checked against the spec's own formulas:
  - section 5.2, two cells of the static-gain table (b = 2.22 at r = 0.693 gives +9.1%; at r = 1.442 it gives +13.5%), and the row for 6.67 at r = 0.833;
  - section 5.2, the bounds [0.513, 28.85] and 1.2^-28.8 ≈ 0.005;
  - section 7.1, the critical-ratio grid (0.9938 and 0.9995 at the corners) and the case-pack spoilage shares (37.5% and 77.5%);
  - section 14.3, both identities and their link;
  - section 4, the shapes: A = 61 (2 x 30 + 1) and P = 12, with outstanding orders at most 10 days old;
  - the parameter count: 13 DATA plus 33 ASSUMPTION is 46.
- Still nothing to run. There is no simulator, baseline or bound code, so there is no brute-force comparison yet.
- On the brief: the coordinator asked me to look first at D-0045. That steers where I look, not what I conclude. It does not summarise the work in place of pointing to it, and I judged from the files.

## Findings

Round-1 items closed to my satisfaction:
- **B3.** P44, P45 and P46 are labelled with ranges, and the identities hold.
- **M2.** pack_min is now in place, with the guard at 20%.
- **M5.** SKU positions are stable and the item-level memory is stated plainly.
- **M6.** The lift cap is set and the bounds after any shift are stated.
- **M7.** The shapes are sized from range and grid maxima, and the loader refuses a world that exceeds them.
- **M8.** Every field of the episode record is defined.
- **M10.** Hindsight is reported only as a proven bound, the model-oracle is called a reference policy, both get t and T, N = 1 is accepted, and arms see the simulator only through the arm view.
- **Minors.** m1 to m5 and m7.
- **B1, as far as the spec goes.** The spec now owns mechanics and cites the protocol for levels. The remaining contradictions sit in the protocol (see M-a).

- [blocking] B4. The Lerner rule (D-0045) under heavy clipping leaves the world's elasticity undefined in places, and labels data-free values as DATA.
  - **Why clipping will be common.** M5's prices are seven-day averages at an everyday-low-price retailer, and they are not randomised. Item-level |beta| estimates from such data are typically pulled towards zero, and some will have the wrong sign. Most clips will therefore fall at the inelastic edge, b_hat = 1/g_hi: 2.22 for perishables and 2.86 for non-perishables.
  - **(a) Labels.** For every clipped SKU, the simulator's elasticity and its book margin are set by the P30 band (an ASSUMPTION), not by the data. Yet P11 is labelled DATA, and the paper's parameter table is generated from that label.
    - D-0036 says a DATA parameter never quietly becomes an ASSUMPTION. Writing "the paper says the share" is disclosure, not a label.
    - **What closes it:** the parameter file marks each SKU's b_hat as clipped or not, and at which edge, and the generated table shows that. A clip share is fixed now above which P11 is reported as set by assumption, by a decision for Hari under D-0036.
  - **(b) The draw is undefined at the edges.**
    - Section 5.2 step 4 sets beta = -b_hat x r_{i,w}, with r "drawn from T2.4's uncertainty" and redrawn outside (0.693, 1.442) under protocol 3.5.
    - For a clipped SKU, T2.4's uncertainty is about the raw estimate, not about the clipped value. For a raw estimate near zero or of the wrong sign, the ratio of draw to estimate is unbounded or negative, and the redraw rule can loop forever.
    - Test worlds add a further gap. b_hat (and so the book cost) is fitted on train-and-dev data (step 1, rule L1), while protocol L2 fits test-world parameters on test stores. The spec does not say whether a test store's own estimate enters as r relative to the chain's b_hat. If it does, the spread rule would redraw real store-to-store differences away.
    - **What closes it:** define r exactly, for train, dev and test worlds, and for clipped and wrong-sign estimates.
- [major] M-L1. Consequences of mass clipping that the spec does not state. Answer each in writing.
  - **(i) Price response is exaggerated.** A clipped SKU responds to price more than its data do. Take a raw |beta| of 1.0 clipped to 2.22: a 0.80 multiplier then lifts demand by 1.64x (0.8^-2.22), where the data imply 1.25x. This inflates the value of active pricing relative to the evidence, which is the direction the paper's hypothesis needs. L4 and L21 must say so.
  - **(ii) Margins pile up at the top of the band.** Clipped perishables all carry g = 0.45 and clipped non-perishables 0.35, the top of each band. The perishable newsvendor ratio is then about 0.45 for most perishables, not the band's middle. The realised margin distribution, not the band, is what the paper's table must show.
  - **(iii) Margin and elasticity move together.** Moving g_hi within P30's range moves both the margin and the elasticity of every clipped SKU at once. A margin sensitivity run is then not a margin-only experiment. Say which run, if any, isolates margin: the unit-cost shift does.
  - **(iv) The corner trigger pulls the wrong lever.** At r = 1 there are no corners by construction. Corners come only from the draw: for b_hat = 2.22, any r below about 0.86 already makes 1.20 the best price. So a corner share above 10% measures the spread of the draws, while the stated remedy is to revisit the margin band. Say what the revisit may change, and report corners separately for clipped and unclipped SKUs.
  - **(v) What T2.4 must report.** Before G2: the raw (pre-clip) distribution of b_hat by shelf-life class, the clip share at each edge, and the wrong-sign count.
- [major] M-a. The protocol still contradicts the spec on mechanics that D-0043 gives to the spec.
  - Where: 8.3's day-0 grouping (P1); 5.1's profit assertion (P2); citations of D-0031, now superseded; the oracle described as a bound (P4).
  - None of this blocks T1.6, which is internally consistent and flags each point. But the two documents freeze together, so T1.9 and G1 must check that P1, P2, P4 and P8 have landed.
  - P5, P6 and P7 must be registered or declined in writing (the heuristic's static price, the price-plausibility label and constrained rerun, the pack, picking and cost sensitivities). Until then, my round-1 questions ("what if a cost doubles", "would a retailer allow this price path") have mechanics but no runs.
- [major] M-b. The date is now observable, and with it the train windows' day index.
  - The `season` sin and cos (with K_s >= 1) and the wrapper's "day <doy> of the year", together with the weekday, fix the calendar date. 1 January falls on a different weekday in each year from 2011 to 2016, so they fix the year as well. Event names in `cal_events` already pointed this way in round 1.
  - Train windows are fixed 180-day blocks (protocol 3.3). On train worlds a learner can therefore know the day index and the days remaining, which D-0046 says arms never have. It can learn an end-game, through L12 or v_T < 1, keyed to train-window end dates.
  - The same days of the year fall mid-episode in the test windows. There such a learned behaviour would fire at the wrong time, and it would read as a policy failure rather than an artefact.
  - Section 11.5's "no year identifier" is false in effect. Correct it.
  - Add a test or a T2.9 probe: actions of the trained policy at train-window end dates against other dates. D-0051's wrong-if anticipates this, but no section 16 test carries it.
- [minor] m8. Section 7.1 gives the one-day perishable critical ratio as g / (1 + d). With disposal, the overage is (1 + d)(1 - g) p_ref, so the ratio is g / (g + (1 - g)(1 + d)). At g = 0.45 and d = 0.10 that is 0.427, not 0.409. With pi_L > 0 the underage also grows.
- [minor] m9. Section 14.5 says the classical arms "never see true demand". With pi_L > 0, the training reward reveals aggregate lost units. Parity holds, since every arm gets the same reward, but the censoring claim holds only at pi_L = 0. Say so where P44 is defined.
- [minor] m10. The constrained regime (P47) says perishables "may mark down on any day". Say whether they may also return to list, or move between levels below list, on any day.

## Questions
1. B4(a): what clip share makes P11 an assumption in effect, and how does the parameter file mark clipped SKUs?
2. B4(b): exactly how is r_{i,w} defined:
   - for an unclipped SKU;
   - for a clipped SKU;
   - for a raw estimate that is near zero or of the wrong sign;
   - for a test world, whose store estimate differs from the chain-wide b_hat?
3. M-L1(i): will L4 and L21 state that clipping strengthens price response beyond the data, and in which direction that biases H1 and H2?
4. M-L1(iv): when the corner share exceeds 10%, what may the revisit change? How are corners caused by the draw separated from corners caused by the band?
5. M-b: will 11.5 be corrected, and which test or probe checks for behaviour keyed to train-window dates?
6. M-a: which protocol commit carries P1, P2, P4 and P8? Has protocol-author registered or declined P5 to P7?

## Verdict
revise. The round-2 spec answers most of round 1 properly:
- the accounting terms are labelled and the identities close;
- the shapes are sized from the ranges;
- the bounds are described honestly, with hindsight as a proven bound and the model-oracle as a reference policy;
- the arm view settles the censoring parity for training;
- slow perishables now have real cases.

The Lerner rule is the right idea for my B2: list prices sit at the chain's own elasticity, so the naive arm is not left a free mispricing gain. But the data will clip many SKUs at the inelastic edge, and there the rule is not finished. Those SKUs keep a DATA label although the band sets their value. Their world elasticity draw is undefined for near-zero or wrong-signed estimates, and for test stores. And the effect of clipping on price response favours the hypothesis without saying so.

B4 is a few sentences of definition and one labelling rule. With it fixed, and M-L1, M-a and M-b answered in writing, I expect to pass T1.6. G1 itself still needs the protocol to carry P1, P2, P4 and P8, and to register or decline P5 to P7.
