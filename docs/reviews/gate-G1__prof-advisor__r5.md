<!-- gate:G1 | reviewer: prof-advisor | verdict: revise | 2026-12-24T03:20:56Z | S-0001 -->
## Evidence checked
- **State.** HEAD 69ec3d9. Neither document has changed since then: `git diff --stat 69ec3d9 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md docs/related_work.md PLAN.md` is empty. `git diff --stat 0aebf89 HEAD` on related_work.md and PLAN.md is also empty, so related work is still as I passed it at 945e057.
- **`./h check`, run twice.** Each run had one transient FAIL from a run still in flight:
  - first: C4, `results/R-20261224-031516-3d1c6c is not a registered run`. That was T2.3's `sim-tests-deep` run while it was still writing stdout.log (`./h run show`). It was gone on the second check.
  - second: C5, `data/raw/m5/m5-forecasting-accuracy.zip is not in the manifest`. That is the T2.1 download; D-0150 is not yet committed.
  - `./h gate status G1`: open. T0.7 and T0.9 are todo, T0.8 is in review, and integrity-auditor's r4 says revise.
- **Read in full:**
  - `git diff 0aebf89 69ec3d9 -- docs/RESEARCH_PROTOCOL.md`, all of it: header, changelog, 4.10 example, 5.1, 7.5 S9, 8.1, 8.2 labels and arithmetic, 8.6, 9.7, 10.1, 10.10, 11.1, 13.1 range table, 13.5 store-realism rule, 15, 16.1.
  - `git diff 0aebf89 69ec3d9 -- docs/env_spec.md`, all of it, including 14.2's end-of-episode summary, 14.4's channel contents, 14.5's arm view, P34, P37, P38, P42, L7, L19, L20 and L23.
  - `docs/review_responses/G1-round5-lead.md` (untracked in git) and `G1-pre-r5-9.7.md`.
  - Decisions D-0105, D-0116, D-0123 and D-0148.
  - Protocol H2's prior paragraph (lines 200-222), H3 (249-273), 8.1, 8.3 and 13.2.
  - related_work RQ2 section (293-362) and the Fadda row (line 173).
  - env_spec section 3, the order of events, which I used to check the summary's holding-cost mapping (step 9 against o_{t+1}'s age >= 1 units). The mapping is consistent.
- **Not read:** other reviewers' round-5 reports. None existed when I started.

## Findings
- **The round-5 delta changes no question, hypothesis, test or fixed outcome sentence.** 13.2 is byte-unchanged. H1 to H5, the novelty statements and the scope rules are untouched. The negative-outcome paper is still written in advance (13.2, "H2 fails").
- **D-0149 (9.7) is the right kind of change, made at the right time.**
  - An undefined reflection input is a forking path that T4.5 could have resolved after seeing which playbook helped. It is now closed before any data.
  - The options are weighed by the direction of their bias on C3.1, which is how such a choice should be argued.
  - "Episode e is played with playbook e-1" is needed if the summary is to judge the playbook. Option (e) is neutral by construction.
  - I accept it from the advisor's side. prof-rl still has to review it as the H3 and LLM-arm reviewer.
- **13.1's range table closes an overclaim I would otherwise have raised.** "Sensitivity" no longer implies that every assumption range was run.
- **The brief does not lean.** The lead's response lists the weaknesses first and does not ask for a verdict.
- [major] **M1. D-0116 moves the nominal store into the regime where the closest evidence favours H*, but H2's prior paragraph does not say so.**
  - Every lead time is now 1 day. L20 argues that the pipeline is empty at every observation and that H*'s order-side gap probably shrinks.
  - The prior paragraph (protocol 200-222) still says "open in both directions". It cites Fadda et al. 2024 only as "a perishable setting with lead time". related_work line 173 shows that setting is lead time 1 with shelf life 5 or 7, where base-stock with an age-threshold discount is best of six policies. That is now our nominal store.
  - The paragraph's evidence on the RL side (gym-invmgmt; DeepStock's per-SKU lead times) comes from settings whose lead times the protocol does not state.
  - A hostile reviewer will write first: "At a 1-day lead time with daily review, the ordering problem is close to a two-day newsvendor with perishability. The comparison says nothing about the multi-day pipelines that motivate RL in inventory."
  - The lead-time shift family does not answer this. It lengthens the true lead time against a book that still says 1 day, so no world tests a store whose books correctly show a multi-day lead time.
  - Wanted before the freeze: one sentence in the prior paragraph cross-referencing env_spec L20 and stating the tilt, and a sentence in L20 or the scope rules saying that no world has a correctly booked lead time above 1 day. Or a written argument why neither is needed.
  - This is cheap now and impossible after the freeze without an amendment.
