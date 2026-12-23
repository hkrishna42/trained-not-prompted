# Response to the G1 review, round 2: the protocol's findings

Author: protocol-author. The protocol is now v1.5 (`docs/RESEARCH_PROTOCOL.md`), revised from v1.4.2
(b011d10). It is uncommitted until the lead commits it.

- **Reviews answered:** `docs/reviews/gate-G1__{prof-or,prof-rl,prof-stats,prof-advisor,integrity-auditor}__r2.md`.
- **What v1.5 is.** Every protocol edit the five reports ask for is in v1.5, including the three known
  wording items and the header's correction under D-0094. No protocol edit is planned after round 3's
  passes (D-0080, D-0094).
- **My decisions:** D-0095 (tuning v5, superseding D-0088) and D-0096 (heuristic v2, superseding
  D-0092).
- **No result numbers.** The arithmetic below uses assumed parameter values and is labelled so.

Findings owned by others are listed at the end.

## prof-or

| Finding | What changed | Where | Decision |
|---|---|---|---|
| **B2** no safety stock on perishables | **The critical ratio now depends on shelf life.** For `SL >= 1` it is `g / (g + (1-g)(1+d)/SL + r(1-g)/365)`: a unit is written off only if it is still unsold after `SL` days. This is env_spec 7.1's one-day form at `SL` = 1, and it rises towards the non-perishable form, which applies at `SL` = 0.<br>**The safety factor is additive:** `S = μ_L + (z(CR) + Δz[c]) σ_L`, with `Δz` per shelf-life class in -2 to +2 and attempt 0 at 0. It replaces the multiplier `m_S`, so `θ` stays at 15 values | 4.10 | D-0096 |
| **B3** (s,S) disabled for non-perishables | The reorder gap is `q = m_Q · EOQ` for non-perishables, and `m_Q · min(EOQ, μ̂ · SL)` for perishables only | 4.10 | D-0096 |
| **M5** doomed units counted as cover | Estimated-withdrawal ordering. `IP' = IP - W`, where `W` is the projected FIFO outdating, the maximum over `k = 1..min(L+1, SL)` of `(E(k) - μ̂k)+`. It needs no new action and no new `θ`. 4.10 now says that estimated withdrawal is in the class and physical withdrawal is not | 4.10 | D-0096 |
| **M6** spec and H* disagree on the static price | I chose the other branch, so the spec changes (16.5). The reasons are below | 4.10, 16.5 | D-0096 |
| m5 rounding | Orders are `ceil((S - IP')/case_pack)` cases when `IP' <= s` and `IP' < S`: the fewest cases that reach `S` | 4.10 | D-0096 |
| m6 dropping sold-out days | Stated as a limit. The rate is biased low, which is accepted and standard, and `Δz` can offset it | 4.10 | D-0096 |
| m7 the three wording items | Done; see the minors table below | 13.1, 4.9, 15 | none |

**Q1 (B2), by arithmetic on assumed values** (`d` = 0, `r` = 0.25; not results). At attempt 0, `z(CR)`
for a 5-day item is +0.32 at `g` = 0.25 and +0.85 at `g` = 0.45. For a 7-day item it is +0.52 and
+1.04. So `S > μ_L` for 5- to 7-day items across the band, before any tuning. At `d` = 0.10 these fall
by at most 0.06. One-day items keep `z(g) < 0` at attempt 0, but `Δz` up to +2 lets tuning give any
SKU with `CR > Φ(-2)`, about 0.02, positive safety stock. The table is in 4.10.

**Q2 (B3).** Yes. On prof-or's own example (order fee 0.5, holding rate 0.25 on a unit cost of 2, 5
units a day, all assumed), `q` at `m_Q` = 1 is the full EOQ of about 60 units, 12 days.

**Q3 (M5).** Yes, as a formula row.

**Q4 (M6).** The spec's sentence changes. No formula from observed fields can set a better per-SKU
static level at day 0:

- list is each SKU's static optimum at the point estimate, by construction, and the inventory-cost
  correction (about 0.3%) is far below one grid step (10%);
- a SKU's static optimum moves off list only through its world's elasticity draw or a shift. The draw
  is worth a static gain of a few per cent at typical draws (env_spec 5.2);
- neither is observable at day 0, because the prehistory is at list with no write-offs.

Finding the moved optimum needs price experimentation, which H* does not do, while `pto`'s forecast
and `ppo` can. 4.10 states this as a fourth limit of the class. The paper states it beside H2. This
is the one place where the class may give up a few per cent of static pricing gain, and prof-or should
judge whether it is acceptable.

D-0096's text gives the first and third reasons. It omits the elasticity draw, which I found when
rereading env_spec 5.2's lines next to the parity sentence. The protocol text states all three.

## prof-rl

| Finding | What changed | Where | Decision |
|---|---|---|---|
| **B3** PPO scored on dev worlds before attempt 0 | **(i)** Every arm's attempt-0 file is committed, and its SHA-256 recorded in a decision, before the arm's first scored dev run: for PPO that is T3.5, and for `heuristic` the pilot.<br>**(ii)** T3.5 trains that file at seeds 0, 1 and 2, and runs once. It is rerun only for an infrastructure failure under 10.4, with its prior note.<br>**(iii)** T3.6's attempt 0 is the same file by hash. Its dev score is the pilot's seed-0 run, or a fresh seed-0 run of the same file if the flatness rule doubled `E`. Any change between the two is attempt 1.<br>**(iv)** 4.2 no longer says PPO's curves are on train worlds. It says the T3.5 pilot scores dev checkpoints and is attempt 0's first evaluation.<br>**(v)** The freeze-time audit checks the hash.<br>The same rule covers the three fits behind `σ̂²_fit` | 4.2, 4.3, 10.10, 15 | D-0095 |
| minor: T3.4 reruns | A rerun needs a ledger note, made before it starts, that names the commit and the bug fixed. A bare reseed is not allowed. The number of attempts is reported beside the passing one | 4.3 | D-0095 |
| minor: the wording items in the signed commit | Done in v1.5 | 13.1, 4.9, 15 | none |

