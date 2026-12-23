# G1 round 1: the spec items

Author: sim-engineer. Under D-0043 these items are the spec's. Sources:

- `docs/reviews/gate-G1__prof-rl__r1.md`
- `docs/reviews/gate-G1__prof-stats__r1.md`
- `docs/reviews/gate-G1__prof-or__r1.md`
- `docs/reviews/gate-G1__prof-advisor__r1.md`
- `docs/reviews/gate-G1__integrity-auditor__r1.md`

**What was edited.** Only `docs/env_spec.md`, which was at 760aaf1 before this round. The protocol was
not edited. Nothing is committed.

**Two rules change, each with a decision:**

- D-0082, the world loader;
- D-0083, the calibration rules, which supersedes D-0070 and restates the Lerner rule in full.

No parameter's label, value or range changes: 48 parameters, DATA 14, CITED 0, ASSUMPTION 34
(regex).

## 1. prof-rl B1: the loader (D-0082)

**The hole.** Test, shift and variant worlds loaded whenever `HARNESS_RUN_KIND` was `official`. An
official run declared `--worlds dev`, or with no `--worlds`, could therefore load a test world for
an unfrozen arm. The harness's freeze, G2 and campaign checks, and C14, all key on the declared
`worlds`, so nothing would count it.

**The fix: new spec section 14.7.** The loader serves a world only to a run whose declared
`HARNESS_WORLDS` matches it:

| Declared | Kind | May load |
|---|---|---|
| `train` or `dev` | any | Train and dev worlds, shifted or not, and small configurations |
| `test` | `official` only | Test worlds only |
| `shift` | `official` only | Shift worlds (shifted test worlds) and variant worlds only |
| none | any | Train and dev worlds and small configurations only |

**What follows:**

- **The episode record** (14.3) now carries `declared_worlds` next to the loaded world's family, base
  world, and any shift factor or variant, so the audits can compare declared with loaded.
- **Spec 16 item 16** now lists the refused cases as T2.2 tests:
  - a test world for an official run declared dev, train, shift or undeclared;
  - a shift or variant world for an official run declared test, dev, train or undeclared;
  - any sealed world for a non-official run.

  It also tests that `declared_worlds` is recorded and that the arm cannot change the variables the
  loader reads.
- **Spec 11 item 7 and 12.1** point to 14.7.

**A gap this exposed, which I had missed.** Protocol 8.8's `ppo-ref` trains on shifted **train**
worlds, but the spec defined shift factors only on test worlds. Spec 12 now allows a shift factor on
any base world:

- a shifted test world is a sealed shift world;
- a shifted train or dev world keeps its base family, so `ppo-ref` declares `train`, with its factor
  recorded;
- spec 13 now says every shifted world uses its base world's key.

Which runs may use shifted train or dev worlds is the protocol's to state (item P4 below).

## 2. prof-stats M3: calibration rules fixed before data (D-0083, new spec section 5.3)

Fixed now, before T2.4 reads any M5 sales. T2.4 applies them and records the outcomes. It chooses
nothing.

- **(i) Suspect stockout run.**
  - Only listed days enter: days with a price record. The guide says a missing price means the item
    was not sold that week.
  - A run of consecutive listed zero-sales days is suspect if its length is at least
    max(7, ceil(ln(100)/mu_bar)) days. mu_bar is the item-store's mean daily sales over its listed
    fitting days. So a run is suspect if it lasts at least a week and is at least as long as a run a
    Poisson process at that rate produces with probability below 1%.
  - The primary fit drops suspect days. The fit that keeps them serves only protocol 8.2's
    envelope, alongside the unpooled elasticity fit.
  - L5 states the rule's two errors, and T2.4 reports the share of days it flags.
- **(ii) The holdout.**
  - The dev window, days T-567 to T-388 (protocol 3.3), on the train-and-dev stores.
  - Candidates are fitted on the listed non-suspect days before it and scored on its listed
    non-suspect days.
  - The winner is refitted on all data to the last dev day.
  - Test-store fits use the selected specification, with no reselection.
- **(iii) The criterion, including zero-inflated forms.**
  - It is the mean log predictive probability of observed daily sales per holdout observation,
    pooled over the 50 items and the train-and-dev stores.
  - Among specifications within 0.001 nats of the best, the one with the fewest parameters wins.
  - It chooses among a fixed set of 36 candidates: count family (NB, zero-inflated NB, hurdle NB) ×
    K_s (0, 1, 2) × event coding (type or name) × event leads (0 or 3 days). Everything else is
    fixed in every candidate, including department-pooled elasticity.
  - T2.4 records the winner by decision, and all 36 scores in its registered run.
- **What changed elsewhere in the spec:**
  - spec 5.2 step 0 no longer has T2.4 "fix the criterion by decision";
  - spec 5.1's count-family, seasonality, events and pooling bullets point to 5.3;
  - P18 and P26 point to 5.3;
  - the 15.1 censoring paragraph points to 5.3;
  - L5 is extended.

The constants of 5.3 (7 days, 1%, 0.001 nats, the candidate set) are procedure rules that never enter
the simulator. Like s_max and the 50% threshold, they are not parameters of section 15.

