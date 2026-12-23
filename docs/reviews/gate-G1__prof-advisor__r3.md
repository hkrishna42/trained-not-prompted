<!-- gate:G1 | reviewer: prof-advisor | verdict: pass | 2026-12-23T05:20:58Z | S-0001 -->
## Evidence checked
- **State.** HEAD b0615fe; `./h check` shows 15/15 PASS.
  - The last commits to touch each document match the package: protocol 2d8b7f2 (v1.5.1), env spec 9d48d23, related work 945e057.
  - `git diff --stat 2d8b7f2 HEAD` on protocol, spec, related work and PLAN.md is empty.
  - **This pass is for those commits.**
- **docs/review_responses/G1-round2-lead.md** (my Q5 to Q7), read in full.
- **docs/review_responses/G1-round2-protocol.md** (all sections, including v1.5.1), read in full.
- **Package:** docs/review_packages/G1.md, "Round 3" section.
- **PLAN.md:** `git diff 9aa4355 HEAD`. The working-title note now says the title collides and that "long-horizon" is not claimed. The score sentence now says the IQM and bootstrap are descriptive and protocol 7.2 decides.
- **related_work.md line 91:** `pto` is now the stochastic planner, closest to blind MSSP. My r2 minor is fixed.
- **Protocol v1.5.1 spot checks:**
  - the round-1 fixes are intact: H2 prior "open in both directions" (line 132), H4a (line 214), "No novelty claim" for H* (line 907), and the no-"long-horizon" rule (line 1426);
  - H* v2 in 4.10, including the new fourth limit "No static per-SKU price learning" (lines 1009-1011);
  - the 11.2 rival-explanations table;
  - the three wording items, against the table in G1-round2-protocol.md.

## Findings
- **r2 blocking (Q5 to Q7 unanswered): closed.** G1-round2-lead.md answers all three in writing.
  - **Q5:** a three-bullet contribution box for the worst joint outcome, how it differs from gym-invmgmt and RetailBench, and an honest venue answer. The memo does not pretend to know RLJ's stance on negative results, and it puts the venue back to Hari with this case in view.
  - **Q6:** a reader-and-decision table for every H2 outcome.
  - **Q7:** a one-sentence RQ3 contribution that survives Brandimarte and Gioia.
  - These answers show the team can write the paper in which the tuned heuristic wins.
- **r2 minors: closed.** related_work line 91 is fixed. The PLAN sec. 4 score sentence is fixed. The three wording items are in the reviewed commit. The felizardo parity argument is in 4.10.
- [minor] **The Q5 box's third bullet is overworded.** "The ranking held across the misspecification range" claims more than a non-rejected slope test shows, and it contradicts protocol 7.6 and 8.6. The paper must use 8.6's fixed sentence: "did not change by an amount the design could establish". This is advice text, not frozen text, so no edit is needed now. The paper-writer and the T7 reviewers should hold to 8.6.
- [minor] **The Q5 box says the worst case still includes "a graded shift sweep that includes the language-model arms".** The prompted-model transfer set is the first item cut (10.9, step 2). What survives every cut is `pac-A` on the full grid. Under the cut, the paper should say "the policy-as-code arm".
- [minor] **If H2 holds, H*'s fourth limit (no static per-SKU price learning) is the rival a hostile reviewer will write first.** The pre-registered S10 split already isolates it: edge SKUs have r = 1, so list is their static optimum and the limit costs H* nothing there. The paper's rival-explanations paragraph should cite the edge-subset result for this. No protocol edit is needed. Whether the limit is acceptable for H2's comparator is prof-or's judgement, not mine.
- [minor] Three lines still cite D-0096, where D-0097 is the decision in force but keeps D-0096's content: spec 5.2 line 525, and protocol 4.10 line 977 and 16.5 line 2696. This is known, the content is accurate, and I accept leaving them.
- **Not mine to clear, recorded for Hari's signature:**
  - Q-020: M5 for a project PLAN calls a startup's first step;
  - Q-021 (the title);
  - the venue in light of Q5;
  - acceptance of D-0079 and D-0072;
  - T0.7, T0.8 and T0.9.

  My r1 M3 (Q-020) is closed as a stated freeze condition, not as an answer.

## Questions
None outstanding for this gate. For T7, I will ask how each sentence about S10's edge subset and the H4a outcomes is worded against 8.6.

## Verdict
pass. Every finding from rounds 1 and 2 is closed in the committed documents, or answered in writing with evidence.
- The heuristic is now the strongest simple class the per-SKU OR literature supports, and the paper claims no novelty for it.
- The H2 prior reads gym-invmgmt matched on information. I checked that against Tables 2, 4 and 5.
- RQ3 keeps a confirmatory claim when H2 fails.
- "Long-horizon" is gone from the claims.
- The team has written the contribution and the reader's decision for each outcome, including the one where tuning wins.

The question is clear. What is new is stated narrowly enough to survive the closest prior work, every hypothesis could come out either way, and the scope stays inside the simulator. I would put my name to this pre-registration at protocol 2d8b7f2, spec 9d48d23 and related work 945e057. What remains is Hari's to decide before he signs.
