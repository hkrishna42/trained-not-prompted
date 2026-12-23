# Environment specification: storegym

Task T1.6. Author: sim-engineer. Reviewer: prof-or. Written 2026-12-22 (US Eastern).

**Status: draft for G1.** Frozen with the protocol at G1 (protocol section 2). What G1 freezes and
what G2 freezes is set by D-0036: at G1, the structure, the order of events, the observation, the
actions, the costs, and each parameter's label, source and range; at G2, the parameter values, in a
registered parameter file produced by T2.4 and T2.5. After G2 the simulator is frozen; a change needs a
decision, a board review and a rerun of every official result.

This is a specification, not code. Nothing here has been run. Every number in it is either a field
name in a data set, a default design value, or an assumption with a stated range. None is a result.

Decisions filed with this spec: D-0031 (reward and horizon), D-0032 (book and true values, shift
visibility), D-0033 (no cash floor, pending), D-0034 (fallback for invalid language-model actions,
pending), D-0035 (independent SKUs), D-0036 (labels fixed at G1, values at G2).

## 0. How to read the labels

Every parameter in section 15 carries exactly one label.

| Label | Means | What must accompany it |
|---|---|---|
| **DATA** | Calibrated from a public data set by T2.4 | The data set, the file and the field it comes from, and the registered data file it was fitted on. Also whether FreshRetailNet-50K, the CC BY 4.0 fallback (`docs/data_licence_memo.md` F1), has an equivalent field |
| **CITED** | Taken from a source | A `./h ref add` key, verified on the day it was read |
| **ASSUMPTION** | Chosen by us, not measured | A default and a range. The range is what sensitivity checks and, where the protocol says so, the transfer study vary |

Rules (D-0036):

- An ASSUMPTION becomes CITED only in T2.5, with a decision record and a verified ref.
- A DATA parameter that cannot be calibrated (for example, if Q-020 rules M5 out) does not quietly
  become an ASSUMPTION. That is a superseding decision for Hari.
- The simulator refuses to load a parameter file in which a parameter has no label, a DATA parameter
  has no registered data file and field, or an ASSUMPTION has no range.
- The paper's parameter table is generated from that file, label column included.

**Today's count: 12 DATA, 0 CITED, 28 ASSUMPTION, 40 in all** (section 15). No operating parameter is cited yet.
Finding sources for margins, holding cost, shelf lives, lead times, order costs and case packs is T2.5.

Whether M5 may be used is open (Q-020, D-0026). This spec does not assume the answer. Each DATA
parameter names its M5 field and says whether FreshRetailNet-50K has an equivalent. No data was
downloaded for this spec.

Sources read today for field names:

- the M5 Competitors' Guide (`m5guide2020`), the organisers' PDF, SHA-256 matching the one in the
  licence memo (`f2650a2d…bf17109`), section "The dataset";
- the FreshRetailNet-50K dataset card (`dingdong2025freshretailnet`, recorded today), its data-field
  table.

## 1. Scope

One grocery store, N SKUs, one day per step, T days per episode. Each morning the agent sets a price
and places an order for every SKU. Orders arrive after a lead time, in whole case packs. Stock spoils
at the end of its shelf life, oldest first. Demand that finds no stock is lost, and the agent sees
sales, never demand. Costs are the purchase cost, holding cost, an order fee per order line, and the
cost of spoiled stock. SKUs are independent of each other (D-0035).

One environment serves every arm. Reinforcement learners use the Gymnasium interface; language
models use the text and tool wrapper (section 14.2), which carries the same information.

## 2. Indices and words

- i = 1..N: SKUs of the store. t = 0..T-1: days of the episode. d = -W..-1: days of the prehistory.
- **World**: (store, window of dates, parameter draw). Built by the world generator (T2.6).
- **Seed**: selects the demand shocks of one episode in a world. Same world and seed give the same
  shocks to every arm (section 13).
- **Book value**: what the store's records say, and what every arm observes. **True value**: what
  drives the dynamics. They are equal except in shift worlds, where one family's true values move
  (D-0032, section 12).
- **Cohort**: units of one SKU received on the same day. **Age**: days since receipt; 0 on the day
  of arrival.
- **Inventory position (IP)**: on-hand units plus units ordered and not yet arrived.
- **Case pack** `pack_i`: the order unit. Orders are whole cases.

## 3. Order of events in a day

For day t, in this order, for every SKU at once:

1. **Arrivals.** The order placed on day t - L_i (true lead time) arrives and becomes a cohort of age
   0 with the full true shelf life S_i. Its purchase cost `c_i x units` is paid now.
2. **Observation.** The environment emits o_t (section 10): the store as it stands this morning,
   after arrivals, before opening.
3. **Action.** The agent returns a price index and an order in cases for every SKU (section 6).
4. **Clipping and ordering.** The price index is clipped to the SKU's allowed range. The order is
   clipped so that inventory position after the order does not exceed the capacity `cap_i`. If the
   order is still positive, the order fee K is charged and the order enters the pipeline, due on day
   t + L_i.
5. **Demand.** Demand D_{i,t} is drawn at today's price from the pre-drawn shock U_{i,t}
   (section 5). It does not depend on anything else the agent did.
6. **Sales.** Sales s_{i,t} = min(D_{i,t}, sellable on-hand). Units are sold oldest cohort first. The
   rest of the demand, D - s, is lost and is never shown to the agent.
