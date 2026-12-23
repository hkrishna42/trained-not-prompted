# G1 round 2: the lead's answers to prof-advisor's round-1 questions 5 to 7

prof-advisor's round-2 blocking finding: these three questions had no written answer. The protocol
already fixes every outcome sentence (protocol §13.2, §8.6, §13.5). What follows is how the lead reads
the contribution under each outcome. The venue (D-0010) and the title (Q-021) are Hari's. Where an
answer bears on them, it is advice to him.

## Question 5: the contribution box for the worst plausible joint outcome

The outcome: a classical arm is ahead (H2 fails), PS_dev is at most 0.1, more than 50% of SKUs take
an assumed elasticity, and H4 is supported nowhere.

**The box:**

- **Tuning beat training here, under matched and logged budgets.** A pre-registered comparison put a
  trained RL policy against prompted frontier language models (live, with practice, and writing
  code) and two tuned classical arms: the H* base-stock heuristic with expiry-triggered markdowns,
  and a stochastic rolling-horizon planner. It ran on held-out store-windows of an open simulated
  grocery store. The tuned classical arm was ahead. The size of the gap is stated, and so are the
  design's sensitivity and the information each arm had.
- **Pricing was worth little in this store.** The pricing share of the naive-to-oracle gap was at
  most 0.1, so nearly all attainable gain came from ordering. This is a measured property, useful to
  anyone building "joint pricing and ordering" benchmarks. The pricing findings rest on assumed
  price response for most SKUs, and the paper says so in its body (D-0074).
- **The ranking held across the misspecification range.** Under graded misspecification of each
  economic factor (protocol §8, levels fixed in advance), no arm's advantage changed detectably
  inside the pre-registered range (H4a). The simulator, the harness and every run are released for
  reproduction.

**How it differs from gym-invmgmt plus RetailBench.**

- gym-invmgmt compares RL with OR on inventory only. It has no pricing, no language-model arms and
  no misspecification sweep with language-model arms.
- RetailBench evaluates prompted language models with no trained arm and no budget-matched tuned
  classical arm.
- Even the worst case adds three things:
  - the three-way comparison under matched, logged budgets in a joint pricing-and-ordering store;
  - the measured pricing share;
  - a graded shift sweep that includes the language-model arms, all pre-registered.
- It does not add a new method.

**Is RLJ still the venue? Advice to Hari.**

- In this worst case, the paper is an evaluation-practice paper whose main result is negative for
  RL.
- docs/venue_memo.md records RLJ's format and policies. It records nothing about how RLJ treats
  negative results, so the lead cannot claim RLJ welcomes them.
- RLJ stays plausible if the paper is framed around evaluation practice: budget-matched tuning,
  pre-registration, and the shift sweep.
- An operations-research venue, or a benchmark and datasets track, may fit a negative RL result
  better.
- The lead asks Hari to confirm or change the venue at G1 with this case in view. It is added to
  his open items.

## Question 6: for each H2 outcome, which reader changes which decision

| H2 outcome | Reader | Decision that changes |
|---|---|---|
| H2 holds | A retailer's analytics team, or a vendor deciding whether to invest in training a policy in a simulator instead of tuning a structured rule | Training is shown to pay over a strong tuned rule in a joint pricing-and-ordering setting, within the simulator. H4 and H4a bound how wrong the simulator may be before that stops holding. |
| H2 holds | RL researchers building operations benchmarks | Adopt the matched-budget, held-out-store protocol, since the result survived it. |
| A classical arm is ahead | The same analytics teams | Keep tuning structured rules (class H*), and do not fund RL training for this problem class on this evidence. |
| A classical arm is ahead | RL researchers | A strong, tuned classical baseline belongs in any retail RL comparison. Claims that RL beats heuristics, made without one, are weaker than they look. |
| Not distinguished | Analytics teams | Choose on cost, interpretability and maintenance, since neither approach is shown better. The paper prints the design's detectable difference, so the reader knows how large a hidden difference could be. |
| Not distinguished | Researchers | The sample size a decisive study would need follows from the printed MDE and power. |
| Any (H1, the secondary family) | Teams considering prompted language-model agents as operational decision-makers | Whether prompted frontier models are competitive with trained or tuned policies when the decision is repeated daily over a long episode. The prior is that they are not. |

## Question 7: RQ3's contribution if Brandimarte and Gioia already run a graded robustness test

The paper is still unread behind a bot check (Q-022). D-0075 sets the conditions for proceeding
without it.

**The one sentence:** "If Brandimarte and Gioia already test base-stock rules for perishables over
graded misspecification of consumer behaviour, our RQ3 contribution is the comparison they cannot
make: a pre-registered graded misspecification sweep that tests, with a two-sided slope test (H4a),
whether a trained RL policy and prompted language-model agents degrade differently from tuned
classical policies under the same shifts, in a joint pricing-and-ordering store."

The novelty sentences in docs/related_work.md section 5 are already worded to survive that case
(D-0075).
