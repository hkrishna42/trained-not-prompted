<!-- gate:G1 | reviewer: prof-or | verdict: revise | 2026-12-23T04:13:09Z | S-0001 -->
## Evidence checked
- PLAN.md section 7 (G1 row: novelty checked, protocol and environment spec complete, licences understood); `./h gate status` (G1: five board reviews outstanding; T0.7, T0.8, T0.9 todo).
- `./h check`: 15/15 PASS, 436 events, 0 freezes, 4 runs on record (smoke only). No simulator, baseline or bound code exists yet, so the brute-force comparison of the bounds cannot be run at G1. It is T3.3's deliverable, and I checked the argument and the acceptance text instead.
- `docs/env_spec.md`, `git diff c5a7e58 HEAD`, every changed line, against `docs/review_responses/T1.6-reconciliation.md` items 1 to 14. All of them are wording or cross-references. Section 14.4 adds `oracle-list` (kind "model", index 5); 14.5 and item 14 name exactly three privileged callers. No mechanic, value, range or label changed. I passed the spec at r6 and that stands.
- `docs/RESEARCH_PROTOCOL.md` v1.3.1 (9aa4355; unchanged to HEAD), read in full for my remit: sections 1 (H2, H4), 4.1 to 4.8, 5.1 to 5.6, 7.5 (S8 to S11), 7.6 (the reason for delta), 8.1, 10.1, 10.7, 10.9, 11.2, 12 and 13.1 to 13.5. I also checked `git diff 9aec75c 9aa4355`.
- D-0073 and D-0078 in full. `./h task show` for T3.1, T3.2, T3.3, T3.3a and T2.5. The `needs_gate` fields in `harness/tasks.json`: T3.1, T3.3 and T3.3a have none, so they depend only on T2.3, not on G2.
- `docs/related_work.md` lines 50 to 125 (gym-invmgmt: "informed multi-stage stochastic programming 95, the strongest causal method", against PPO-Transformer 75).
- env_spec sections 3, 5.2, 6, 7, 7.1, 8, 14.4 to 14.6 and 17 (L1 to L26), re-read for the naive, pto and oracle questions below.
- Earlier reviews (`docs/reviews/task-T1.5__*`, `task-T1.6__prof-or__r1..r6`), grepped. Neither naive's handling of write-offs nor pto's certainty-equivalence has been raised by any reviewer. The protocol's arm definitions have not had an OR review before this gate. T1.5 was reviewed by prof-stats and prof-rl.
- Verified for a recommendation below: Broekmeulen and van Donselaar (2009), "A heuristic to manage perishable inventory with batch ordering, positive lead-times, and time-varying demand", Computers & Operations Research 36(11), 3013-3018, doi 10.1016/j.cor.2009.01.017. I checked the bibliographic record only, not the full text.
- On the brief: the lead's dispatch named the package and the report format and nothing else. The package summarises the work, but it lists its weaknesses and points to the artefacts. I judged from the artefacts.

## Findings
- [blocking] **B1. The predict-then-optimise arm is pre-registered in its weaker form.**
  - Protocol 4.1 and T3.2's acceptance text fix `pto` as "online demand estimate feeding a certainty-equivalent rolling plan".
  - In a lost-sales store with perishables and case packs, a plan made against mean demand carries no safety stock. Against right-skewed negative-binomial demand it runs close to a coin-flip in-stock rate on high-ratio SKUs. No replenishment practitioner would accept it as "a predict-then-optimise planner", the phrase 13.2 puts in the abstract.
  - The lab's own nearest precedent (related_work lines 54 to 57 and 123) is a stochastic programme. It reached 95% of oracle, the strongest causal method there. Choosing the certainty-equivalent variant after citing that is the "pick a weaker variant" pattern lab-integrity names. Here it is the design, not intent, but it would read that way.
  - The tuning loop cannot repair this. Turning CE into a scenario or quantile plan contradicts the frozen definition and would be a deviation.
  - `pto` is one of the two arms of the primary hypothesis H2, and the definition freezes at T1.9. So this must be fixed before the freeze.
  - What closes it: amend 4.1, and T3.2's acceptance text, so that `pto` is a rolling-horizon plan that optimises expected profit against the forecast distribution, re-solved daily. Scenario/SAA or quantile (newsvendor-adjusted) plans would qualify. Prices, including markdowns, are planned jointly. The forecast is censoring-aware: it uses the sold-out flags (env_spec 14.5 already allows it). If the lab prefers to keep CE, it must give a written argument that a tuned CE plan with an explicit safety-stock term is what a practitioner's planner does. The paper then calls the arm "certainty-equivalent planner", not "predict-then-optimise planner".
- [major] **M1. The naive anchor never replaces write-offs, so for perishables it decays.**
  - Protocol 4.5 grows the counter u only by sales. A spoiled unit leaves inventory position and is never re-ordered, so IP never rises above its day-0 value, apart from case rounding.
  - On perishable SKUs naive therefore drifts down until spoilage is rare, with chronic stockouts where shelf life is near lead time.
  - Store systems with perpetual inventory replenish the on-hand drop, write-offs included.
  - This matters beyond the anchor. D = J_oracle - J_naive is inflated by a defect a trivial fix removes. That inflates every arm's NS, including the pilot trigger NS_dev(heuristic) >= 0.9 ("little headroom"). It also changes what delta = 0.05 means in profit, and re-weights pairs in Δ̄, because the shelf-life mix differs by world.
  - The sign of each paired difference is unaffected. The scale and the framing triggers are not.
  - Answer in writing before the freeze: keep sales-only replacement with an argument, or change it to replace sales plus write-offs. Either way, state the consequence for D on perishables.