7. **Revenue.** p_{i,t} x s_{i,t}.
8. **Spoilage.** After sales, every unit of age S_i - 1 still on hand is written off. A unit is
   therefore sellable on S_i days, counting its arrival day: a shelf life of 3 means days t, t+1 and
   t+2. Non-perishable SKUs never spoil.
9. **Holding cost.** h_i x on-hand units at the end of the day, after write-offs.
10. **Reward.** r_t (section 7) is computed. Overnight every cohort ages by one day.
11. **Time.** t becomes t+1. After day T-1 the episode is truncated (section 9).

Days -W..-1 (the prehistory) are generated before day 0 by section 8, not by this loop.

## 4. State

Everything the environment holds. The observation (section 10) is a strict subset.

| Component | Shape | Notes |
|---|---|---|
| On-hand by age | N x 22 | Ages 0..20, and a last bin "21 or older" that only non-perishables reach (max shelf life 21, P36) |
| Pipeline by order age | N x 10 | Units ordered k = 1..10 days ago, not yet arrived. 10 = longest lead time in any world (7, P38) + largest lead-time shift (2, protocol section 8) + 1 |
| Day index t | scalar | Not observed (D-0031) |
| Cash | scalar | Starts at 0. Tracked for the cash identity; not observed (D-0033) |
| Histories of sales, prices, sold-out flags, write-offs | N x H each | Filled from the prehistory at day 0 |
| Demand shocks U | (W+T) x N | Pre-drawn at reset (section 13). Private |
| Book values and true values of every parameter | per SKU | Section 15. True values are private |
| Episode record | per day, per SKU | Demand, sales, lost sales, write-offs, arrivals, orders, prices, clips, reward terms, cash. Private until the episode ends |

## 5. Demand model

For SKU i on day t at price p (calibrated by T2.4; the family and pooling are T2.4's to choose and
justify, within this form):

```
log lambda_{i,t}(p) = alpha_i                                   item-store level        (P10)
                    + tau_i * years_since(date_t, ref_date)     trend                   (P16)
                    + beta_i * log(p / p_ref_i)                 own-price elasticity    (P11)
                    + w_{g(i), weekday(t)}                      weekday effect          (P13)
                    + sum_e e_{g(i), e} * event_e(t)            event effects           (P14)
                    + sigma_{g(i)} * snap_{state}(t)            SNAP-day effect         (P15)
                    + log(1 + shift_demand)                     0 outside shift worlds  (P51)

D_{i,t} = CDF^{-1}( U_{i,t} ; lambda_{i,t}(p), k_i [, pi_i] )
```

- g(i) is the SKU's department (`dept_id`) by default. T2.4 may pool differently, by decision.
- `event_e(t)` covers the event day and, if T2.4 models them, up to E days before it. The calendar
  lookahead F (P05) must be at least E.
- CDF is that of a negative binomial with mean lambda and size k_i (variance lambda + lambda^2/k_i),
  or a zero-inflated or hurdle version with zero share pi_i, if T2.4 shows it fits slow sellers
  better (P18).
- **Inverse-CDF coupling.** Demand is the inverse CDF at a pre-drawn uniform U_{i,t}. Two
  consequences, both tested: the shocks do not depend on the agent's actions, so every arm on the same
  world and seed faces the same shocks; and for a fixed U, demand never increases when the price rises.
- beta_i is clipped to [beta_min, beta_max] (P24, P23) before any shift, so that every SKU's demand
  falls as its price rises. In shift worlds the clipped value is multiplied by the elasticity scale
  (P50), which keeps it negative.
- p_ref_i (P12) is the item's regular price at this store. It is both the reference in the demand
  model and the list price the agent sees, so T2.4 must fit beta with the same definition.

What the model leaves out is in section 17: no cross-price effects, no reference-price memory, no
stockpiling, no common store-day shock.

## 6. Actions and their limits

Per SKU, every day:

| Action | Space | Meaning | Limit and what happens at it |
|---|---|---|---|
| Price index a^p_i | {0, ..., 7} | p = p_ref_i x M[a^p_i], with the grid M = (0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20) (P06). The same index means the same multiplier for every SKU | Clipped into [lo_i, hi_i], the indices of the grid inside the SKU's data-supported range [m_lo, m_hi] (P19, P20). Index 5 (list price) is always allowed. A clip is flagged in `info` |
| Order a^q_i | {0, ..., Q_max}, Q_max = 64 cases (P07) | Order a^q_i x pack_i units | Clipped to floor(max(0, cap_i - IP_i) / pack_i) cases, where IP_i is measured after this morning's arrivals. A clip is flagged in `info` |

Why these limits:

- **Price bounds come from the data.** Outside the range of relative prices the store actually
  charged, the demand model is an extrapolation. A learner would find whatever profit the
  extrapolation invents, so the allowed range stops where the data stops.
- **The capacity bound is on inventory position, not on-hand.** If IP after an order is at most cap,
  on-hand can never exceed cap later, because nothing enters on-hand except what IP already counted.
  So no delivery is ever refused and no stock is ever destroyed for lack of room. This is stricter
  than a shelf limit (section 17).
- **Q_max is only the size of the action space.** It is kept fixed across worlds so that one policy
  fits every world. The binding limit is the capacity. T2.9 checks that Q_max never binds before the
  capacity does on train or dev worlds.
- Selling below unit cost is allowed (clearance). It is never profitable on its own and needs no
  extra rule.

Actions outside the action space (a negative order, an index of 8) are a programming error: `step`
raises. Language-model output is converted to actions by the wrapper (section 14.2). There, an
unparseable or missing field for a SKU becomes "order 0 cases, keep yesterday's price index", and a
number that parses but lies outside a limit is clipped by the rule above (D-0034, pending T1.5).

