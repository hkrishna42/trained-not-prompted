# D-0297: T3.3: D-0286 superseded by D-0295's normaliser text, unchanged (the harness stores D-0295 as superseding D-0283 only)

- Date: 2026-12-25T23:05:43Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0286

## Context

D-0295 supersedes D-0283 and D-0286, but the harness stores one superseded id per record, so it holds D-0283 alone and D-0286 only in D-0295's text (prof-rl T3.3 r2, records). This record makes the supersession of D-0286 visible to the harness. It changes nothing: the normaliser, its disclosure and its wording are D-0295's. The scratch runs D-0295 names are reproduced by the cited runs from main (run 2 R-20261225-221202-532bb3 equals R-20261225-171002-a460da; naive_all R-20261225-214013-49bce9 equals R-20261225-171002-6de4db; tables R-20261225-225623-264319). Event 2527's correction applies to D-0295's Why, not to this text.

## Options considered

(a) supersede D-0286 with D-0295's normaliser text unchanged; (b) leave D-0286 superseded only in D-0295's text

## Decision

(a). D-0286 is superseded by the following text of D-0295, unchanged: The model-oracle stays the primary normaliser: protocol 5.4 reads only validity, and on the final planner the brute-force sections pass value for value as before (R-20261225-171002-a460da, scratch, a8ebced). The paper states, under the four conditions of event 2427 section 2: (i) the family is defined by event 2427, the lead's clarification and event 2497, lives in refdp.py, imports nothing from the heuristic arms, and does not follow later changes to protocol 4.10; (ii) no theta, attempt or arm score was read, now or later; (iii) the reference planner may play an ordering rule of the same kind as the heuristic at true parameters; the share of SKUs and of D where it plays is reported from the cited full_size and lead_time runs; (iv) it is judged by simulate against all other candidates, with no preference. The wording of the planner's quality, from branches on the final planner (R-20261225-171002-a460da: 16 small instances, the budget forced, every candidate valued exactly): where the age-aware family is chosen (6 cases) the plan is 3.4% to 15.6% of D* below the optimum (1.8% to 12.3% of V*); the restricted DP where chosen (6 cases) 0.2% to 3.7% of D* (0.6% to 4.4% of V*); age-blind plans on non-perishables (4 cases) 2.6% to 5.5% of D*; these are small instances and bound nothing at full size. The quality report's 4.2e-7 of D covers only the exact and restricted DP at L = 1. At full size the hindsight ceiling (bound minus oracle over D) caps the shortfall in expectation and is never an estimate of it.

## Why

A supersession the harness cannot see is lost to anyone who reads the decision index rather than D-0295's text. Restating D-0295's normaliser text unchanged keeps one source for the wording; nothing is decided anew.

## How we would know it was wrong

as D-0295; and this record if its text ever differs from D-0295's normaliser text
