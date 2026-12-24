<!-- gate:G1 | reviewer: prof-or | verdict: revise | 2026-12-24T04:00:32Z | S-0001 -->
## Evidence checked
- Read: docs/review_packages/G1.md (rounds 5 and 6 section: commit 9536045, protocol v1.6.0, env_spec 1.3.4), docs/review_responses/G1-round6-lead.md, docs/review_responses/G1-round5-protocol.md in full, my round-5 report docs/reviews/gate-G1__prof-or__r5.md, decisions D-0152 and D-0158 in full.
- git diff 69ec3d9 9536045 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md: every changed line read (351 added, 74 removed). git diff --stat 9536045 HEAD on both files is empty (HEAD 4307383), so the working documents are the ones named to sign.
- ./h check: 16 PASS, no FAIL (C1 801 events, chain intact; C2 158 decisions; C4 40 runs, outputs unchanged; C6 0 freezes).
- Margin run R-20261224-034930-1bd26a (./h run show): kind dev, task T1.8, stats-analyst, commit febda4b, not dirty, exit 0. I read stdout.log, and I compared analysis/margin_band_estimate.py with the response file's appendix by reading both (the guard blocks diff with process substitution). By hand I rederived class RGM = g - (1-g) WR/(1-WR) from received = sold + spoiled and 13.5's RGM definition (protocol line 2999). I recomputed the store rows 0.21, 0.31 and 0.41 (WR 0) and 0.2568 (midpoint, WR 0.12). All agree with the log.
- **My round-5 minors, rechecked at 9536045:**
  - m9: closed. S13's sentence now says "with stock not limiting" (protocol line 1661).
  - m13: closed. The counts read "28 before ..., 30 at the G1 values" at lines 544, 1381, 1413 and 1812. A grep finds no bare "28 levels" left. 30 x 12 = 360 shift worlds is consistent.
  - m12: closed, recomputed. From P35 (lower end 2 to 4, upper end 5 to 10) and P36 (lower end 6 to 10, upper end 14 to 30), with S' = floor(S/f + 0.5):
    - f = 2^(1/3): short (2, 6), medium (6, 17);
    - f = 2^(-1/3): short (4, 9), medium (10, 26).
    - Only the four lower endpoints land on a range end. Every upper endpoint is strictly inside.
    - With lead time +1 short, +3 medium and +6 non-perishable, that makes exactly seven, as 8.2 now says.
- **The held-input rule (D-0152), against the observation:**
  - Read env_spec 3 (order of events; step 4 clips inventory position, pipeline included, to cap_i), 4 (A = 61 age bins; bin 60 is reached only by non-perishables), 10 (on_hand is N x A per position) and 15.3 (P39 D_cap = 21 days).
  - Read tests/sim/test_stock.py lines 102-120. The day-0 pipeline is empty at 1-day lead times, as D-0152's context cites.
  - Read protocol 4.3, 8.3, 8.6, 7.5 (S8, S9), 10.10 (T2.6, T3.4, T3.6), 11.1, 11.2 and 13.1 as changed. 4.10's critical ratio and EOQ rows confirm that H* reads holding_rate, order_fee and disposal_rate but not pricing_regime, as 8.6's bracketed clause says.
- **The Lerner tie, against 13.5's fixed sentences:**
  - Read env_spec 5.2 (rule table: edge_inelastic and wrong_sign SKUs get b_hat = 1/g_hi, so margin g_hi; Lambda_max = 8) and protocol 13.5 lines 3024-3033.
  - The guard blocks python for board members, so I did this by hand. It is arithmetic on assumed values, not results. With g = 1/b and profit proportional to (m - (1-g)) m^(-b) (env_spec 5.2):
    - A 10% price cut from list loses 8.5% of profit at g = 0.25 (b = 4), against 1.7% at g = 0.45 (b = 2.22).
    - A 10% rise loses 4.4% against 1.1%.
    - A 20% clearance markdown on stock that sells below its supply, with the cost already sunk, multiplies revenue by 0.8^(1-b): 1.95 at g = 0.25, against 1.31 at g = 0.45. Lambda_max = 8 does not bind.
    - Upward rationing on a short day goes the other way, and is worth slightly more at high margin: the price that cuts 1.2x demand to supply is 1.047x list at b = 4 and 1.086x at b = 2.22.
- Fadda row in docs/related_work.md (line 173): lead time 1, shelf life 5 or 7, BStr best of six. It matches the new H2 prior bullet.
- **Not checked:** the documents' sha256. The guard blocks shasum for board members, so I relied on git for content identity. I did not read the other reviewers' round-6 reports.