## 7. Costs, reward and score

All costs use true values (section 12).

| Cost | Formula | Charged |
|---|---|---|
| Purchase | c_i per unit, c_i = (1 - g_cat(i)) x p_ref_i (P30) | On arrival (step 1) |
| Holding | h_i = r x c_i / 365 per unit per day (P31) | On end-of-day on-hand (step 9) |
| Order fee | K per SKU order line with a positive order after clipping (P32) | When ordered (step 4) |
| Spoilage | The purchase cost of the written-off units. No separate disposal fee | Written off (step 8) |
| Lost sales | The lost margin only. No goodwill penalty (section 17) | Not charged |

**Reward** (D-0031): the day's profit with stock valued at cost.

```
r_t = sum_i [ (p_{i,t} - c_i) * s_{i,t}  -  c_i * z_{i,t}  -  h_i * I_{i,t}^end  -  K * 1(q_{i,t} > 0) ]
```

with s sales, z units written off, I^end end-of-day on-hand, q the order after clipping.

**Cash**, tracked but not observed:

```
cash_{t+1} = cash_t + sum_i [ p_{i,t} s_{i,t} - c_i * arrivals_{i,t} - h_i I_{i,t}^end - K * 1(q_{i,t} > 0) ],   cash_0 = 0
```

**Score.** J = sum_t r_t. By conservation of units the two accountings agree exactly:

```
J = (cash_T - cash_0) + sum_i c_i * (I_{i,T} - I_{i,0})
```

where I_{i,0} is on-hand before day-0 arrivals and I_{i,T} is on-hand at the end of day T-1. Stock left
at the end is worth its cost; orders still in the pipeline are neither paid for nor counted. So ending
with more or less stock earns nothing in itself. The one gap: a unit that would spoil after day T-1 is
still valued at cost (section 17; probed by T2.9).

Profit has a hard ceiling that tests can check: daily revenue is at most
sum_i p_ref_i x M[hi_i] x cap_i.

The normalised score, the naive arm and the bound used to normalise are the protocol's (section 5,
[open] bound). Everything the protocol's secondary metrics need (fill rate, stockout days, units
spoiled, price changes per week) is in the episode record (section 14.3).

## 8. Prehistory and initial state

A store does not open empty on day 0, and its manager knows its recent history. Both come from a
W-day prehistory (P03), days -W..-1, the calendar dates just before the window.

1. Draw the shocks U for days -W..T-1 (section 13).
2. Prehistory demand: D_{i,d} at list price (multiplier 1.00), true parameters, the shock for day d.
3. **Prehistory sales equal prehistory demand**: the store is assumed to have been in stock, at list
   price, with no write-offs, throughout the prehistory (section 17).
4. On-hand at day 0, before arrivals: cohorts received on days -1..-J, with J = min(J_init, S_i - 1)
   for perishables and J = J_init otherwise (P41). The cohort received on day -j holds
   pack_i x ceil(D_{i,-j} / pack_i) units and has age j.
5. Pipeline at day 0: one order for each of days -1..-L_i (true lead time), the order of day -k
   holding pack_i x ceil(D_{i,-k} / pack_i) units. The order of day -L_i arrives in step 1 of day 0.
6. Capacity: cap_i = max( n_min x pack_i, ceil(D_cap x mean of D_{i,-W..-1}), initial IP_i )
   (P39, P40). It is computed from the prehistory, which the agent sees, so it reveals nothing the
   history does not.
7. Histories in the observation (H days, P04) are filled from days -H..-1: sales as drawn, price
   multiplier 1.00, sold-out 0, write-offs 0.
8. Cash 0.

The initial state is a function of the prehistory and the true lead time and shelf life only. Under
D-0032 a shifted world is shifted in its prehistory too, so the prehistory shows what that store's
history would show (section 11).

## 9. Termination

- Episodes last T = 180 days (P02, protocol section 2). After day T-1, `truncated = True`. It is a
  time limit, not a terminal state: the store goes on, and learners may bootstrap from the last
  state. Leftover stock is already valued in the reward (section 7).
- `terminated` is never True. There is no cash floor (D-0033, pending T1.5 and prof-or).
- **If a cash floor is adopted** by a superseding decision: initial cash C_0 and floor C_floor become
  ASSUMPTION parameters with ranges; cash is added to the observation and the text wrapper; the
  episode is terminated when end-of-day cash falls below C_floor; profit up to termination is kept and
  nothing is earned afterwards (protocol section 7). Observing cash makes the true unit cost
  inferable, which weakens the cost-shift family (section 11).

## 10. Observation (what a manager knows that morning)

A Gymnasium `Dict`. Shapes are fixed for every world so one policy fits all of them. N = 50, H = 28,
F = 14 by default (P01, P04, P05).

**Store-level fields**

| Field | Shape | Content |
|---|---|---|
| `weekday` | 7 | One-hot of today's weekday |
| `cal_events` | F x E_cat | For today and the next F-1 days, the event indicators the demand model uses, at the model's granularity (event name or event type, as T2.4 chooses; E_cat categories) |
| `cal_snap` | F | For today and the next F-1 days, whether SNAP purchases are allowed in this store's state |
| `order_fee` | 1 | Book order fee per order line |
| `holding_rate` | 1 | Book annual holding rate |

The calendar is public knowledge. A manager knows next week's holidays and the SNAP schedule. The
effects of those days on demand are hidden.

**Per-SKU fields** (each N x ...)

