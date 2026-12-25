<!-- task:T1.11 | reviewer: prof-rl | verdict: pass | 2026-12-25T20:19:24Z | S-0445 -->
## Evidence checked
Scope: round 4, B2 as it stands on main at f14dfd8, and the lines it changes in A2.2, B3.1, B3.2 and 8.6 (D6.2). My passes of rounds 2 and 3 on the other items are not reopened. Code marks are left out of the wordings below.

Read:
- The package; the author's answers to round 3 (docs/review_responses/T1.11-round1.md); B2 whole.
- The whole diff between the amended protocol of round 3 and of round 4 (scratch copy t111-amended-r4/r3-to-r4.diff). env_spec has no change between the two.
- In the amended protocol: 4.2, 4.3 (budget, flatness, pilot), 4.5, 4.6, 5.4, 7.1, 7.6, 8.4, 8.7, 9.5, 9.8, 10.1 to 10.9, 12, 13.2, 13.4 and the first rules of 13.5.
- Events 2530, 2531, 2535, 2541 to 2546; D-0296; the round 3 reports of prof-or and prof-stats. I opened no other round 4 report.
- tools/harness.py on main, the staleness line of check C4.

Run, read-only:
- ./h check: every line PASS. ./h run list --kind official: empty. docs/protocol.md and docs/env_spec.md on main equal be73a69 (git diff --stat, empty).
- git diff --stat e6dba95 main on experiments/refdp.py, experiments/refmip.py, src and tests: empty. The planner that B2 describes is the one I compared it with in round 3.
- Event texts against the draft, by reading: events 2543 and 2545 stand in B2.1 with no change of sense that I can find. Event 2541's two wordings and event 2542's two are in.
- B2's new figures, by jq on scratch runs with constructed instances. R-20261225-171002-6de4db: base-stock on 1 SKU at +4 and 4 at +6 on each of the four seeds, all with S = 0; age-blind on 12, 24 and 20 non-perishable SKU-mornings over the four seeds at +2, +4 and +6. R-20261225-171002-a460da: 6, 6 and 4 cases, largest gaps 15.6%, 3.7% and 5.5% of D*, largest departure 0.736 standard errors. All agree with B2.

Not checked: I ran no test, no simulation and not the draft's quote script. I read no output of T3.3's cited runs. I did not recheck the four gains quoted from R-20261225-142207-2c6ac7, nor the lower ends of the three ranges.

## Findings
My round 3 findings, one by one. All are settled:
- The rule after a validity failure (it held up B2 in round 3): settled. Which runs are made again, which decisions are worked out again, when an arm keeps its attempts, and what holds once an official run exists each have one reading. The text goes further than mine by naming the noise terms, the early stops, the arm trained on a score, and which version is the result.
- Repair or fallback, and when: settled. Time is decided once, by 8.7's projection, before a compared arm has a dev score. The other failures can lead to the fallback only before the first official run.
- The abstract's sentences: settled in the three places I named. One place that I missed is the fourth minor below.
- The three small ones (H4 curves, exact against estimated value, base-stock): settled. Prof-or's words on the second and third say more than mine did.

Can I put my name to event 2535's result, as replaced by 2543 and 2545? Yes. I had proposed that the other arms' official runs stay. Making them again is safe for arms that call no model, because the records must come back identical. For arms that call a model it costs a second draw. The text fixes in advance which draw counts and prints both, so nobody chooses after seeing them. What I needed most is kept: no frozen arm is tuned again once test results exist.

Side by side, 4.5, 5.4, 10.1, 10.6, 10.8, 11.1 and 15 do not contradict each other. The fallback decision cannot move a threshold. An arm not yet frozen when the fault is found falls under 10.6, as it should.

What remains is minor. None holds up the item. All five can be placed at the merge, before Hari reads the text; words that differ in sense from these should come back to me.

- [minor] B2.1, "Tuning": the list after the colon can be read as closed, and it leaves out two decisions that read dev scores: 9.5's guard, which decides whether the kept prompt or attempt 0 is frozen, and 4.6's choice of the stretch tier's configuration. Words: "the keep rules (4.2, 9.5), 9.5's guard against a degraded prompt, the early stops (4.2), the flatness rule (4.3) and 4.6's choice of a configuration, each with its noise terms where it has them."
- [minor] B2.1, "Once an official run ... exists": B2 tells Hari that an untuned heuristic favours our own claim and that "the paper says so beside every comparison with that arm". The fixed sentence says only that the arm may be weaker. It does not say whom that helps. Add after the fixed sentence: "Beside a comparison of ppo with such an arm, it adds: 'That would favour the trained policies.'"
- [minor] B2.1, "Official runs of the other arms": a hosted model can be withdrawn, or the cap reached, before the second draw is complete. The first scores are then known, and the text does not say in so many words that they may not fill the holes. Add after "are printed beside them": "An episode that cannot be made again is missing (7.1); the earlier score never stands in for it."
- [minor] 13.2, the sentence for H1. When H2 is not distinguished, the first sentence names no gap, so "closed more of the gap than each prompted language model" points at nothing. I should have seen this in round 3. Add under "The second sentence, for H1": "Where the sentence before it does not name the gap, 'the gap' reads 'the gap between a naive rule and a reference planner that knows the true demand and cost parameters'."
- [minor] 7.1, "After a simulator bug (10.6)": the analysis code of T3.7a is written from this bullet, and its other stops treat a second completed episode without a note as a second look. A repaired reference arm is not a simulator bug by name. Words: "After a simulator bug or a fault in a reference arm (10.6, 4.5)". B2's table says that 7.1 needs no change; this is the one change it does need.

A2.2, B3.1, B3.2 and D6.2: accept as written. The two sentences in A2.2 are mine. B3.1 now has the order I asked for. B3.2 holds back the count that would have been a tuning hint. D6.2 no longer gives the shift as the cause of a share that level 0 has too.

## Questions
None that holds up the item.

## Verdict
pass, for B2 and for the lines it changes in A2.2, B3.1, B3.2 and 8.6. The finding that held up B2 in round 3 and both majors are settled in the text itself and not only in the answers. The rule for a faulty yardstick is long, but it is fixed before any score exists, it leaves no choice to someone who has seen results, and it states its cost to the classical arms. The five minors close small gaps in wording. The pass covers the planner of D-0295 as described. It does not pass T3.3: if T3.3's round 2 or its cited runs change the planner or anything B2 states, B2 comes back to me. Nothing enters the documents before Hari has signed G1 and approved B2.