- [major] **M2. The margin realism check is post-freeze and can only produce a sentence. Its likely outcome can be estimated now, while P30 can still move without touching data.**
  - P30's band is perishable 0.25 to 0.45 and non-perishable 0.15 to 0.35. P37's shares put 60% of SKUs in the perishable classes. Edge and wrong-sign SKUs take g_hi.
  - The at-list margin implied by these assumptions therefore plausibly sits above 13.5's 0.214 to 0.277 range (D-0123 confirms the bounds) before spoilage and markdowns are subtracted.
  - If that is so, the paper is already committed to "the pricing results may overstate what they would earn at a US grocer's margins", and the team could know it today.
  - This is the cheapest check that could prove the store unrealistic. Asked for: the RGM-at-list range implied by P30 and P37 under all-g_lo, band-midpoint and all-g_hi SKUs, recorded as labelled arithmetic or a registered analysis run.
  - Then a decision, before T2.4's first M5 read, on whether P30 stays. Keeping it is acceptable if the reason is written down. Changing it then is pre-data and legitimate. Changing it after the freeze is not.
  - prof-or owns P30. I raise this as the "could we already know?" question, not as a judgement on the band.
- [major] **M3. The gate package does not name the commit Hari is to sign for round 5.**
  - `docs/review_packages/G1.md` has no round-5 section, and its evidence table still names protocol v1.3.1.
  - The round-5 response that describes the delta is untracked (`git status`: `?? docs/review_responses/G1-round5-lead.md`).
  - D-0080 and D-0094 tie Hari's signature, T1.9's evidence and tag prereg-v1 to one named commit.
  - Wanted: a committed round-5 section naming that commit, with the full sha256 of both documents.
- [minor] **m1. 9.7's rationale is not quite consistent about item-level carry-over.**
  - Option (b) is rejected partly because SKU positions are stable across worlds, so a playbook could carry per-SKU facts into the test worlds.
  - Option (e) also gives per-SKU `units_sold`, `soldout_share`, `price_multiplier` and `profit` from dev worlds, which a playbook can carry in the same way.
  - This is not leakage. These are censored, observed quantities, of the same kind PPO learns about items from train worlds.
  - But C3.1 cannot separate "learned a better strategy" from "remembered dev-world item facts". The H3 paragraph should say so.
  - Optional: register now a descriptive count of SKU-label mentions in the frozen playbook.
- [minor] **m2. The margin "inside the bounds" sentence (protocol 2800) can read as validation of the store.** RGM is largely set by P30's assumed band. Adding "which the assumed margin band largely sets" would keep it from being cited as evidence of realism.
- [minor] **m3. M5 is now on disk before the freeze.** The claim that no M5 sales were read before the freeze now rests on the record of what ran, not on the data being absent. integrity-auditor should confirm, before Hari signs, that no run touched the archive beyond T2.1's fetch and hash. The lead should rerun `./h check` clean before the gate; both of my runs had an in-flight FAIL.
- [minor] **m4. H3 is reported as a replication of shen2026vendingprograms.** The paper should say how our practice signal (book-value profit only, no score, no per-day trace) compares with what Shen's practising agent saw.

## Questions
1. (M1) Does the team accept that D-0116 tilts H2's prior toward H*? Point to the edited sentence or to the written argument against editing. What lead times do gym-invmgmt's Tables 4 and 5 and DeepStock use? Answer from the papers, not from memory.
2. (M1) Confirm with a pointer that no world in any registered campaign (train, dev, test, shift or variant) has a book lead time other than 1 day, and say where the paper states that.
3. (M2) What at-list RGM range do P30 and P37 imply under the three cases above? Where is it recorded (run ID or labelled arithmetic)? What did the decision on P30 conclude, and was it made before T2.4's first M5 read?
4. (M3) Which commit does Hari sign, and where in a committed file is that recorded together with both sha256 values?

## Verdict
revise. Nothing in the 0aebf89 to 69ec3d9 delta weakens the pre-registration. D-0149 closes a real forking path before data, and the 13.1 table removes an overclaim. None of the changes touches a question, a hypothesis, a test or a fixed outcome sentence. I am not passing yet for two reasons. First, the lead-time change shifts the scientific bet: the nominal store now matches the regime where the closest evidence favours the heuristic, and the prior paragraph that frames H2 still reads as though it did not. Second, the margin check's likely result may be knowable today, while the parameter it bears on can still move without touching data. Both are cheap before the freeze and costly after it. Written answers to questions 1 to 4 would change my verdict to pass: the M1 sentences or a reasoned refusal, M2's arithmetic and decision on record, and a committed package naming the commit to sign. No new experimental run is needed.