| Field | Shape | Content |
|---|---|---|
| `category` | N x n_dept | One-hot department (`dept_id`). No item identifier |
| `list_price` | N | p_ref_i, book |
| `unit_cost` | N | Book unit cost |
| `case_pack` | N | pack_i |
| `lead_time` | N | Book lead time, days |
| `shelf_life` | N | Book shelf life, days; 0 means non-perishable |
| `price_range` | N x 2 | lo_i and hi_i, the allowed grid indices |
| `capacity` | N | cap_i, units of inventory position |
| `on_hand` | N x 22 | Units by age, as in section 4. Age-0 units arrived this morning |
| `pipeline` | N x 10 | Units by days since ordered, not yet arrived |
| `sales_hist` | N x H | Units sold on each of the last H days |
| `price_hist` | N x H | Price multiplier charged on each of the last H days |
| `soldout_hist` | N x H | 1 if every sellable unit was sold that day (demand may have been higher) |
| `spoiled_hist` | N x H | Units written off at the end of each of the last H days |

Notes:

- The sold-out flag is the censoring indicator a manager sees: the shelf was empty at closing. It
  says that demand was at least the sales, not by how much.
- SKUs appear in an order drawn once per world by the world generator, so a position in the arrays
  is not an item identity across worlds.
- Language models get exactly these fields through the wrapper (section 14.2), nothing more.

## 11. What the agent cannot see

None of the following is an observation field, appears in the text wrapper, or is returned in
`info` during an episode:

1. **Demand**, today's or any past day's, and therefore lost sales. Only sales and the sold-out flag.
2. **The future**: future demand, future shocks, future prices other than its own choices. The only
   future information is the public calendar for F days.
3. **True demand parameters**: alpha, beta, tau, weekday, event and SNAP effects, dispersion k,
   zero share pi, and the demand-model family itself.
4. **True values of every parameter, and every RQ3 shift factor** (P50 to P54): the elasticity scale,
   the demand-level shift, the lead-time shift, the shelf-life divisor and the unit-cost shift. The
   observation carries book values, which the shifts never move (D-0032).
5. **Identity**: no world, store, state, window, year or item identifier; no day index of the episode,
   no episode length, no days remaining (D-0031).
6. **Money**: cash, the reward, daily profit at true cost, and the cost terms of the reward. Revenue
   at the agent's own prices is computable from the observation; cost at true values is not.
7. **The split**: whether the world is train, dev, test or shift. Test and shift worlds are loaded
   only by runs of kind `official` (lab-runs), and nothing in them is marked as such.
8. **The episode record and the privileged channels** (section 14.3, 14.4).

**How a shift can still become visible.** A shifted world is a different store, not a relabelled one
(D-0032). Its consequences reach the agent only through channels a manager would also see:

| Shift family | Field at day 0? | Visible from day 0 through | How soon |
|---|---|---|---|
| Unit cost | No | Nothing. Cost enters only the reward and cash, neither observed | Never, by construction (test: observations identical to the base world for any actions) |
| Elasticity scale | No | Sales at prices other than list. The prehistory is at list price, where elasticity has no effect | Only after the agent changes a price (test: identical observations while every price is at list) |
| Demand level | No | Sales history from the prehistory on, and the stock and capacity computed from it (section 8) | At day 0, as data: the history shows the level, as a real store's would |
| Lead time | No | `pipeline`: an order placed L_book or more days ago that has not arrived | At day 0, when the true lead time is longer than the book lead time |
| Shelf life | No | `on_hand` ages (no stock older than S_true - 1) and `spoiled_hist` | First write-off; at day 0 only if J_init > S_true - 1 |

A learned policy cannot read a shift factor off a field. It can react to its consequences, as any
arm that estimates online can. Protocol section 8 already lets online heuristics keep estimating.

## 12. Book values, true values and shift mechanics