## Findings
- [blocking] **B1. The held set C is measured from the data, while the claims and the check about it are structural, so the rule can silently change PPO's inputs in H2 and in H4 families that 8.6 says it does not touch.**
  - **The mismatch.**
    - 4.3 and D-0152 define C as every scalar that "took exactly one value over all the observations of the run's training". That depends on the trajectories the learner happened to generate.
    - T2.6's list is the inputs constant "for every action sequence", derived from the configurations with no run. That is structural.
    - The only check (10.10, T3.6) runs one way: every listed input must be in C. Nothing checks that C holds nothing beyond the list. Nothing counts evaluation observations where a held scalar's true value differs from its held value.
  - **Concrete case in this store.**
    - on_hand is 50 x 61 age bins, and non-perishables age up to bin 60.
    - A PPO policy that keeps a fast-moving non-perishable at a few days of cover never fills that position's bins beyond about 20 to 30 days in training. Random early actions are themselves capped near 21 days of cover by P39. So those bins enter C at 0.
    - Wherever the stock ages further, the network is told the shelf holds less than it does, and it reorders against phantom shortage. This can happen on a nominal test window whose demand runs below its prehistory mean, and much more at the demand-level-down levels.
  - **What that breaks.**
    - 4.3's statement that neither tuning, the pilot, H1 nor H2 can see the rule.
    - 8.6's and the round-5 answer's statement that demand level, elasticity, shorter shelf life and unit cost move none of the held inputs. So the 8.6 sentence would not be printed where the rule acts.
    - Part of a confirmatory decline in those families would then be built in without disclosure.
  - D-0152's own wrong-if (a frozen checkpoint's dev score differs with and without the held inputs) names the right test, but no duty in 10.10 runs it.
  - **What would clear this, either of:**
    - (a) C is defined as T2.6's structural list (the inputs constant over the train worlds for every action sequence), and every other input is normalised as attempt 0 chooses.
    - (b) C stays empirical, and the protocol adds four things:
      - a two-sided check at T3.6, which reports C minus the list for every checkpoint;
      - D-0152's dev wrong-if as a registered T3.6 duty;
      - a per-episode count, in the episode record, of observations where any held scalar differs from its held value, reported for dev, for tier1-v1 nominal and for each shift level;
      - a fixed consequence when it is non-zero at nominal, namely a sentence beside H2 and 8.6's sentence applied to that family.
  - I prefer (a). From a practitioner's side, a policy that cannot see stock that is physically on the shelf is not one any store would run.
