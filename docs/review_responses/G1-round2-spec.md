# G1 round 2: the spec edits

Author: sim-engineer. They answer `docs/reviews/gate-G1__prof-stats__r2.md` minors n2 and n5. The
spec was at b011d10 (sha256 `e18f1d0a…`) before these edits. Nothing is committed, and the protocol
was not edited.

No rule, mechanic, value, range or label changes, so no decision was recorded. There are still 48
parameters: DATA 14, CITED 0, ASSUMPTION 34.

## The edits

| Item | Spec section | Before | After |
|---|---|---|---|
| n2 | 5.3, item 2, the suspect-run sentence | "… a run a Poisson process at rate mu_bar would produce with probability below 1%" | "… with probability below 1% per run, that is, for a run starting on a given day" |
| n2 | 5.3, item 2, the over-flagging sentence | "Poisson flags more runs than an overdispersed count model would. The two fits carry that error into the envelope" | The rule over-flags for two reasons: Poisson against overdispersion, and series-level multiplicity. The 1% is per run start, so over the hundreds of listed days in a series the chance of at least one such run with no stockout is much higher, and some flagged runs in long series are genuine zero-demand runs. The two fits carry both errors into the envelope. "No rule changes" |
| n5 | Status line (line 21) | "frozen with protocol v1.4, at the commit Hari signs at G1 (D-0080; …)" | "frozen with the protocol version at the commit Hari signs at G1 (D-0094; protocol section 2)" |
| n5 (same item) | 18, first paragraph | "its section 16.1, in protocol v1.4, at the commit Hari signs at G1 (D-0080)" | "its section 16.1, in the protocol version at the commit Hari signs at G1 (D-0094)" |

The second n5 row goes beyond the line n5 names. Section 18 carried the same "v1.4" wording, and
left alone it would have been wrong once the protocol becomes v1.5. The header's round lines stay as
history.

## Not changed

- **prof-or r2 M6.** Spec 5.2's "Parity" bullet still says the heuristic's price rule can hold any
  allowed grid level as a static per-SKU price. As the lead instructed, nothing changes here.
  protocol-author is asked to keep that sentence true by giving H* a per-SKU base price by formula.
  The final cross-check will verify that the two agree.

## v1.5: the spec edits (protocol 16.5) and the final cross-check

### Step 1: the spec edits, and nothing else

| Item | Spec section | Before | After |
|---|---|---|---|
| prof-or G1 r2 M6 (protocol 16.5, D-0096) | 5.2, the "Parity" bullet | "The heuristic's price rule can hold any allowed grid level as a static per-SKU price (protocol 4.1, T3.1)" | "The heuristic's price rule holds list plus a shared static offset. It moves each SKU to any allowed lower level through stock-triggered markdowns (protocol 4.10, T3.1; D-0096)" |
| D-0083 to D-0093 | Header, the G1 round-1 line | "the calibration rules (D-0083)" | "the calibration rules (D-0083, since superseded by D-0093)". This was the only line still citing D-0083 as if it were in force. The decision table and 5.2's rule line already cite it as superseded |

No other change. There are still 48 parameters: DATA 14, CITED 0, ASSUMPTION 34.

The status line keeps the round-2 wording, "the protocol version at the commit Hari signs at G1
(D-0094)". Protocol 16.5 asks for "v1.5 at the signed commit". The two name the same version.

### Step 2: the final cross-check (read-only)

**The pair as checked**, compared byte for byte (`cmp`) with the files on disk after the check:

| File | sha256 |
|---|---|
| `docs/RESEARCH_PROTOCOL.md` (v1.5, uncommitted) | `39ec7986a552bbc2bc864eb43a41384008b719b0a6271ab6912c3355510c76b4` |
| `docs/env_spec.md` (after step 1, uncommitted) | `e3cf35c29569a06b4bb2d14cd2a5f62cd7fab9887868fc449c36b89d612c6100` |

**H\*'s new formulas, against spec 5.2, 6 and 7.1:**