- [major] **M2. The pilot can run before the simulator freezes.**
  - T3.3a needs only T3.1 and T3.3, which need only T2.3. Neither has `needs_gate: G2`. Protocol 10.1 says "before G2 or after it", and D-0073 says "Run it in Phase 2".
  - Several pre-G2 choices are still discretionary, all of them "by decision":
    - the D_cap revisit (env_spec 7.1, T2.8);
    - narrowing the draw limit on corners (5.2);
    - the T2.9 end-game fix: "a change to the terminal valuation, or to the window design".
  - 10.1 closes this by disclosure only. The pilot loses nothing by running after the T2.12 freeze: its purpose is to come before PPO training and tuning.
  - What closes it: give T3.3a `needs_gate: G2`, or state in 10.1 that the pilot runs only after `sim-v1` is frozen.
- [major] **M3. The pricing share and the headroom sentence depend on the oracle's quality, and nothing pre-registered bounds it.**
  - On full-size worlds `oracle` and `oracle-list` are the same approximate planner on action spaces of different size. Its shortfall is unlikely to be the same in both, so PS mixes planner quality into "what pricing is worth". D-0078's reason ("the same planner") removes the difference in code, not this one.
  - The little-headroom sentence ("so little headroom was left for learning") is a claim about the attainable optimum. NS_dev(heuristic) >= 0.9 supports it only if the oracle is near that optimum.
  - The only pre-registered validity check on the oracle is 5.4's "passes its brute-force checks" on tiny instances (N = 1, T = 5). That shows correctness, not quality at T = 180.
  - What closes it:
    - T3.3 reports the oracle's optimality gap against exact DP on the largest single-SKU instances it can solve exactly (short shelf life, short lead time, full T), with prices free and with prices at list. PS is then exact there, and can be compared with the planner's.
    - The pilot also reports the oracle's and the heuristic's NS_h on the dev pairs.
    - The headroom sentence is worded relative to "the reference planner" unless the oracle's NS_h on dev is close to 1.
    - All of this reads no compared arm's score, so it creates no fork.
- [major] **M4. The declined cost sensitivities P44 and P46 cost no simulation, so declining them buys nothing.**
  - At evaluation arms receive no reward (env_spec 14.5), and pi_L and v_T enter only the score. So a frozen arm's trajectory on a test pair is identical at any pi_L or v_T.
  - J under pi_L in (0, 0.5] or v_T < 1 is therefore an exact re-scoring of `tier1-v1`'s recorded lost units and end stock. That is the same "not retuned" logic S9 already uses.
  - The stockout goodwill cost is the first parameter a retail practitioner will question (L2: "Favours lean stock"). A learned policy that runs perishables lean could lose its rank at a modest pi_L.
  - What closes it: register a re-scoring item in 7.5 at P44's range end, and at P46 below 1. It needs no new runs. Or answer in writing why not.
- [minor] m1. **What a practitioner's heuristic would include, for T3.1 (my review at G3, noted now so attempt 0 is built for it).**
  - Age-aware withdrawal for FIFO perishables with case packs and positive lead times, as in Broekmeulen and van Donselaar (2009, above).
  - Per-SKU order-up-to levels chosen by simulation on train worlds within E, not only analytic ratios.
  - Censoring-aware demand estimates from the sold-out flags.
  - A markdown rule tied to stock age.
- [minor] m2. **"List is the static optimum" ignores inventory costs.**
  - Spoilage, holding and order fees raise the marginal cost of a sold unit, so for perishables the static optimum lies slightly above list.
  - By my arithmetic the gain is second order: about 0.3% at g = 0.45 with a 5% cost uplift. The protocol's claim (5.6) and env_spec 5.2's are right to first order. They should say "ignoring inventory costs".
- [minor] m3. **Delta.**
  - 7.6 invites me to revise delta = 0.05 before the freeze. I do not. Choosing it from D's size would need data we do not have, and choosing it after would be a fork.
  - Ask that the pilot and `tier1-v1` report D / J_oracle, so the paper can translate delta into per cent of store profit.
- [minor] m4. **The cosmetic gaps the package lists.**
  - Spec section 18 cites "v1.3, commit 9aec75c" where v1.3.1 is in force.
  - The spec's decision table omits D-0078.
  - Fix both at the freeze.

## Questions
1. (B1) What exactly is `pto` at attempt 0: the plan's objective, its horizon, how it handles demand uncertainty and censoring, and whether prices are in the plan? Will 4.1 and T3.2's text be amended before T1.9?
2. (M1) Does naive replace write-offs? If not, what is the written argument, and what does it do to D on perishable SKUs? The arithmetic on the assumed shelf-life and lead-time classes is enough.
3. (M2) Will T3.3a run only after the `sim-v1` freeze? If not, which pre-G2 decisions remain open when its results exist?
4. (M3) What quality evidence must the oracle show before it becomes the normaliser, and is PS cross-checked on exactly solvable instances in both price modes?
5. (M4) Will re-scoring at P44 > 0 and P46 < 1 be registered? If not, why not, given that it needs no runs?

## Verdict
revise. The spec reconciliation is clean, and my r6 pass stands. The bounds' arguments are sound as stated: hindsight is a pathwise upper bound because any arm's actions are feasible for it under common random numbers, and the oracle is honestly called a reference. Censoring parity holds for every arm at pi_L = 0. But this gate freezes the arm definitions, and one of the two classical arms behind the primary hypothesis is pre-registered in a form a replenishment practitioner would call a strawman: a certainty-equivalent plan in a lost-sales perishable store. The lab's own precedent shows the stochastic version is the one that beats RL. Fixing that after the freeze is an amendment. Fixing it now is a sentence in 4.1 and in T3.2. I will pass when B1 is fixed in the committed protocol and M1 to M4 are answered in writing with evidence.
