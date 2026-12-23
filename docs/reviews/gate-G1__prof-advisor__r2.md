<!-- gate:G1 | reviewer: prof-advisor | verdict: revise | 2026-12-23T05:00:34Z | S-0001 -->
## Evidence checked
- **State.** HEAD dfe28ad. `./h check`: 15/15 PASS.
  - `git diff --stat b011d10 HEAD` on the protocol and spec is empty, and so is `fa375d5 HEAD` on related_work.md. I reviewed exactly the committed documents.
  - PLAN.md is unchanged since 9aa4355.
- **Responses read:** docs/review_responses/G1-round1.md (index), G1-round1-related-work.md and G1-round1-protocol.md (all sections, including v1.4.1 and v1.4.2).
- **Package:** docs/review_packages/G1.md, the "Round 2" section and the corrected weakness 3.
- **Decisions:** D-0079, D-0080, D-0081, D-0084 and D-0092, the Decision and Why sections.
- **Protocol v1.4.2:**
  - sec. 1 (H2 prior, H4a/H4b);
  - 4.9 (`pto`) and 4.10 (class H*, formulas and θ table);
  - 7.6 (the no-"long-horizon" rule);
  - 8.6 (H4a sentences and summary);
  - 8.9 (bite check);
  - 13.2 (outcome sentences, including the split outcome and H4a under H2-fails).
- **related_work.md:** the RQ1 row, the gym-invmgmt bullets (lines 54-105) and the new subsection "Classical OR on the per-SKU problem" (lines 150-240, 18 rows).
- **Primary source re-checked by me:** arXiv 2605.11355v1, Table 2 and Table 5.
  - Table 2 confirms PPO-Transformer is listed only as Informed.
  - The suffix convention is as the scout states: plain name blind and -I informed for OR; plain name informed and -B blind for RL.
  - Table 5 blind/informed: (s,S) 61.1/71.1, DLP 49.2/58.4, Residual 58.0/73.2, SAC 59.7/39.9.
  - **The scout's correction to my r1 restatement is right.** I compared blind OR arms with an informed PPO. I withdraw that comparison. The matched-information reading now in the protocol and related_work is the correct one.

## Findings
- **B1 (r1) closed.**
  - The strand is searched and logged. Fadda et al. 2024 and Gioia et al. 2023 are read in full, and Chen-Pang-Pan 2014, Bernstein et al. 2016, Feng et al. 2020 and Li et al. 2009 are labelled abstract-only.
  - `heuristic` is now class H* (4.10), Fadda's best policy adapted to one price per day, with the formulas fixed as the class, ≤15 shared θ, and attempt-0 values fixed now. Joint pricing and ordering is no longer claimed as new.
  - prof-or still owes the check that 4.10 matches the literature. That check is theirs, not mine.
- **B2 (r1) closed.** The prior is restated, matched on information, in protocol sec. 1, related_work RQ1 and package weakness 3. StoreBench is moved to H5.
- **M1 to M4 (r1) closed:**
  - M1: H4a gives RQ3 a confirmatory two-sided slope claim independent of C2.1, with sentences in 8.6 and 13.2;
  - M2: "long-horizon" is dropped in 7.6, which names the evidence needed if Hari wants it;
  - M3: Q-020 is stated as Hari's freeze condition in sec. 14. It is open, and it is his;
  - M4: an oracle-only bite check runs on dev worlds in T3.3a, report-only, with a reasoned no-drop rule.
- [blocking] **My r1 questions 5, 6 and 7 are unanswered.**
  - G1-round1-protocol.md defers them to "the lead's package". The package's Round 2 section does not contain them, and the index G1-round1.md never routes them.
  - Q5 is the advisor's central question, asked first in memo seq 410 F and again in r1: write the contribution box for the worst plausible joint outcome. That outcome is a classical arm ahead, PS_dev <= 0.1, more than 50% assumed elasticities and H4b supported nowhere. Say how it differs from gym-invmgmt plus RetailBench, and whether RLJ is still the venue.
  - Q6: for each H2 outcome, which reader changes which decision.
  - Q7: RQ3's one-sentence contribution if Brandimarte and Gioia already runs a graded robustness test.
  - No document change is needed, only a written answer in a response file. H4a now gives Q5 something to stand on.
  - I will not pass a pre-registration whose team has not yet shown, in writing, that the likely paper can be written.
- [minor] related_work.md line 91 still calls `pto` "a certainty-equivalent rolling plan ... closest to blind DLP". Under D-0086 it is now stochastic, nearer blind MSSP.
- [minor] PLAN.md line 3 and CLAUDE.md still carry "Long-Horizon" in the working title, and PLAN sec. 4 still names the IQM as the score. Protocol 7.6 now forbids the first, and 7.2 contradicts the second. The title is Hari's (Q-021). The PLAN sec. 4 sentence is the lead's.
- [minor] **Process.** D-0080 says nothing changes between the passes and the signature, yet the package defers three known protocol wording items "before the freeze". Put them in the commit the board reviews in round 3, so that every pass names the commit Hari signs.
- [minor] felizardo2025 (abstract only) reports that item-level tuning beats one global setting, and H* tunes only shared multipliers. 4.10 states the limit, and per-SKU values are formula-set from observed fields, as PPO's shared per-SKU policy is. Keep that parity argument in the paper's baseline paragraph.

## Questions
1. (r1 Q5) What is the three-bullet contribution box for the worst plausible joint outcome? How does it differ from gym-invmgmt and RetailBench, and which venue does it go to?
2. (r1 Q6) For each H2 outcome (ahead, behind, split, not distinguished), name the reader and the decision that changes.
3. (r1 Q7) What does RQ3 contribute if Brandimarte and Gioia (Q-022) turns out to run a graded robustness test of base-stock rules?
4. Will the three wording items, the line-91 fix and the PLAN sec. 4 sentence be in the commit the board reviews in round 3?

## Verdict
revise. Every finding from round 1 is fixed in the documents, and fixed well. The heuristic is now the strongest simple class the per-SKU literature supports. The H2 prior reads gym-invmgmt correctly, which I re-checked against Tables 2 and 5. RQ3 keeps a confirmatory claim when H2 fails. One thing stands between this and a pass: the three questions on the story under each outcome, the question I exist to ask, were deferred to the lead's package and never answered. Answer Q5 to Q7 in writing, and put the deferred wording items in the reviewed commit. I expect to pass round 3 on that alone.