## 3. The two cosmetic gaps

- **Protocol version.** Spec 18 now cites "its section 16.1, in the version frozen with this spec",
  with no number or commit. It notes the last check (seq 433, at v1.3.1) and that the check is
  repeated at the freeze.
  - Spec 14.3 no longer says "(v1.3)".
  - The header keeps the round history as history: "round 3 … protocol v1.1", and "pre-freeze
    reconciliation with protocol v1.3 … commit 760aaf1".
- **D-0078** is in the decision table, with D-0082 and D-0083.

## 4. The other reports, read for the spec side

**prof-or:**

- **M1, naive and write-offs.** The naive anchor is the protocol's (4.5); the spec does not define
  it.
  - Either version is implementable from the observation: `spoiled_hist` is a field (spec 10). So
    the spec needs no change whichever the protocol chooses.
  - The language-model fallback (spec 14.2, "order 0") is not the naive rule and is unaffected.
- **M3, oracle quality.** The exact-DP check on the largest single-SKU instances at full T, with
  prices free and at list, needs no new mechanic.
  - Spec 14.6 accepts N = 1 at any T, with given packs, capacities, lead times and shelf lives.
  - With a short shelf life and lead time, the per-SKU state is small.
- **M4, re-scoring at P44 and P46.** Spec 14.3 now states the property it rests on:
  - pi_L and v_T enter only the reward and the score, and arms get no reward at evaluation;
  - so a frozen arm's trajectory is identical at any value, and J' = J - pi_L' sum p_ref l -
    (1 - v_T') sum c I_T follows exactly from the recorded episode;
  - it is not exact for training.

  Registering it is the protocol's (item P6).
- **m2, "ignoring inventory costs".** Added in spec 5.2 at both places that claim list is the static
  optimum. Spoilage, holding and order fees put a perishable's optimum slightly above list. That is
  second order, about 0.3% by prof-or's arithmetic, labelled as such.
- **B1 (pto) and m1 (the heuristic's structure) are protocol and task matters.** The spec already
  provides what they need:
  - the sold-out flag, for a censoring-aware forecast (14.5);
  - on-hand by age, for age-aware withdrawal and markdowns (10).

**prof-advisor M4, the pre-seal bite check.**

- **It needed one spec mechanic:** shift factors on dev worlds. The generalisation in item 1 now
  provides it. A shifted dev world keeps the dev family, loads under `--worlds dev`, and records its
  factor.
- **Nothing further is needed in the spec.** Whether the check is adopted, and that only `oracle`
  and `naive` may run on shifted dev worlds, are the protocol's to state (item P5).

**prof-rl B2, development before attempt 0.**

- The protocol owns the rule.
- If it takes option (a), development on train worlds and small configurations only, the spec
  already supports it (14.6).

**prof-stats B1, the integrity-auditor's B1 and B2, and prof-advisor B1, B2, M1 to M3.** Protocol,
task-list, harness or related-work items, with no spec mechanic involved.

## For protocol-author: what the protocol must change

| # | Protocol section | Change | Why |
|---|---|---|---|
| P1 | 4.1, control 1 of the seal | Cite env_spec 14.7: a sealed world loads only for an official run whose declared `--worlds` names its family (test for test worlds; shift for shift and variant worlds). Add that the integrity-auditor compares each run's `declared_worlds` with its `world_family` | D-0082; prof-rl B1 |
| P2 | 5.1, identity row | Add `declared_worlds` (the run's `HARNESS_WORLDS`, or null), and the base world of a shifted train or dev world | D-0082 |
| P3 | 3.5 ("What the draw reads") and 8.2 (the envelope) | Cite env_spec 5.3 for suspect stockout runs, the holdout, the 36 candidates and the criterion. The specification is selected by that criterion, not "chosen by decision". T2.4's decision only records the outcome. The with-and-without fits and the unpooled fit are 5.3's second fits | D-0083; prof-stats M3 |
| P4 | 8.8 and 4.1 | State that only `ppo-ref` (and any registered pre-seal check) may use shifted train or dev worlds; that its runs declare `train`; and that the integrity-auditor lists every run with a recorded shift factor on a train or dev base | D-0082 |
| P5 | 8.9 (if prof-advisor M4 is adopted) | The pre-seal bite check runs on shifted dev worlds declared `dev`, with `oracle` and `naive` only. The spec supports it now (12, 14.7) | prof-advisor M4 |
| P6 | 7.5 and 13.1 (if prof-or M4 is adopted) | Register exact re-scoring of `tier1-v1` at P44's range end and at P46 below 1 (env_spec 14.3), and take P44 and P46 off 13.1's declined list | prof-or M4 |
| P7 | 5.6, the first sentence | "list price is every SKU's static optimum at nominal, ignoring inventory costs" | prof-or m2; env_spec 5.2 |
| P8 | 2, 3.5, 13.1, 16.1 | Cite D-0083 in place of D-0070 for the Lerner rule. 16.1 gains rows for env_spec 5.3 (calibration rules; used in 3.5 and 8.2) and 14.7 (the loader; used in 4.1) | D-0083 supersedes D-0070 |
