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

## v1.4 cross-check

Protocol v1.4, commit 74ab603 (sha256 `4b996b71…a273004`), against `docs/env_spec.md` with the two
edits below. The check is read-only beyond those edits, and the protocol was not edited.

### The two edits (protocol 16.5), wording only

1. **The protocol version.**
   - The status line now reads "frozen with protocol v1.4, at the commit Hari signs at G1 (D-0080;
     protocol section 2)".
   - Section 18 cites "its section 16.1, in protocol v1.4, at the commit Hari signs at G1 (D-0080)".
   - The header's round lines stay as history.
2. **Section 14.6's uses.** It now lists T3.3's exact-DP quality report, on the largest single-SKU
   instances it can solve exactly at full T, with prices free and at list (protocol 4.5), beside
   T2.2's tests and T3.3's brute-force checks.

No mechanic, value, range or label changed. There are still 48 parameters: DATA 14, CITED 0,
ASSUMPTION 34.

### What agrees

- **Cross-references.** Every spec section, parameter, limitation and decision v1.4 cites exists
  and says what v1.4 uses it for:
  - sections 2, 5 to 5.3, 6, 7, 7.1, 8 to 11, 12, 12.1, 13, 14.2 to 14.7, 15.1, 16 and 17;
  - P01, P04, P12, P30, P35 and P47; L7; D-0035, D-0036, D-0047 and D-0049.
