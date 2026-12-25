<!-- task:T1.11 | reviewer: prof-rl | verdict: revise | 2026-12-25T19:53:30Z | S-0445 -->
## Evidence checked
**Scope.** Round 3: items B2, D5 and D6 only. My round 2 pass on the other items stands.

**Read, on main:** the round 3 package; the draft's B2, D5, D6, its top, the item table and the merge rules; the diff of the draft since 674e5cb, its changed lines at the top of the file and in the item table; D-0288 and D-0295; events 2427, 2428, 2432, 2497 and 2527.

**Read, in the scratch copy of the amended protocol** (`t111-amended-r3/protocol.md`): 4.2, 4.3 around the S8 check and the clip share, 4.5, 5.4 to 5.6, 7.6, 8.4 (what is printed), 8.9, 10.1 (the pilot), 10.5 to 10.8, 13.2, 13.4 and 13.5 (the first two rules). I searched the whole copy for "optimal", "optimum", "headroom", "above 1", "naive-to-oracle", "oracle gap", "10.6", "stale", "excess" and "dev share".

**Read, code:** `experiments/refdp.py`: `plan`, `age_blind`, `AgeAware`, `age_aware_candidates`, `Choice`, `simulate`, `choose`, `Oracle`. `git diff --stat 27f1a60 main` on `refdp.py`, `refmip.py` and `experiments/arms` is empty, so I read main's planner.

**Counts, by `grep`:** the G1 reports of rounds 5 to 11 are 35 files with 151 lines marked minor, as D5 says. My own reports hold 21 of them.

As the package asks, I ran no test, no registered run and nothing heavy. Statements about code come from reading. The package does not hint at a verdict, and I looked for no other round 3 report.

## Findings

- [blocking] **B2.1, the last paragraph: the rule for a validity failure contradicts itself, and can lead to retuning after test results exist.** It says that only the planner's runs are made again, and then that "10.6's rule on tuning attempts applies as it stands". Under 10.6 those attempts are stale and "every affected arm's loop restarts with its full budget".
  - Every tuned arm is affected. The keep rule reads NS on dev (4.2), and so does the flatness rule that can double `E` (4.3). Both use `J_oracle`.
  - A restarted loop can end in another frozen arm, whose official runs would then have to be made again. That is not "only the runs that used the planner".
  - If the fault is found after the campaign, and "an arm beats the hindsight bound" is likely to be found exactly then, the arms would be retuned by people who can have seen test results. 10.6's escape, "unless a decision reviewed by prof-rl says otherwise", would be used with scores on file.
  - The remedy is cheap. The attempts' profits are filed, so the decisions can be worked out again without playing anything.

  **Change:** replace the paragraph "A validity failure is handled ... changes nothing else in the planner." by:

  "A validity failure is handled under 10.6. Where the fault lies in a reference planner and not in the simulator, three things differ:
  - only the runs of the reference arms that the fault touches are made again, since no other arm's episode reads them. Every score that read them is recomputed from the filed profits;
  - every decision that read a dev score (the keep rules of 4.2 and 9.5, the flatness rule of 4.3) is worked out again from the filed runs. An arm whose decisions all come out the same keeps its attempts. For any other arm 10.6's rule on tuning attempts applies, unless the next point does;
  - once any official run on test or shift worlds exists, no loop of an arm already frozen restarts and no frozen arm changes. The paper lists the decisions that would have come out differently.

  The repair removes the fault and changes nothing else in the planner."

- [major] **B2.1, the last trigger, against 5.4.** "The planner cannot run on the calibrated worlds in the campaign's time" is listed as a failure to repair. 5.4 already answers that case in another way: a model-oracle that does not run on full-size worlds is replaced by the hindsight bound. So two outcomes are open, a changed planner or another normaliser, and nothing says which. A repair by a smaller work budget would also change the plans, against "changes nothing else". **Change:** after the list of triggers add: "For the last of these, the planner may be made faster only in ways that leave every plan the same. If that is not enough, 5.4's fallback applies, by a decision made before any compared arm plays a dev world; found later, the choice is an amendment (12)."