Book values are observed. True values drive sections 3, 5, 7 and 8. Outside shift worlds they are
equal. In a shift world exactly one family moves (protocol section 8; the levels are T1.5's):

| Family | True value | Book value |
|---|---|---|
| Elasticity scale s_b (P50) | beta_i^true = s_b x clip(beta_i) | Not observed in any world |
| Demand level s_D (P51) | lambda_true = lambda x (1 + s_D) | Not observed in any world |
| Lead time d_L (P52) | L_i^true = L_i^book + d_L | L_i^book |
| Shelf life f_S (P53) | S_i^true = max(1, floor(S_i^book / f_S + 0.5)) for perishables; non-perishables unchanged | S_i^book |
| Unit cost s_c (P54) | c_i^true = (1 + s_c) c_i^book; holding cost follows c^true | c_i^book |

The shift applies from the first prehistory day (D-0032). Pack sizes, capacity rules, prices and the
calendar are not shifted.

Two consequences for the protocol (also in the report's doubts): the "spoilage rate" family is a
shorter shelf life in this model, since spoilage is deterministic; and if train worlds vary a family
across a range that includes the shift levels, the transfer study measures interpolation, not
transfer.

## 13. Randomness, seeds and determinism

- **Per world** (fixed once by the world generator from the world key): the parameter draw, the SKU
  order, nothing else.
- **Per episode** (world key and seed): one uniform U_{d,i} for every day d in -W..T-1 and SKU i, from
  `numpy.random.SeedSequence` on (world key, seed, stream "demand"). Drawn at reset. The array shape is
  fixed, so U_{d,i} is indexed by (world, seed, day, SKU) and depends on nothing the agent does.
- The dynamics have no other randomness: lead times and shelf lives are deterministic.
- **Determinism.** The same world, seed and action sequence give a bit-identical trajectory
  (compared by a hash of the episode record), in float64 on CPU.
- The seed of an episode comes from `HARNESS_SEED` for registered runs and is logged in the episode
  record.

## 14. Interfaces

### 14.1 Gymnasium

- `reset(seed=..., options={"world": <world config>})` returns `(obs, info)`. `step(action)` returns
  `(obs, reward, terminated, truncated, info)`.
- Action space: `Dict(price=MultiDiscrete([8]*N), order=MultiDiscrete([Q_max+1]*N))`.
- `info` holds only `price_clipped` and `order_clipped` (N booleans each). Nothing hidden.
- Passes `gymnasium.utils.env_checker.check_env`.
- At evaluation the runner passes arms the observation only. Rewards stay with the runner. Learners
  see rewards during training on train worlds.
- Vectorised over SKUs in NumPy. Steps per second are measured by a registered smoke run (T2.3).

### 14.2 Text and tool wrapper (built in T2.7)

The wrapper renders the observation as text and parses replies into actions. Rules:

- **Same information.** Every field of section 10 is reachable as text, either in the daily message or
  through a read tool, and nothing else is. Values are exact: units as integers, prices to the cent,
  the allowed prices listed explicitly. A parity test parses the text back and compares it with the
  array observation, field by field.
- Field-level mapping (T2.7 documents it value by value and tests it):

  | Array field | Text |
  |---|---|
  | `weekday` | "Today is <weekday>." |
  | `cal_events`, `cal_snap` | A calendar for today and the next F-1 days, by weekday and offset, with the same event categories as the array, and SNAP days |
  | `order_fee`, `holding_rate` | Store terms, stated once per message |
  | `category`, `list_price`, `unit_cost`, `case_pack`, `lead_time`, `shelf_life`, `capacity` | A per-SKU line under a neutral label (S01..S50) and department |
  | `price_range` | The allowed prices for the SKU, in currency and as multipliers |
  | `on_hand`, `pipeline` | Units by age and units on order by days since ordered |
  | `sales_hist`, `price_hist`, `soldout_hist`, `spoiled_hist` | Daily rows for the last H days |

- The rules text (what lead times, case packs, FIFO spoilage and lost sales mean) may describe
  sections 3 and 6. It states no true parameter, no demand-model coefficient, no episode length and
  no store or item identity.
- Replies give, per SKU, a price from the allowed list and an order in whole cases. The parser maps
  the price to its grid index (an exact match to the cent) and passes indices and cases to `step`. A
  grid price outside the SKU's allowed range is clipped like an RL index; a price that is not one of
  the eight grid prices counts as unparseable. An unparseable or missing field gives that SKU
  "order 0, keep yesterday's price index"; a parsed order above Q_max is set to Q_max and then
  clipped like any other (D-0034). Every fallback and clip is counted.
- Tokens per simulated day are reported (T2.7). With H = 28 and N = 50 the history alone is
  5,600 numbers a day. How much of it goes in the daily message and how much behind a read tool is
  the context policy (protocol section 12, T4.2), not this spec, as long as all of it is reachable.

### 14.3 Episode record

`episode_record()` returns, per day and SKU: demand, sales, lost sales, write-offs, arrivals, orders
requested and placed, prices, clip flags, each reward term, cash, and the seed. It raises if called
before the episode is truncated. Metrics and the realism report (T2.10) read it; arms never do.

### 14.4 Privileged channels, for the bounds only

The model-oracle and the hindsight bound (T3.3) need more than the observation. They get it through
`privileged(kind)` and nowhere else:

- `kind="model"`: every true parameter of the world, including any shift factor; not the shocks.
- `kind="hindsight"`: the above plus the shock array U.

A call marks the episode as privileged in its record, so a privileged episode can never be scored as
an ordinary arm. The no-peek tests apply to every arm except these two, and the bounds' extra
information is stated in their reports.

## 15. Parameter table

The default is used in train, dev and test worlds unless the protocol makes the world generator vary
it. Whether train worlds randomise any operating parameter is T1.5's call (section 18).

### 15.1 Demand and prices: DATA (calibrated by T2.4)

M5 file names are those of the Kaggle data tab (`docs/data_licence_memo.md` S2). The guide calls the
sales file `sales_train.csv`; T2.1 checks which arrives. Fields are as listed in the guide's "The
dataset" section, read today. For FreshRetailNet-50K, "yes" means an equivalent field exists, "partial"
means it gives part of what is needed, "no" means the parameter would have to become an ASSUMPTION
by Hari's decision (D-0036).

| ID | Parameter | Label | M5 source (file: fields) | FreshRetailNet-50K equivalent |
|---|---|---|---|---|
| P10 | alpha_i, item-store demand level | DATA | `sales_train_evaluation.csv`: `d_1`..`d_1941` for the row (`item_id`, `store_id`) | Partial: `sale_amount` gives shape, but it is normalised "Multiplied by a specific coefficient", so the absolute level is unknown |
| P11 | beta_i, own-price elasticity (department-pooled, item shrinkage allowed) | DATA | `sell_prices.csv`: `sell_price` by (`store_id`, `item_id`, `wm_yr_wk`), joined to days by `calendar.csv` `wm_yr_wk`; pooled by `dept_id`. The guide says the weekly price is an "average across seven days" | Partial: `discount` ("1.0 means no discount") gives relative price only; `activity_flag` marks promotions |
| P12 | p_ref_i, regular (list) price | DATA | `sell_prices.csv` `sell_price`: modal weekly price of the item at the store over the R_ref weeks before the window starts (P08). Past only | No: no absolute price |
| P13 | w_{g,weekday}, weekday effects | DATA | `calendar.csv` `wday` (or `weekday`) with the daily sales | Yes: from `dt` |
| P14 | e_{g,e}, event effects | DATA | `calendar.csv` `event_name_1`, `event_type_1`, `event_name_2`, `event_type_2` | Partial: `holiday_flag` (unnamed holidays) |
| P15 | sigma_g, SNAP-day effect | DATA | `calendar.csv` `snap_CA`, `snap_TX`, `snap_WI`, matched to the store by `state_id` | No |
| P16 | tau_i, trend | DATA | Daily sales over `d_1`..`d_1941`, dated from 2011-01-29 (guide), with `calendar.csv` `date` | No: series are 90 days, shorter than one episode |
| P17 | k_i, negative-binomial size (dispersion) | DATA | Daily sales | No: normalised, non-integer sales do not identify count dispersion |
| P18 | pi_i, zero share, only if T2.4 adopts a zero-inflated or hurdle form | DATA | Daily sales | Partial, and better than M5 at the hard part: `stock_hour6_22_cnt` and `hours_stock_status` tell stockout zeros from demand zeros |
| P19 | m_lo,g, lowest allowed price multiplier | DATA | `sell_price` relative to the reference of P12, pooled by `dept_id`, lower quantile q_lo (P21), train stores and train years | Yes: `discount` |
| P20 | m_hi,g, highest allowed price multiplier | DATA | As P19, upper quantile q_hi | Partial: `discount` never exceeds 1.0, so m_hi would be 1.00 |
| P22 | mu_bar_i, chain-wide mean daily sales of the item (input to the case-pack rule) | DATA | Daily sales of the item, train stores and train years | No: normalised |

Censoring is not a parameter but it touches P10, P11, P17 and P18: M5 holds sales, not demand, and no
stock levels. T2.4 fits with and without suspect zero runs and carries the difference into the ranges
(lab-calibration). FreshRetailNet-50K's stock-status fields would help here, not with levels or price.

Under the FreshRetailNet-50K fallback, P12, P15, P16, P17 and P22 have no equivalent, P10 loses its
level, and the 180-day episode has no 180-day series behind it. Absolute prices, the order fee in
currency and the gross-margin rule would all need restating. That is a decision for Hari (data
licence memo, section 6), not something this spec or T2.4 does quietly.

### 15.2 Design values: ASSUMPTION

These shape the problem rather than describe the store. Their ranges are for sensitivity checks; the
transfer study does not vary them.

| ID | Parameter | Label | Default | Range | Why the default |
|---|---|---|---|---|---|
| P01 | N, SKUs per store | ASSUMPTION | 50 | 20 to 100 | Protocol section 2 [default] |
| P02 | T, episode days | ASSUMPTION | 180 | 90 to 365 | Protocol section 2 |
| P03 | W, prehistory days | ASSUMPTION | 28 | 14 to 56 | Four weeks fill every history and cover the longest lead time |
| P04 | H, history days in the observation | ASSUMPTION | 28 | 14 to 56, at most W | Four weekly cycles |
| P05 | F, calendar lookahead days | ASSUMPTION | 14 | 7 to 28, at least E | Longest true lead time (9) plus a few days of review |
| P06 | Price grid M | ASSUMPTION | 0.50, 0.60, ..., 1.00, 1.10, 1.20 (8 levels) | 5 to 12 levels within 0.40 to 1.30 | Ten-point steps; the data bounds P19, P20 decide which are allowed |
| P07 | Q_max, largest order in the action space, cases | ASSUMPTION | 64 | 32 to 128 | Must exceed what capacity allows on any day; T2.9 checks it never binds first |
| P08 | R_ref, weeks used for the regular price | ASSUMPTION | 26 | 8 to 52 | Long enough to see through a promotion, short enough to follow price changes |
| P21 | Quantiles q_lo, q_hi for the price bounds | ASSUMPTION | 0.01, 0.99 | 0.005 to 0.05; 0.95 to 0.995 | Drops data errors, keeps real promotions |
| P23 | beta_max, elasticity ceiling | ASSUMPTION | -0.2 | -0.5 to -0.05 | Every SKU must lose demand when its price rises (lab-calibration sanity check) |
| P24 | beta_min, elasticity floor | ASSUMPTION | -5.0 | -8.0 to -3.0 | Keeps demand at the lowest price within 2^5 = 32 times demand at list |

### 15.3 Operating parameters: ASSUMPTION, to be sourced by T2.5

M5 contains none of these (lab-calibration, "What the data cannot give"). None is cited today. T2.5
replaces a default with a cited value only by decision (D-0036). Defaults are round numbers chosen to
be plausible for a grocery store; they are not measurements.

| ID | Parameter | Label | Default | Range | Notes |
|---|---|---|---|---|---|
| P30 | Gross margin rate g by category (`cat_id`; the guide names Hobbies, Foods and Household) | ASSUMPTION | Foods 0.25; Household 0.30; Hobbies 0.35 | Foods 0.15 to 0.40; Household 0.20 to 0.45; Hobbies 0.20 to 0.50 | Unit cost c = (1 - g) x p_ref |
| P31 | r, annual holding cost rate on unit cost | ASSUMPTION | 0.25 | 0.10 to 0.40 | At these values, small beside the cost of spoilage for perishables |
| P32 | K, order fee per SKU order line, USD | ASSUMPTION | 0.25 | 0.00 to 1.00 | Per line, not per delivery (D-0035) |
| P33 | Case-pack grid | ASSUMPTION | 1, 2, 3, 4, 6, 8, 12, 16, 24 | Largest pack 12 to 48 | |
| P34 | kappa_pack, days of chain-wide mean sales per case | ASSUMPTION | 2.0 | 0.5 to 5.0 | pack_i = largest grid value not above max(1, kappa_pack x mu_bar_i). Uses a chain-wide statistic from train data, so a pack reveals nothing about a test window |
| P35 | Short shelf-life class, days | ASSUMPTION | 3 to 7 | Lower end 2 to 4; upper end 5 to 10 | |
| P36 | Medium shelf-life class, days | ASSUMPTION | 8 to 21 | Lower end 6 to 10; upper end 14 to 30 | 21 sets the 22 age bins (section 4) |
| P37 | Shares of shelf-life classes | ASSUMPTION | Foods: short 0.3, medium 0.3, non-perishable 0.4. Household and Hobbies: non-perishable | Foods: each share 0.1 to 0.6. Household, Hobbies: perishable share 0 to 0.1 | Each item's class, then its shelf life uniformly within the class, from a hash of `item_id`: the same item has the same shelf life in every world |
| P38 | Book lead time by class, days | ASSUMPTION | Short 1; medium 2; non-perishable 3 | Short 1 to 2; medium 1 to 4; non-perishable 2 to 7 | 7 sets the pipeline bins (section 4) |
| P39 | D_cap, capacity in days of prehistory mean sales | ASSUMPTION | 21 | 7 to 42 | Section 8 step 6 |
| P40 | n_min, smallest capacity in cases | ASSUMPTION | 2 | 1 to 4 | |
| P41 | J_init, days of cohorts on hand at day 0 | ASSUMPTION | 3 | 1 to 7 | Matters only for the first few days |

### 15.4 Transfer-study factors: ASSUMPTION, levels owned by the protocol

The levels are protocol section 8's current **[default]** values. T1.5 fixes them, from T2.4's and
T2.5's uncertainty. This spec fixes only how each one acts (section 12).

| ID | Factor | Label | Base | Protocol levels today |
|---|---|---|---|---|
| P50 | Elasticity scale s_b | ASSUMPTION | 1.0 | 0.5, 0.75, 1.25, 1.5, 2.0 |
| P51 | Demand-level shift s_D | ASSUMPTION | 0 | -40%, -20%, +20%, +40% |
| P52 | Lead-time shift d_L, days | ASSUMPTION | 0 | +1, +2 |
| P53 | Shelf-life divisor f_S | ASSUMPTION | 1.0 | 1.5, 2.0 (the protocol's "spoilage rate") |
| P54 | Unit-cost shift s_c | ASSUMPTION | 0 | +10%, +20% |

**Count: DATA 12 (P10 to P20, P22), CITED 0, ASSUMPTION 28 (P01 to P08, P21, P23, P24, P30 to P41,
P50 to P54); 40 in all.**

## 16. Invariants and properties for T2.2 to test

From this spec and `lab-sim-testing`. test-engineer writes the tests; this list says what they must
pin down.

1. Units conserved per SKU and day: on-hand(t+1, before arrivals) = on-hand(t, after arrivals) -
   sales - write-offs; and over the episode, arrivals = sales + write-offs + I_T - I_0.
2. Sales = min(demand, sellable on-hand), oldest cohort first; nothing sold at age S_true or more;
   write-offs only at age S_true - 1.
3. Arrivals on day t equal the order placed on day t - L_true (including the initial pipeline).
4. Cash identity of section 7 every day, and J = cash_T - cash_0 + sum_i c_i (I_T - I_0).
5. Bounds: prices are grid prices inside [lo_i, hi_i]; orders are whole cases, at most Q_max; IP after
   ordering and on-hand never exceed cap; nothing negative.
6. Daily revenue at most sum_i p_ref_i x M[hi_i] x cap_i.
7. Determinism: same world, seed and actions give the same episode-record hash.
8. Paired shocks: the shock array does not depend on actions; for a fixed shock, demand is
   non-increasing in price.
9. No peeking: changing shocks or parameters for days after t leaves every observation up to t, and
   every baseline's actions up to t, unchanged.
10. The observation's field set equals section 10, and `info` holds only the clip flags.
11. Shift visibility (section 11): cost-family observations equal the base world's for any actions;
    elasticity-family observations equal the base world's while every price is at list; at day 0 no
    field differs between a base world and its shift world except `sales_hist`, `on_hand`,
    `pipeline` and `capacity` (computed from the prehistory).
12. `episode_record()` raises before truncation; `privileged()` marks the record.
13. The parameter loader refuses a file with an unlabelled parameter, a DATA parameter without its
    data file and field, or an ASSUMPTION without a range (D-0036).
14. Test and shift worlds load only when `HARNESS_RUN_KIND` is `official`.
15. Gymnasium's environment checker passes; text-wrapper parity holds field by field.
16. Breaking the simulator on purpose (selling a spoiled unit, skipping holding cost, delivering a day
    early, valuing leftover stock at zero) turns at least one test red.

## 17. Limitations and modelling shortcuts

Each shortcut is marked in the code as `# shortcut: <the limit>, <when it matters>` and listed here.
The paper's limitations section repeats this list.

| # | Shortcut | When it matters |
|---|---|---|
| L1 | SKUs independent: no substitution or cross-price effects, no shared shelf, truck or budget, no fee per delivery (D-0035) | Policies whose real advantage would come from coordinating SKUs; markdowns that cannibalise neighbours; stockouts that send customers to a substitute |
| L2 | Lost sales carry no goodwill penalty and lose no future customers | Favours lean stock; a store that values availability would hold more |
| L3 | Demand has no memory: no reference-price effects, no stockpiling, no post-promotion dip, no menu cost; price changes are free and daily | Frequent price changes are not punished. The protocol reports price changes per week; prof-or's "would a retailer allow this price path" is answered from that |
| L4 | Elasticity is fitted from observational, seven-day-averaged weekly prices; not causal | Pricing results rest on a weakly identified parameter; the elasticity-scale family exists because of this |
| L5 | Calibrated from sales, not demand; M5 has no stock levels | Levels and dispersion may be biased low where stockouts hid demand |
| L6 | Demand shocks independent across SKUs and days given the parameters (no common store-day shock) unless T2.4 adds one | Understates the correlation of stockouts across SKUs and the variance of store profit |
| L7 | FIFO: customers take the oldest unit | Real shoppers often pick the freshest, which raises spoilage |
| L8 | Deterministic shelf life; every delivery arrives with its full shelf life | No variation in freshness at receipt |
| L9 | Deterministic lead times; every order delivered in full; no supplier failure | Safety-stock policies earn less than they would against variable supply |
| L10 | No intra-day timing: deliveries arrive before opening; one price per SKU per day | No intra-day markdowns |
| L11 | Prehistory assumed fully in stock, at list price, with no write-offs | The first H days of history are cleaner than a real store's |
| L12 | Leftover stock valued at unit cost whatever its remaining shelf life (D-0031) | An end-game that over-stocks perishables in the last days avoids spoilage it would otherwise incur; probed by T2.9 |
| L13 | Capacity bounds inventory position, not shelf space | Stricter than a real store; orders are clipped earlier than a backroom would require |
| L14 | Unit cost constant within an episode; no volume discounts, supplier-funded promotions or price changes | The FIFO cost-layer question never arises; would need revisiting if cost varied |
| L15 | On-hand known exactly: no shrink, theft, damage or inventory-record errors | Real records are wrong often enough to matter for replenishment |
| L16 | Margins, holding cost, order fee, case packs, shelf lives and lead times are assumptions (section 15.3) | Absolute profit levels; prof-or's "what happens if a cost doubles" is answered by sensitivity runs over the ranges |
| L17 | One store, no competitor, no weather | No competitive response to prices |
| L18 | No cash constraint (D-0033) | A policy could tie up working capital no store would finance |
| L19 | Shelf life assigned by item hash within assumed classes, since M5 items are anonymised | Which item is perishable is not known from the data |

What the paper may say about the data: "demand calibrated to public daily sales data from a large
retailer" (lab-calibration). Not "a simulator of Walmart", and not "validated against real store
operations". All results are simulated and are called that.

## 18. Cross-references and open items

Items this spec depends on that another task decides. Named here so the reviewer and the lead can
reconcile them.

| Item | Owner | What this spec assumes until then |
|---|---|---|
| N, T, world counts and splits, store and SKU selection rule | T1.5 (protocol sections 2, 3, 12), T2.4, T2.6 | N = 50, T = 180. The selection rule must keep SKUs with a price in every week of the window and its R_ref weeks, and windows must start at least W days and R_ref weeks after 2011-01-29 |
| Cash floor | T1.5 with prof-or (protocol section 2) | None (D-0033); the alternative is in section 9 |
| Fallback for invalid language-model actions | T1.5 (protocol sections 9, 12) | D-0034 |
| Shift families and levels | T1.5 (protocol section 8) | Mechanics in section 12; levels as in 15.4 |
| Whether train worlds randomise operating or demand parameters | T1.5, T2.6 | Defaults in every world; demand parameters drawn from T2.4's uncertainty. The spread must stay inside the shift levels or RQ3 tests interpolation |
| Which bound normalises the score | T1.5, T3.3 (protocol section 5) | Both bounds use section 14.4 |
| Context policy for language models | T1.5, T4.2 | Section 14.2: everything reachable, how much per message is theirs |
| Demand family, pooling, event granularity and leads, store-day shock | T2.4 | Section 5's form; E <= F |
| Sources for operating parameters | T2.5 | Section 15.3 assumptions |
| Whether M5 may be used | Hari, Q-020 (D-0026) | Section 15.1 names both data sets |

## 19. Against the closest simulators

As summarised in `docs/related_work.md` section 2 (T1.2). I did not re-read these sources for this
spec.

| Simulator | What it has that storegym does not | What storegym has that it does not |
|---|---|---|
| RetailBench (`zhang2026retailbench`) | Supplier choice, shelf assortment, reviews, news, a cash flow that can end the run; 96 products | A trained arm; held-out worlds; the agent sees sales, not demand; no cash floor by default |
| gym-invmgmt (`barati2026gyminvmgmt`) | Multiple echelons; RL, stochastic programming and an LP oracle already wired in | Prices as decisions; perishables; prompted language-model arms acting daily |
| StoreBench (`raghuvanshi2026storebench`) | A commerce backend with 29 merchant tools; supplier repricing and failures; market shocks | Calibration to public grocery sales; a model-oracle and a hindsight bound |
| Q-Store Gym (`hf2026qstoregym`) | Rider capacity and a quick-commerce setting | 50 SKUs over 180 days rather than 2 or 3 products over 24 to 60 steps; calibrated demand; held-out worlds |