- **4.10, class H\*.** Every formula reads observed fields only:
  - `sales_hist`, `soldout_hist`, `weekday` (past weekdays follow from today's), `on_hand` by age,
    `pipeline`;
  - `unit_cost`, `list_price`, `holding_rate`, `disposal_rate`, `order_fee`, `shelf_life`,
    `lead_time`, `case_pack`.

  Its critical ratios are spec 7.1's two forms. The shelf-life class follows from `shelf_life` and
  P35 and P36. It is right that no action withdraws stock early (spec 6).
- **4.9, pto.** The objective (spec 7), prices on the allowed grid (spec 6), the form of 5.1 as
  designer knowledge, and the censoring-aware forecast (14.5) all resolve. The horizon is the one
  mismatch below (X1).
- **4.5, the oracle's exact-DP check.** Spec 14.6 accepts N = 1 at full T, and now names the report.
  `oracle-list` holds index 5 (spec 6, 14.4).
- **S12, re-scoring at P44 = 0.5 and P46 = 0.5.** It uses spec 14.3's exact formula and recorded
  fields, and both values are range ends.
- **H4a.** It is analysis only and needs no mechanic.
- **8.9, the bite check, and 8.8, `ppo-ref`.** Shifted dev and train worlds keep their base family
  and load under `--worlds dev` or `--worlds train` (spec 12, 14.7), with the base key (spec 13).
- **4.1, the seal.** Control 1 matches spec 14.7's table, and spec 16 item 16 carries the refusal
  tests. Control 3's declared-worlds audit uses 14.3's `declared_worlds`.
- **5.1.** `declared_worlds`, `base_world_id` and `privileged`, which includes `oracle-list`, match
  14.3 and 14.4.
- **10.10, the duty map.** Its rows resolve. Spec-assigned duties are missing from it, though (X6).

### Mismatches

| # | Where | What | Which document changes |
|---|---|---|---|
| X1 | Protocol 4.9 (pto's horizon); spec P05 and 10 (`cal_events`, `cal_snap` cover F = 14 days) | pto's minimum horizon, book lead time plus book shelf life (lead time plus 14 for non-perishables), is longer than the observed calendar for medium perishables with shelf life of 13 days or more (up to 2 + 21 = 23) and for every non-perishable (3 + 14 = 17). With "information: the observation only", pto has no events or SNAP days beyond day F, though weekday and day of year are known | **Protocol**: one sentence in 4.9 saying that beyond the observed F days the forecast uses weekday and season only, with no events or SNAP days. The alternative is a spec value change: raise P05's default, with a decision. Every arm sees the same F, so parity holds either way |
| X2 | Spec 7.1 ("T2.8 reports it on dev worlds, before G2"); protocol 4.2 (no dev-world scoring before attempt 0; T2.8's sanity ladder on train worlds) and 10.10 | The capacity-binding check is placed on dev worlds, which the protocol now keeps free of every pre-attempt-0 run but plumbing | **Spec**: "on train worlds" in 7.1. Wording only; the 5% threshold is unchanged |
| X3 | Spec 5.2 step 0 (band fixed before the first elasticity run, and T2.5 may replace it up to then); protocol 10.1 ("T2.4 reads M5 sales only after the margin band P30 is recorded") and 3.5 | One rule, two triggers. Under the spec, T2.5 could still change the band after T2.4 has read sales but before the first elasticity run | **Spec**: fix the band before T2.4 reads any M5 sales, as 5.3 already does for the other calibration rules. This tightens a rule, so it needs a decision when edited. Protocol 3.5 then cites 5.2 step 0 instead of restating it |
| X4 | Protocol 16.1, the 5.2 row | Its second part cites D-0070 for the draw. D-0070 is superseded by D-0083, which restates the draw | **Protocol**: cite D-0083 |
| X5 | Protocol 15, the "Store and SKU rule" row (line 2550) | It cites "env_spec sections 10 and 18". Section 18 no longer states the window constraint, which v1.3.1 moved to P12 and section 8 in 3.3 and 3.4 | **Protocol**: "env_spec sections 8 and 10, P12" |
| X6 | Protocol 10.10, the duty map | Duties the spec assigns to tasks are not listed, though dispatch briefs quote 10.10. They are T2.4's check before G2 and records (spec 5.2, 5.3); T2.5's P42 share check (spec 7.1, P42); T2.8's capacity check (spec 7.1); and T2.9's Q_max check (spec 6, P07) | **Protocol**: add them to those rows, or one line: "plus the duties env_spec assigns to the task (5.2, 5.3, 6, 7.1, 15.3)" |
| X7 | Spec 14.7; protocol 4.1 control 3 and 7.1 ("does not match … as env_spec 14.7 defines a match") | 14.7 gives a table of what each declaration may load, but never defines "match". Under it, a run declared `dev` may load train worlds, as a PPO tuning run does | **Spec**: one clause in 14.7, "a loaded world matches a declaration when the table permits it". Then the audit does not flag legitimate train-and-dev runs |

X2, X3 and X7 are on the spec side. I have not made them: this pass allowed only the two edits
above. They wait for the lead's go-ahead. X3 needs a decision, and X2 and X7 are wording.

### Spec-side fixes, made on the lead's go-ahead (X2, X3, X7)

| # | Spec section | Before | After |
|---|---|---|---|
| X2 | 7.1, Capacity | "T2.8 reports it on dev worlds, before G2" | "on train worlds, before G2 … (protocol 4.2: no arm is scored on dev worlds before attempt 0)". The 5% threshold is unchanged |
| X3 | 5.2 step 0, and the statements of the same rule in 0 (the loader list), P30's notes, 16 item 15 and 18 (two rows) | The band is the one recorded when the first elasticity run starts, and T2.5 may replace the default until then | The band is fixed before T2.4 reads any M5 sales, the same trigger as 5.3 and protocol 10.1. The classification band is P30 as recorded before T2.4's first registered run that reads M5 sales. T2.5's replacement may use no M5 data. That run and every elasticity run record the band. The auditor and the loader check it against that record. Decision D-0093 supersedes D-0083 and restates the whole rule, with only this trigger changed |
| X7 | 14.7 | "match" undefined | "A loaded world matches a declaration when the table below permits it". So a run declared `dev` that loads train worlds, as a PPO tuning attempt does, matches. Protocol 4.1's and 7.1's audits use this |
| (follows from X3) | Decision table; 5.1 (seasonality), 5.2 (heading, rule line, step 4), 5.3 heading, 11, P26, P27, P30, 16 items 15 and 20, L21, L25, L26 | D-0083 | D-0093, because D-0093 supersedes D-0083. The header's G1 round-1 line keeps D-0083 as history |

Nothing else changed: no mechanic, value, range or label. There are still 48 parameters: DATA 14,
CITED 0, ASSUMPTION 34.

**A new protocol item, caused by D-0093.** Protocol v1.4 cites D-0083 in 12 places, among them 2,
3.5, 8.2, 15 and 16.1. Each should now cite D-0093. Protocol 3.5's statement of the band rule ("the
band recorded when the first registered run that computes any elasticity estimate starts") should
cite spec 5.2 step 0 instead of restating the old trigger. It is X8 for the re-verification.