- **The shelf-life-aware critical ratio.** It reads only book fields: `unit_cost`, `list_price`,
  `holding_rate`, `disposal_rate`, `shelf_life`. Two checks:
  - It tends to 7.1's non-perishable form as SL grows.
  - Its z(CR) table checks out by arithmetic on the assumed values (d = 0, r = 0.25): -0.675, -0.001,
    +0.317, +0.522, +1.143 at g = 0.25, and -0.126, +0.554, +0.852, +1.040, +1.592 at g = 0.45. The
    falls at d = 0.10 are at most 0.061.
  - At SL = 1 it is not exactly 7.1's one-day form. See Y2.
- **Δz** is additive in `S_i`. It needs no spec mechanic.
- **The perishable-only gap cap** reads `shelf_life`, `order_fee`, `holding_rate` and `unit_cost`
  only. It needs no spec mechanic.
- **Estimated withdrawal W_i.** E_i(k) is derivable from `on_hand` by age and book `shelf_life`: a
  unit of age a has SL - a sellable days left (spec 3, step 8). The FIFO projection matches spec 3,
  step 6, at phi = 0. "No action removes stock before expiry" is true (spec 6). "Units are written off
  only at expiry" is true (spec 3).
- **Ceil rounding.** The capacity clip applies (spec 6). The order formula has no Q_max cap. See Y1.
- **The shared static price.** Base index 5 + b, with b in -2..+2, is clipped to the allowed range
  (spec 6), and the constrained regime clips above list (P47).
  - The argument cites spec 5.2 (list is the static optimum at the point estimate, ignoring inventory
    costs; the draw is worth a few per cent) and spec 8 and 11 (not observable at day 0). It
    resolves.
  - The parity bullet now agrees (step 1).
- **The attempt-0 hash rule** (4.2, 4.3; D-0095) needs no spec mechanic. Its one spec citation,
  14.6's small configurations, resolves.

**Everything else:**

- v1.5's headings are unchanged from v1.4.2, apart from 16.5's title, so every protocol section the
  spec cites resolves.
- Every env_spec citation in v1.5's changed lines resolves: 2, 3, 5.2, 6, 7.1, 8, 10, 11, 14.6, P05,
  L7.
- The three round-2 wording items are fixed in v1.5: 13.1's band trigger, 4.9's "F days" in place of
  "F = 14", and the register row's title.
- The seal, 5.1, S12, the bite check, `ppo-ref`, the band rule and the duty map are unchanged from
  the version verified at seq 489.

**Mismatches**, both small and both on the protocol side:

| # | Where | What | Which document changes |
|---|---|---|---|
| Y1 | Protocol 4.10, the Order row; spec 6 and protocol 9.4 | H* orders `ceil((S_i - IP'_i) / case_pack)` cases with no upper limit. Spec 6 treats an order above Q_max = 64 as outside the action space: `step` raises. Protocol 9.4 makes that a failed run for a non-model arm. At assumed packs and capacities the formula stays far below 64, but the frozen text allows it | **Protocol**: `min(ceil(...), Q_max)`, after which the capacity clip binds as spec 6 intends |
| Y2 | Protocol 4.10, the critical-ratio row, and 16.5 ("meets [7.1's form] at SL = 1"); spec 7.1 and 3 (steps 8 and 9) | At SL = 1 the protocol's ratio keeps the holding term r(1-g)/365 (0.2499 against 0.2500 at g = 0.25). Under spec 3, a one-day unit is written off (step 8) before holding is charged (step 9), so 7.1's one-day form, without the term, is the exact one. The difference is negligible, but "this is 7.1's one-day form" is not exact | **Protocol**: say "7.1's one-day form, up to a holding term of about 5 x 10^-4", or drop the holding term when SL = 1 |

**A precision note, not a mismatch.** 4.10 says "neither the draw nor the shift is observable at
day 0". It is true for the shifts that move the static optimum, elasticity and unit cost (spec 11).
Demand-level and lead-time shifts are visible at day 0, but they do not move the static optimum. The
sentence could say "neither the draw nor a price- or cost-shift".
