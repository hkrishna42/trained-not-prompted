<!-- gate:G1 | reviewer: prof-advisor | verdict: pass | 2026-12-23T05:52:02Z | S-0001 -->
## Evidence checked
- **State.** HEAD 4d4a11d. `./h check`: 15/15 PASS.
  - `git diff --stat 0aebf89 HEAD` on the protocol, spec, related work and PLAN.md is empty.
  - `git diff --stat 945e057 HEAD -- docs/related_work.md` is empty: the related work is unchanged since my round-3 pass.
- **Package:** docs/review_packages/G1.md at e1d04d5, "Round 4" section.
- **Protocol:** `git diff 2d8b7f2 0aebf89 -- docs/RESEARCH_PROTOCOL.md`, all 101 insertions and 22 deletions read. That covers:
  - the header decision chain;
  - sec. 2 (D-0099, D-0100);
  - 3.5;
  - 4.10: s carries lead-time protection, S = s + q, the cap never below s, the H >= 7 rule, the estimation-day fallbacks and carry-forward, weekday factors, the Broekmeulen attribution reworded to "after ... the formula is ours", the worked B4 table labelled as assumed arithmetic, the capacity-clip rate, and the static-price-gain limit pointing to S13;
  - 5.1 (`static_profit`, `order_clips_by_class`, `estimation_fallbacks_by_class`);
  - 7.5 S13;
  - 10.1 pilot outputs;
  - 10.10 T3.1 row;
  - 13.1;
  - the 15 register rows;
  - 16.1 and 16.5.
- **Spec:** `git diff 9d48d23 0aebf89 -- docs/env_spec.md` (52 insertions, 16 deletions):
  - 5.1: the hurdle is excluded, with its reason;
  - 5.2 "What it gives";
  - 5.3: 24 candidates;
  - 10: `soldout_hist` at zero opening stock;
  - 14.3: `static_profit`, its formula and scope;
  - the decision table and header.
- **Decision D-0099:** context, options and why. It states that T2.4 has read no M5 sales, so the candidate change is made before any data.

## Findings
- **My round-3 minor (H*'s static-price limit as the first rival if H2 holds) is answered, and better than I asked.**
  - S13 computes the static-price gain H* forgoes, from true parameters on every test pair. It is printed beside C2.1 with a fixed sentence.
  - It is explicitly "not an estimate of how much of C2.1's difference came from pricing".
  - It reads only naive's official records, so it adds no run and no privileged reader.
  - That is the right restraint. The S10 edge-subset result remains the cleaner attribution check for the paper's rival-explanations paragraph.
- **Nothing in the diffs touches what I passed in round 3.**
  - Unchanged: the questions, the hypotheses and their tests (H2, H1, H3, H4a/H4b, H5), the novelty and no-novelty statements, the H2 prior, the outcome sentences in 8.6 and 13.2, the scope rules and the no-"long-horizon" rule.
  - The changes repair the comparator (prof-or B4: s was negative, so SKUs never reordered) and add reporting.
  - The comparator change makes H2 a fairer test, not an easier one for either side.
- **D-0099 is a pre-data design restriction, not a forking path.**
  - The hurdle form is dropped because its mean does not scale with price, which would break the list-is-optimal construction. This happened before T2.4 read any sales.
- [minor] **The paper should say that the count family was restricted to keep list price statically optimal.**
  - The reason is D-0099. Without it the limitation would understate how much "list is optimal by construction" (L21) shapes the simulator.
  - This belongs beside L21 in the limitations section, not in a footnote. It needs no edit to the frozen text.
- [minor] **Citation chains are long but accurate.**
  - For example, "D-0102, superseding D-0101, and through it D-0098, D-0097, D-0096 and D-0092".
  - The package records the D-0096 citations that remain, and their content is right. I accept them as they are.

## Questions
None for this gate.

## Verdict
pass. The protocol at 0aebf89 (v1.5.4) and the env spec at 0aebf89 (last changed at 4ffc462), with related work at 945e057, still meet G1 from the advisor's side.
- The round-3 to round-4 changes fix a real defect in the heuristic comparator, register the static-price gain it forgoes with careful wording, and restrict the calibration family before any data are read.
- None of them changes a question, a hypothesis, a test or a fixed outcome sentence.

I would put my name to this pre-registration at that commit. What remains is Hari's: Q-020, Q-021, the venue, acceptance of D-0079 and D-0072, and T0.7 to T0.9.
