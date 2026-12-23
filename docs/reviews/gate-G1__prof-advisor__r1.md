<!-- gate:G1 | reviewer: prof-advisor | verdict: revise | 2026-12-23T04:14:15Z | S-0001 -->
## Evidence checked
- Gate row (PLAN.md sec. 7) and `./h gate status`: G1 still needs five board verdicts plus T0.7, T0.8 and T0.9.
- `./h check`: 15/15 PASS. `git diff --stat 760aaf1 HEAD` on RESEARCH_PROTOCOL.md, env_spec.md, related_work.md and PLAN.md is empty, so I reviewed protocol v1.3.1 (last changed at 9aa4355) and the spec at 760aaf1, HEAD ea3eab0.
- docs/related_work.md, all 888 lines: verdicts, the closest-work table, sec. 5 and the search log, including rounds 2 and 6a.
- docs/RESEARCH_PROTOCOL.md: sec. 0-1 (H1-H5 and scope), 3.2-3.5, 4.1-4.8, 5.1-5.6, 6, 7.1-7.8, 8.1-8.10, 10.1-10.9, 11, 12, 13.1-13.5 and 14.
- docs/env_spec.md: the parameter table, `grep -cE` by source: ASSUMPTION 34, DATA 14, CITED 0. Also L1 (independent SKUs: no shared shelf, truck or budget), L21, L23 and L26, D-0035 and 5.2.
- docs/venue_memo.md sec. 0, 1.1, 1.3, 1.9 and 3.2.
- Decisions D-0071 to D-0076.
- Ledger seq 410 (my T1.7 memo), 427, 429, 431, 433 and Q-020, all read via jq.
- My own T1.2 reviews r1 and r2.
- **Primary sources, read by me:**
  - **arXiv 2605.11355v1 (gym-invmgmt), Table 4.** PPO-MLP 62, PPO-GNN 61, PPO-Transformer 75, SAC 40, Residual 73, **MSSP 66, MSSP-I 95, Newsvendor 56, Echelon base-stock 58**, LLM-Policy-C 60. The +- figures are cross-scenario SD.
  - gym-invmgmt Sec. 3.1 and 4.3: "MSSP-I uses the informed future demand mean path, while MSSP estimates future demand from the causal history". Informed agents receive "the current scenario's demand parameters". No tuning procedure is given for the heuristics.
  - **arXiv 2612.00913v1 Sec. 6.6:** ranges only (joint 0.604-0.670, engine 0.577-0.619, cadence 0.522-0.572), with no per-level table. This matches related_work.
  - Web search, abstract level only: Chen, Pang and Pan, Operations Research 62(2):284-300 (2014); Fadda, Gioia, Brandimarte and Maggioni, IFAC-PapersOnLine 58 (2024) 427-432, doi 10.1016/j.ifacol.2024.09.249.
- **The package** is neutral in tone. Its known weakness 3 repeats the gym-invmgmt misreading in B2 below. I judged from the sources.

## Findings
- [blocking] **B1. The novelty check omits the classical OR literature on the exact problem class the simulator decomposes into.**
  - Under D-0035 and L1, the store is 50 independent single-item problems. Each one is joint pricing and replenishment of a perishable item with a deterministic shelf life, lead times, lost sales and disposal.
  - That problem has a direct literature, and none of it appears in related_work, the protocol or the spec. grep finds no Federgruen, Simchi-Levi, Chen-Pang-Pan or Fadda.
    - Chen, Pang and Pan (OR 2014) treat fixed-lifetime perishables under joint pricing, with lost-sales penalty and disposal, and derive monotone structure of the optimal policy.
    - Fadda et al. (IFAC 2024) cover a perishable item with shelf life, lead time and stochastic demand. They choose order quantity, which age to discount and how deep. They report that base-stock with an age-based threshold discount works best. That is our `heuristic` arm's class, published inside the 2024+ window.
  - The round-2 Crossref queries were all about misspecification or RL, so this strand was never searched.
  - Consequences for G1:
    - (a) "joint pricing and ordering", our stated difference from DeepStock, ORPR and gym-invmgmt, is new only relative to RL papers, not relative to OR;
    - (b) protocol 4.1 freezes the heuristic's class now. If that class omits the inventory- or age-dependent discount that this literature finds best, H2 tests PPO against a heuristic that is weak by construction;
    - (c) RLJ desk-rejects for "missing essential related work" with a 6-month wait (venue_memo 1.3).
  - I passed T1.2 r2 without catching this. That was my miss.
  - What resolves it: a logged search of this strand with rows in related_work, and a written statement, checked by prof-or, that 4.1's heuristic class contains the structure that literature recommends. Any wording change to 4.1 goes in before T1.9.