- [major] **NS = 1 is not carried to the abstract.** B2 gives the new meaning where NS is introduced. But 13.2's fixed abstract sentences for "H2 holds" and "a classical arm is ahead" say "closed more of the naive-to-oracle gap", and 13.5's pricing sentence says "the naive-to-oracle gap that the reference planner realised". A reader of the abstract alone will take "oracle" for the optimum. 4.5 itself says that the paper calls it "the reference planner". **Change:** in the two sentences of 13.2 replace "naive-to-oracle gap" by "gap between a naive rule and a reference planner that knows the true demand and cost parameters"; in 13.5's by "gap between the naive rule and the reference planner on development worlds", dropping "that the reference planner realised on development worlds". The sentences that 5.4 prints beside the definition can keep "naive-to-oracle gap".

- [minor] **H4's curves need the sentence that 8.9 has.** B2.7 says for the bite check that a shift can change the kind of plan, and so move the oracle for a reason that is the planner's. The same holds for `D_j` on H4's own scale. The claims are guarded by the nominal scale (A1) and by S5, but a reader of the curve is not told. After A2.2's line "5.4's figures on what `D` is made of" add: "Where the shares by kind of plan change along the levels, part of a change in `D` can be the planner's and not the shift's. The paper says so beside the curve on the level's own scale".

- [minor] **B2.1, "a candidate is valued above the exact optimum".** The planner's own value is a mean over 200 simulated paths, so for a nearly optimal plan it will often lie above the optimum by chance. D-0295 means the exact valuation (`negative_gaps` in the branches section). Say: "a candidate's exact expected profit comes out above the exact optimum".

- [minor] **B2.1, a second rule of the heuristic's kind.** `base-stock` is an order-up-to rule too, and for non-perishables at longer lead times it is close to what H* does. It cannot occur at a lead time of 1 day, so the sentence about the test pairs is right. At the lead-time levels its share matters for the same reason. Add to the third condition: "At the lead-time levels it names `base-stock`, also an order-up-to rule, beside it".

**What I looked for and found in order**
- The description of the plans agrees with `choose` and `AgeAware`: one set of demand paths for all candidates, chosen by mean profit, fixed seed; perishables only; no markdown under list prices; `refdp.py` imports nothing from the heuristic arm.
- The direction of the 0.9 trigger is right in B2 and in event 2527. The item says first which statements become easier for us.
- B2.5, B2.6, B2.7, B2.8 and B2.12 are right and needed. B2.12 matters most: a small gap to a planner that plays the heuristic's kind of rule says little about what a better kind of policy could earn.
- The shares can be made from `reference_report` and `profit_by_sku` as D4.3 defines them. The method's name gives the kind, and `report` lists the plans of day 0.

**D5: accept.** The counts agree with the files. D5.1 is the wording I asked for. D5.2 says what 10.6 says. The points of mine that it lists as not taken, or as already in the text, are described rightly as far as I checked them.

**D6: accept.** The design does not establish the direction or the cause. Tuning selected on NS, so a claim about clipping on dev would be an inference nobody has tested. I found no other sentence in the amended protocol that still claims either.

**Answers to the package's question for prof-rl**
1. *Does B2 carry the meaning of NS = 1 to every place?* To scores, triggers and 8.9, yes. Two places are missing: the abstract sentences of 13.2 and 13.5 (major), and H4's curve (minor).
2. *Is repeating only the planner's runs sound?* For the official episodes, yes. No arm's episode reads the planner, so playing them again would add nothing, and for the arms that call a model it would be a second draw. For tuning it is not enough as written, because the dev scores that chose the arms did read it. The blocking finding gives the rule.

## Questions
1. Does the author accept the replacement paragraph in B2.1? If not, what happens to an arm that is already frozen and scored on test worlds when the planner is repaired?
2. When the planner cannot run in time, which holds: a repair, or 5.4's fallback?

## Verdict
revise, for B2 only. D5 and D6 pass as they stand. B2 describes the planner correctly and is open about what it makes easier for us. But its rule for a validity failure contradicts itself in the case it exists for, and as written it could send frozen arms back to tuning after test results are known. The replacement text above settles that. With it, and with the two major points answered, I expect to pass B2 without a new experiment.

A pass on B2 would cover the text only. T3.3's planner has not passed its round 2, and I draw no conclusion about it here.

**Not checked:** the figures B2 quotes from scratch runs (R-20261225-142207-2c6ac7, R-20261225-171002-a460da, R-20261225-171002-6de4db), which I did not open; any full-size or lead-time figure of the final planner; the draft's script; D5's table of 71 points against the text, beyond the count and a look at my own; whether every step of the planner behaves as its code reads.