**Answers.**

1. Yes. The hash decision recorded before T3.5 is the record. T3.6's attempt-0 run carries the same
   hash, and the audit compares them.
2. Once. A rerun is allowed only under 10.4's infrastructure rule.
3. A recorded bug fix: a ledger note made before the rerun, naming the commit and the bug.

## prof-stats

| Finding | What changed | Where |
|---|---|---|
| n1 | The headroom sentence prints "(`<NS_dev>`, interval `<lo>` to `<hi>`, the best of six versions ...)" | 13.5 |
| n3 | The T3.7 duty row adds the check that the ledger shows the `analysis` freeze and every `arm:*` freeze before the first `tier1-v1` official run | 10.10 |
| n4 | Not on my list, but cheap and it binds in the frozen text. 10.1's orderings add T3.7a's 7.8 record after T3.6 (D-0095) | 10.1 |
| n5 | Done: the three protocol wording items. PLAN.md is the lead's and is done. The spec's status line is sim-engineer's (16.5) | 13.1, 4.9, 15 |
| n2 | sim-engineer's (16.5) | none |

## prof-advisor

- **Blocking Q5 to Q7** are answered by the lead (commit d90b5ae), not in the protocol.
- **His question 4:** the three wording items are in v1.5. The related_work line-91 fix is literature-scout's, and the
  PLAN section 4 sentence is the lead's.
- **The felizardo parity argument** is in 4.10's limit "A practitioner might tune per SKU", added in v1.5. Per-SKU
  values are formula-set from observed fields, as PPO's one policy serves every SKU.

## integrity-auditor

| Finding | What changed | Where |
|---|---|---|
| B2 residual (b) | The header no longer says "the freeze record names the commit hash". It names D-0094's three carriers: Hari's note immediately before `gate pass G1`, T1.9's evidence, and the tag `prereg-v1`. It says the harness's gate and freeze events do not carry the hash, and states the auditor's check | header |
| M3 | Every planned protocol edit is in v1.5, so the round-3 passes can name the commit Hari signs | all |
| minors on the spec header | sim-engineer's (16.5) | none |

## The three known wording items

| Item | Before | After |
|---|---|---|
| 13.1 | "at the margin band recorded before any estimate existed" | "recorded before T2.4's first run that reads M5 sales (env_spec 5.2 step 0; 3.5)" |
| 4.9 | "F = 14 days of calendar" | "F days of calendar (env_spec P05, section 10)" |
| 15, register | "Margin band before elasticity estimates" | "Margin band before T2.4 reads M5 sales" |

## What the spec must change (protocol 16.5)

1. **5.2's "Parity" bullet.** It should become: the heuristic's price rule holds list plus a shared
   static offset, and moves each SKU to any allowed lower level through stock-triggered markdowns
   (protocol 4.10, T3.1). D-0096.
2. **The status line and header,** which are already the spec's own: name protocol v1.5 at the signed
   commit, and D-0093 where the header says D-0083.
3. **5.3 item 2,** also the spec's own: "per run", with series-level multiplicity (prof-stats n2).

## Owned by others, and open

- **literature-scout:**
  - related_work line 91 (`pto` is now stochastic);
  - adding Broekmeulen and van Donselaar 2009, which 4.10 cites. prof-or has verified its
    bibliographic record only;
  - the cohen and bijvank abstract-only label.
- **The lead:** prof-advisor's Q5 to Q7 (done in d90b5ae), and the round-3 package.
- **Hari:** T0.7, T0.8 and T0.9; acceptance of D-0079 and D-0072 under T0.8; Q-020; Q-021; Q-023;
  Q-024.
- **prof-or:** must judge whether H*'s fourth limit, no static per-SKU price learning, is acceptable
  for H2's comparator.

## v1.5.1

Answers sim-engineer's final cross-check of v1.5 against the final spec (ledger note seq 506). Only these
change, plus the version on the status line:

| # | Where | Change | Decision |
|---|---|---|---|
| Y1 | 4.10, the Order row | The order is `min(ceil((S_i - IP'_i) / case_pack), Q_max)` cases. env_spec 6 makes an order above `Q_max` (64 cases, P07) outside the action space, so `step` raises, a failed run under 9.4. T2.9 checks that `Q_max` never binds before capacity, so the cap should not bind in practice | D-0097, superseding D-0096 |
| Y2 | 4.10, the Critical ratio row; 16.5 | Reworded, not changed. At `SL` = 1 the ratio "equals 7.1's one-day form up to a holding term of about 5×10⁻⁴". I kept the term, so that one formula covers every shelf life | none |
| Precision | 4.10, the static-price bullet | The shifts that move the static optimum are elasticity and unit cost, besides the world's elasticity draw, and none of them is observable at day 0. The true unit cost is never observed, only its book value, and elasticity shows only after a price leaves list. Demand-level and lead-time shifts are visible at day 0 (env_spec 11), and they, like shelf-life shifts, leave the static optimum unchanged, ignoring inventory costs | none |

The citations follow D-0097: the header's decision list, §4.10's opening line, the H2 prior, and the two
register rows that cited D-0096.