- [blocking] **B2. 13.5's "above" and "below" sentences state a direction that this simulator's own margin-elasticity tie contradicts, and D-0158 now pre-commits that "above" is the likely one.**
  - **What the sentence says.** "Markdowns and clearance are worth more at higher margins, so the pricing results may overstate what they would earn at a US grocer's margins."
  - **What the store does.** In this store g = 1/b_hat (env_spec 5.2). So a higher-margin store is a less elastic one. As the arithmetic above shows, at g = 0.45 a markdown moves far fewer units and a price move from list costs far less than at g = 0.25.
    - Clearance and static deviations are therefore worth less at higher margins here.
    - Only upward rationing is worth more.
    - The net direction is not signed by argument.
  - **D-0158 argues the opposite way.** Its "Why" says that lowering the band "makes active pricing worth more, which favours the arms that price most ... the direction the 'above' sentence already warns about". If a lower-margin store makes pricing worth more, then an above-range store understates, not overstates, what pricing would earn at a US grocer's margins. The decision and the sentence it relies on give opposite signs.
  - I passed this sentence in round 5 without checking its sign. That was my miss. It matters more now that D-0158 makes it the expected sentence.
  - **What would clear this, either of:**
    - an argument from env_spec 5.2's tie and section 6's grid, labelled arithmetic on assumed values like env_spec 7.1, that signs the effect in this store;
    - rewording both sentences (and D-0158's "Why") so that they state the comparison without a signed mechanism. For example: the store's margins, and through the Lerner tie its elasticities, are not those of a US grocer, and the direction in which that moves the pricing results is not known.
- [major] **M1. The bias of the held-input rule is stated, but S9 and S8 no longer answer the question they are registered for, for PPO.**
  - S9 is framed as "what happens to the ranking if a cost doubles". Under D-0152, PPO cannot respond to holding_rate, order_fee or disposal_rate at all, while H* re-optimises by formula. For PPO, S9 becomes a robustness test of a cost-blind frozen policy, and S8 a test of the simulator's price clipping.
  - 7.5's new bullets and 8.6's sentence say this beside the results. The question S9 answers for PPO should also be stated where S9 is defined, so that a reader of the ranking does not read a design property as a learned one.
  - Please answer in writing whether 7.5's S9 purpose sentence will be qualified for the trained policies.
- [minor] **m14. L20's "other side" leaves out the mechanic that bounds it.**
  - env_spec 3 step 4 clips inventory position, pipeline included, to cap_i. So a pipeline-blind policy's repeat orders are capped by the environment at D_cap = 21 days of prehistory mean sales (P39).
  - For non-perishables that bounds the overstock to holding cost on about three weeks of cover. For short-life perishables, three weeks of cover against 3 to 7 days of shelf life is mostly write-off.
  - The argument would be more useful with that bound and its class split stated. It would also note that ignoring the pipeline at L >= 2 can oscillate as well as overstock.
- [minor] **m15. D-0158's "most likely above" can be sharpened, from env_spec 5.2 alone.**
  - edge_inelastic and wrong_sign SKUs are placed at g_hi by rule. Inelastic and wrong-sign estimates are the usual failure on observational grocery prices with little variation.
  - So the likely neighbourhood is the g_hi row of the run (0.365 to 0.41), not the midpoint. That is 9 to 13 points above the 0.277 bound, which a practitioner reads as a convenience or specialty margin, not a supermarket's.
  - This changes no value. It tells the reader how far "above" will probably be.
- [minor] **Known weaknesses 2 and 4 (the dispersion floor, D-0157; the shelf-life and case-pack cases of D-0152).**
  - The floor's direction (understated dispersion, a slightly easier store for every arm) is right, and so are its 5% escalation and its deviation rule. I ask for nothing.
  - Weakness 4 is subsumed by B1. Under option (a) it is settled by T2.6's list alone.
- [minor] **No change to bounds or censoring.**
  - The delta does not touch 4.5, 4.9 or 4.10's formulas, the oracle's information or the observation's contents. The bound argument I accepted in rounds 4 and 5 still holds.
  - D-0152 removes information from one arm at evaluation. It adds none to any arm, so censoring parity is not breached. B1 concerns which states lose information, not leakage.
- [minor] **On the brief.**
  - The dispatch pointed me to documents and asked for no verdict.
  - The package and the cover note title their sections "the commit to sign" (written before this round's verdicts), with the condition "unless round 6 changes a document". I read that as a presumption, not a summary in place of the evidence. I judged from the diff, the run and the decisions.

## Questions
1. (B1) Is C meant to be the empirical set or T2.6's structural list? If empirical, what bounds how many evaluation observations on dev, nominal test and demand-level-down worlds have a held scalar away from its held value, and which registered duty measures it?
2. (B2) In this store, with g = 1/b_hat, is clearance worth more or less at higher margins? Please give the arithmetic, or withdraw the signed mechanism from both 13.5 sentences and from D-0158's "Why". How are D-0158's "lowering the band makes active pricing worth more" and the "above" sentence's "overstate" reconciled?
3. (M1) Will S9's purpose sentence in 7.5 say that, for the trained policies, the holding-rate, order-fee and disposal variants measure the robustness of a cost-blind frozen policy and not adaptation?
4. (m14) Does the capacity clip on inventory position bound the repeat ordering L20 describes, and will L20 say so?

## Verdict
revise. Round 6 closed my three round-5 minors cleanly: the closed-range count is right when recomputed from P35 and P36, the level counts are consistent at 30 and 360, and S13 carries its condition. The margin estimate is a correct, registered piece of arithmetic on assumed values. Two of this round's additions do not yet stand up to an inventory practitioner. First, D-0152's held set is defined from the learner's own trajectories while every claim and check about it is structural. As written, it can blank real on-hand stock in PPO's view at nominal test and at demand-level-down levels, unreported, against 4.3's and 8.6's statements. Second, the margin sentence that D-0158 now expects to print asserts that markdowns are worth more at higher margins. In a store whose margins and elasticities are tied by Lerner, the opposite holds for clearance, and D-0158's own reasoning gives the opposite sign. Both are fixes of a few sentences before the freeze and costly after it. I would pass on option (a) or (b) for B1, a signed argument or unsigned wording for B2, and written answers to M1 and the questions.