- [blocking] **B2. The stated prior for H2 misreads the closest prior work's table.**
  - Protocol H2 "Prior", related_work RQ1 and sec. 5 item 3, and package weakness 3 all say that in gym-invmgmt "a tuned stochastic programme beats every learned policy".
  - The arm at 95 is MSSP-I. It is given the scenario's demand parameters, which makes it the analogue of our model-oracle, not of `heuristic` or `pto`.
  - The blind analogues of our classical arms score below PPO-Transformer's 75: MSSP 66, base-stock 58, newsvendor 56. The paper does not describe any of them as tuned.
  - StoreBench's "RL-trained model below the checklist" is a GRPO-fine-tuned 27B LLM. That is evidence for H5, not for a PPO policy network.
  - My r1 review and memo seq 410 repeated "MSSP-I 95 vs PPO 75" without this qualification, so the error is partly mine.
  - The design is unaffected, but frozen pre-registration text would carry a factual error about the closest work, and the H2-fails story leans on it.
  - What resolves it: correct the three documents. Restate the honest prior: blind OR trails PPO in gym-invmgmt; informed planning beats both; DRL beats incumbents in the field; well-structured single-item heuristics are often near-optimal (B1).
- [major] **M1. If H2 fails, RQ3 has no confirmatory claim.**
  - H4 requires C2.1 to support `ppo` with Δ̄ >= δ. Under the outcome our own sources call likely, all nine family-directions fall to R or U, and the first half of RQ3 ("how each arm's advantage changes") is descriptive only.
  - A direction-free test of the per-pair slope, independent of C2.1, would answer it either way.
  - Adopt it before T1.9, or write why the study accepts a descriptive RQ3 in that case. After the freeze, adding it would be a forking path.
- [major] **M2. "Long-horizon" and "store" are at risk of overclaiming.**
  - With independent SKUs, list prices statically optimal by construction (L21), and non-perishables at a critical ratio near 1 (L23), the planning horizon that matters is plausibly lead time plus shelf life, not 180 days.
  - Show evidence that it is longer, for example T3.3's oracle NS against lookahead on dev worlds. Otherwise drop "long-horizon" from the title and claims, and say "50 independent single-item problems" plainly.
- [major] **M3. Q-020 (M5 licence; PLAN calls this a startup's first step) is still open.**
  - Protocol sec. 14 shows that every fallback is a misfit for 180-day windows, so "no M5" means T2.1 is blocked or the study is redesigned.
  - Hari should answer Q-020 (1) and (3) before T1.9. Otherwise a frozen pre-registration may be void within days.
- [major] **M4. The pre-seal bite check (memo seq 410, A4) was not adopted.**
  - 8.9 checks bite only after `shift-v1` has run. A family that changes nothing still costs compute and still divides H4's α by 9.
  - Adopt an oracle-only check on dev worlds, or state in writing why not, given 10.1's ban on pilot-driven grid changes.
- [minor] related_work round 2 says Gioia et al. 2023 and Dehaybe et al. 2024 were read in full, but neither appears in any table or verdict.
- [minor] PLAN sec. 4 still says the score is "reported as IQM with bootstrap intervals", which is stale against protocol 7.2. PLAN sec. 1 and 3 say "calibrated to public sales data", although 34 of 48 parameters are assumptions and 0 are cited. Scope that to the demand model.
- [minor] The working title in PLAN and CLAUDE.md is directional and collides (venue_memo 3.2). That is Hari's call under Q-021; I repeat the memo's advice for an outcome-neutral title with "simulated".
- [minor] The spec still cites "v1.3 (9aec75c)" and its decision table lacks D-0078. Both are known and cosmetic; fix them before the freeze.

## Questions
1. (B1) Which papers in the classical joint pricing and inventory strand (perishables, lead time, lost sales) were found, with their structural results? Does 4.1's `heuristic` include an age- or inventory-threshold discount? If not, why is H2 not against a weak baseline?
2. (B2) What is the corrected one-paragraph prior for H2, with each number tied to the table row and to what that arm knows?
3. (M1) Under "a classical arm ahead", what confirmatory sentence does the paper print about RQ3?
4. (M2) What evidence shows the decisions here need more than about lead time plus shelf life of lookahead?
5. Write the three-bullet contribution box for the worst plausible joint outcome: classical arm ahead, PS_dev <= 0.1, more than 50% assumed elasticities, H4 supported nowhere. How does it differ from gym-invmgmt plus RetailBench, and is RLJ still the venue? (memo F asked this; I found no answer.)
6. For each H2 outcome, which reader changes which decision?
7. My T1.2 r2 question 2 asked for the one-sentence RQ3 contribution if Brandimarte and Gioia already runs a graded robustness test. Where is it?

## Verdict
revise. The protocol is careful, pre-registers outcomes honestly, and implements the T1.7 decisions as advised. But the gate condition "novelty checked" is not met. The search missed the OR literature on the exact per-SKU problem, including a 2024 paper whose best policy is our heuristic's class. That bears directly on whether H2 is a fair test, and it must be settled before 4.1 is frozen. The stated prior for H2 rests on a misreading of gym-invmgmt's Table 4, which I helped propagate. Fix B1 and B2 in the documents, and answer M1 to M4 and the questions in writing before T1.9. Then I expect to pass this.
