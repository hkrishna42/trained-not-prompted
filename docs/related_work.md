# Related work and novelty check (T1.2)

Author: literature-scout. Round 1 searches ran on the evening of 22 December 2026 (US Eastern),
about 01:00 to 01:30 UTC on 23 December. Round 2, answering the prof-advisor review
(`docs/reviews/task-T1.2__prof-advisor__r1.md`), added searches of operations-research venues,
Semantic Scholar, Crossref, OpenAlex and SSRN later the same evening. Every source in the tables
was opened that day; the "Read" column says how much of it. Citation keys refer to `./h ref add`
records in the ledger. Keys marked (T1.1) were recorded by the seed-verification task. I re-read
those sources myself for the facts used here, except where the row says otherwise. The answers to
the review are in `docs/review_responses/T1.2-round1.md`.

The aim of this search was to find the paper that has already done this work. I did not find a
single source that runs the whole experiment in `PLAN.md`: trained policies, prompted frontier
language models, practice and policy-as-code arms, and tuned heuristics, all in one store simulator
with joint pricing and ordering, scored on held-out worlds, with a controlled shift study. Each part
of it has been published somewhere, though, and some parts several times. The verdicts below say
which.

## 1. Verdicts on the research questions

| RQ | Verdict | In one line |
|---|---|---|
| 1. Gap closed by trained policies vs prompted frontier models vs tuned OR heuristics | **Partly done** | The finding that prompted LLMs fall short of simple rules in store simulators has been reported many times. Trained RL against OR methods is well established in inventory, including field deployments at Alibaba, JD.com and Amazon; those deployments are ordering only and have no LLM arm. Joint pricing and ordering of a single perishable item, our per-SKU problem, is a classical OR problem: structural results exist, and the best simple policy reported is base-stock with an age-threshold discount (Fadda et al. 2024; "Classical OR on the per-SKU problem" under RQ1). "Joint pricing and ordering" is new only relative to the RL papers. No source compares trained, prompted and tuned classical arms in one such store. |
| 2. Practice or policy-as-code vs prompting day by day | **Done as worded** (one vending business, held-out seeds of that business, no RL or tuned-heuristic arm) | shen2026vendingprograms runs this comparison: the same model live against its own practised program, for three author models; practice against cold agents; the sign depends on the author (Table IV). The narrower question it leaves open is stated in the RQ2 section below. Whether RQ2 is reworded in `PLAN.md` is for the lead and Hari. |
| 3. Change in each arm's advantage under simulator shift; break-even vs tuned heuristic | **Partly done** | The question "how wrong can the model be before it stops paying" is classical in OR pricing and inventory. Moderate misspecification is often found to cost little (Besbes and Zeevi 2015 and successors). Verma 2612.00913 Sec. 6.6 performs our planned operation at two perturbation levels per parameter family. I found no graded sweep, with results per level, that locates a break-even between a trained policy and a tuned heuristic, and none with LLM arms. |
| 4. Small open model RL-fine-tuned in the simulator vs its untrained self and larger prompted models | **Partly done** | "Beats its untrained self" is reported in a store-operations simulator and in inventory settings. "Beats larger prompted models" is reported only for bargaining and service workflows. In the store simulator, the trained model stays below a rule-based checklist. |

One of the four questions (RQ2) is done as worded. The other three are partly done. None is open.
Details and sources follow.

### RQ1: partly done

What exists:

- **Prompted LLMs against rules or privileged references in store-like simulators.** This has been
  done many times.
  - RetailBench (zhang2026retailbench (T1.1)): in Table 1 the privileged oracle-style rule policy
    ends at net worth 131,510.42 and the best LLM run at 24,350.98, with only two of seven models
    lasting 180 days (Sec. 4.2).
  - KiranaBench (arora2026kiranabench): the best average model earns about an eighth of a scripted
    shopkeeper's 30-day profit (Sec. 5.1).
  - AutoVend (shi2026autovend (T1.1)): four of five LLMs fall below a rule-based inventory baseline
    (abstract; Table 2).
  - StoreBench (raghuvanshi2026storebench): no model matches the scripted smart-triage policy on
    the short tasks (abstract).
  - CoffeeBench (sugiura2026coffeebench (T1.1)): three of eight models fall below a rule-based
    baseline (Sec. 1).
  - A GitHub study (gh2026bizshocks): every pure LLM arm falls below an informed base-stock rule
    with pricing (README).
- **The result depends on the harness.** In StoreBench's full-year run under a different harness
  (Claude Code), six of seven models score above the 0.764 smart-triage anchor, four of them at 0.966
  or higher (Sec. 6.3, Table 2). The finding that LLMs lose to rules is therefore not uniform. It
  changes with harness and horizon.
- **Trained RL against OR methods against an oracle, on an oracle-normalised score.** gym-invmgmt
  (barati2026gyminvmgmt (T1.1)) reports per cent of oracle profit over its 22-scenario core grid
  (Table 4; +- is cross-scenario SD). Each arm must be read with what it knows. Its "informed"
  variants receive the current scenario's demand parameters; its "blind" variants estimate demand
  from history (Sec. 3.1, 4.4). The naming convention: for OR and heuristic arms the plain name is
  blind and "-I" is informed; for RL arms the plain name is informed and "-B" is blind (Table 2).
  - **Informed arms** (Tables 4 and 5). Planners and heuristics:
    - stochastic planner MSSP-I 95;
    - Echelon base-stock 72;
    - (s,S) 71;
    - newsvendor 70;
    - deterministic planner DLP-I 58;
    - exponential smoothing 57.

    Learned (all RL arms with a plain name are informed, Table 2):
    - PPO-Transformer 75, which has no blind variant reported;
    - Residual 73;
    - ST-PPO 63;
    - PPO-MLP 62;
    - PPO-GNN 61;
    - SAC 40.
  - **Blind arms** (Tables 4 and 5). Planners and heuristics:
    - stochastic planner MSSP 66;
    - (s,S) 61;
    - Echelon base-stock 58;
    - newsvendor 56;
    - exponential smoothing 56;
    - deterministic planner DLP 49.

    Learned:
    - SAC-B 60 and Residual-B 58 (Table 5);
    - PPO-GNN-B and ST-PPO-B are not tabulated; the paper says they change "by roughly one point"
      from their informed versions (Sec. 4.4);
    - DAgger-B, an imitation policy, 53.
  - The paper gives no tuning procedure for any heuristic.
  - **Our arms map onto the blind set.** Our `heuristic`, `pto` and `ppo` see what a manager sees,
    not the world's true parameters (env_spec sec. 11). So they correspond to gym-invmgmt's blind
    arms. Our `pto`, a stochastic rolling-horizon planner (protocol 4.9, D-0086), is closest to blind MSSP. Our `oracle`,
    which knows the true parameters but not the shocks, corresponds to MSSP-I.
  - **Read that way, gym-invmgmt says three things:**
    - matched on information, the learned policies and the well-structured heuristics overlap:
      - blind: RL about 58-64 against heuristics 56-61;
      - informed: the best RL, 73-75, is 3-5 points above the best heuristics at 70-72, while the
        other RL variants score 40-63;
    - a stochastic planner that knows the demand parameters beats both by about 20 points;
    - among blind arms, the scenario-tree planner (66) leads and the certainty-equivalent planner
      (49) trails.
  - It does **not** say that a classical arm like ours beats every learned policy. I wrote that in
    rounds 1 and 2 by comparing an informed planner with learned policies; the G1 review (B2)
    caught it.
  - The setting is inventory only, with prices fixed. Its only LLM arm uses Qwen2.5-1.5B once per
    episode to set the parameters of a fixed controller.
- **RL against prompted LLMs in pricing only.** In repeated Bertrand duopolies
  (bichler2026pricecompetition, bichler2026adoptllmpricing), LLM pricing agents are compared with
  tuned PPO and online learners. There is no inventory.
- **Trained policies against tuned OR in inventory, including field deployments.** "Trained RL
  against tuned OR" is far more established than gym-invmgmt alone suggests:
  - **DeepStock** (xie2026deepstock; full text):
    - DRL with base-stock policy regularisation;
    - trained by simulating inventory dynamics on historical SKU trajectories;
    - deployed on Tmall for 100% of more than one million SKU-warehouse pairs by October 2025
      (deployment section);
    - the field comparisons are a DiD on a cherry-picked 10% pilot and a simulated counterfactual of
      the incumbent (Table 2).
  - **ORPR** (zhao2025orpr; full text):
    - OR-labelled pretraining then RL fine-tuning;
    - offline evaluation in a trace-driven simulator;
    - a 30-day JD.com field experiment on 331 SKUs, with a PSM-matched control and a DiD (Sec. 5,
      Tables 3-4).
  - **Structure-Informed DRL** (maggiar2025structure; full text):
    - Amazon authors; DirectBackprop DRL against known optima and heuristics on classical problems,
      including perishables;
    - an out-of-sample example on Favorita grocery demand (Sec. 5.5);
    - no deployment in that paper.
  - **Earlier work this line builds on:**
    - madeka2022deepinventory: a randomised 26-week field deployment at Amazon (Sec. 9.4,
      Table 2);
    - gijsbrechts2022drl: tuned A3C matches state-of-the-art heuristics on stationary problems
      (abstract only);
    - qi2023e2e: a JD.com field experiment, supervised rather than RL (abstract only);
    - vanderhaar2026spareparts: ASML spare parts; DRL insights were built into the incumbent
      algorithm (Sec. 6).
  - All of these decide order quantities only. None prices, and none has an LLM arm.
  - What they imply for the paper's motivation is discussed in "Simulator-trained policies in the
    field" under RQ3 and in section 5.
- **Joint pricing and replenishment with deep RL against heuristics, without LLMs.** See
  zheng2024dualagent. This strand is larger than one paper. OpenAlex returned, for example:
  - a DRL joint pricing-and-inventory paper for perishables (Complexity, 2021);
  - a DRL dynamic pricing and ordering paper for perishables (Applied Sciences, 2025);
  - a multi-agent RL paper on fresh-food inventory and markdowns (Transportation Research Part E,
    2026);
  - several SSRN preprints on fresh-product pricing and inventory.

  I saw these only as titles in search results and did not open them. None of the titles indicates
  an LLM arm.

#### Classical OR on the per-SKU problem (added for the G1 review, finding B1)

Under D-0035 and env_spec L1, our store is 50 independent single-item problems. Each one is joint
pricing and replenishment of one perishable item, with a deterministic shelf life, a lead time,
lost sales, case packs, an order fee per line, FIFO picking and one price per SKU per day from a
grid (env_spec L7, sec. 6, sec. 10). Rounds 1 and 2 never searched this strand; the log of the
search added for G1 is in sec. 6, round 3.

| Work | Setting | Structural result or best policy reported | Read |
|---|---|---|---|
| federgruen1999combined (OR 47(3):454-475) | Single item, price-dependent demand, backlogging | Characterises the optimal combined pricing-and-inventory strategy. The abstract does not state the form | Abstract only |
| chen2004coordinatingfinite (OR 52(6):887-896) | Single item, fixed plus variable order cost, backlogging | Additive demand: an (s, S, p) policy is optimal, with (s,S) ordering and price set by the inventory position. Not necessarily optimal for multiplicative-plus-additive demand | Abstract only |
| li2009perishablepricing (M&SOM 11(3):538-542) | Perishable, fixed lifetime, price-dependent demand, infinite horizon | Structure for a two-period lifetime; a **base-stock/list-price** heuristic for any fixed lifetime, shown effective | Abstract only |
| broekmeulen2009perishablebatch (C&OR 36(11):3013-3018) | From the title: perishable inventory with batch ordering, positive lead times and time-varying demand | Not read. Protocol 4.10 (D-0096) cites it as the source of its estimated-withdrawal ordering rule; I have not checked that attribution | Bibliographic record only (Crossref, Semantic Scholar, OpenAlex); no abstract, no open copy found |
| chen2013twoperiod (NRL 2013) | Two-period lifetime, FIFO and LIFO, backlogging | Structure of order and price decisions; bounds for FIFO | Abstract only |
| chen2014perishablepricing (OR 62(2):284-300) | Fixed lifetime, additive price-dependent demand, disposal, backlogging or lost sales | Monotonicity of the optimal pricing, ordering and disposal policy (L-natural concavity); bounds on order-up-to levels; an effective heuristic in stationary and nonstationary settings | Abstract only |
| bernstein2016leadtime (MS 2016) | Positive lead time, backorders | Myopic price as a function of inventory, plus base-stock on a "price-deflated" inventory position; near-optimal against an information-relaxation bound | Abstract only |
| chua2017discounting (IJPE 2017) | Two-period shelf life, no lead time | As summarised by Fadda et al. Sec. 2: the optimal discount is a threshold in old-unit inventory, and the order falls with old units | Unread; known only through Fadda et al. |
| feng2020lostsales (MS 2020) | Lost sales, general stochastic demand | Prices decreasing in post-order inventory lead to a **base-stock list-price** policy; boundary policies near-optimal | Abstract only |
| bu2022basestockperishable (MS) | Fixed lifetime, lost or backlogged, FIFO (extensions to LIFO) | Base-stock ordering asymptotically optimal; ordering only | Abstract only |
| keskin2022perishable (MS 2022) | Perishable, lost sales, unknown and drifting demand | Data-driven pricing and ordering with optimal regret; beats a supermarket chain's historical decisions | Abstract only |
| gioia2023perishable (C&OR 2023) | Perishables, discrete choice by price and age | Simulation-optimised base-stock-type ordering with weekday-adapted targets (Table 1); robustness to model error is named as future work | Full text |
| goyal2024lifoclearance (POMS 2024) | LIFO, age-sensitive demand | Joint ordering and clearance quantity; multi-index clearance policy | Abstract only |
| **fadda2024jointdiscount** (IFAC-PapersOnLine 58-19:427-432) | **Single perishable item, shelf life 5 or 7, lead time 1, batches of 6, discrete choice by price and age, no fixed order cost** | **BStr, base-stock with an age-threshold discount, is best of six policies. On average BStr beats plain base-stock by 8.8%, and base-stock with a constant age discount beats it by 2.4% (Sec. 5). Discounts fall in the last two or three days of shelf life** | **Full text** |
| hasiloglu2025perishable (C&OR 2025) | Two ages sold together, zero lead time | Order and old-unit price set dynamically from inventory beat static pricing policies | Part (abstract, Sec. 1-3, conclusion) |
| moshtagh2025shelfphases (TRE 2025) | Per-freshness prices, customer choice | Threshold production; each price non-increasing in inventory; three heuristics | Abstract only |
| bhatia2026markdown (arXiv 2026) | Joint ordering and markdown, cannibalisation | Early, inventory-based markdowns and successive markdowns raise revenue and cut waste | Part (abstract, implications, introduction) |
| qiao2021twoshelf (IEEE TASE) | Two shelves (new at list, old at a markdown), lost sales | One-period optimum applied myopically | Abstract only |
| felizardo2025hyperheuristic (arXiv 2025) | Multi-item perishable ordering | Tuning item by item beats one global setting; ordering only | Abstract only |

What this literature establishes:

- Optimal policies are known in structure for special cases: (s, S, p) with backlogging and
  additive demand; monotone structure for fixed-lifetime perishables.
- Base-stock ordering with a list price, or with a discount that depends on inventory, is the
  recurring near-optimal or best simple policy:
  - Li et al. 2009, Feng et al. 2020 and Bernstein et al. 2016 report it near-optimal or effective
    (abstracts);
  - Fadda et al. 2024 find it best in a perishable setting with lead time (full text).
- In the inventory papers of this strand, price is non-increasing in stock, and in particular in
  old stock (Chen, Pang and Pan; Feng et al.; Moshtagh et al.; Chua et al. via Fadda).
- This is a long literature on exactly our per-SKU problem. "Joint pricing and ordering" is a
  difference from DeepStock, ORPR and gym-invmgmt, which are ordering only, not a difference from
  OR.

**The strongest heuristic class this literature supports for a store like ours**

Per SKU: **base-stock ordering, (s, S) when the order fee matters, with an expiry-triggered
markdown.** I call it class H*. It is Fadda et al.'s BStr adapted to a store with one price per SKU
per day.

- **What it conditions on.** Only fields the observation carries (env_spec sec. 10):
  - on-hand by age (`on_hand`, N x A), so the units expiring within k days are known exactly;
  - the pipeline (`pipeline`);
  - book lead time, shelf life, case pack, capacity, list price and the allowed grid;
  - the weekday and the calendar lookahead;
  - recent sales, for a demand-rate estimate.

  No true parameter is used.
- **Ordering.**
  - Inventory position IP = on-hand of all ages plus pipeline (Fadda eq. 6).
  - If IP <= s_i, order up to S_i, rounded to whole case packs and capped by capacity. Pure
    base-stock is the case s_i = S_i - 1. A separate s_i is supported by the (s, S, p) result for
    a fixed order cost, which our order fee per line is (chen2004coordinatingfinite).
  - S_i may vary by weekday or calendar, as in Gioia et al. 2023 Table 1.
- **Pricing.**
  - Let E_i(k) be the on-hand units with residual shelf life at most k days.
  - For age bands k = 1..K: if E_i(k) > psi_{i,k}, set the price to the markdown level d_{i,k} on
    the allowed grid. If several bands trigger, take the deepest markdown among them.
  - Otherwise charge the base level p_i: list, or a tuned static grid level, which 4.1 already
    allows.
  - Price is then non-increasing in old stock, matching the structural results above.
  - An optional second trigger, a markdown when IP exceeds S_i by a margin, is the base-stock
    list-price idea (Zabel 1970, as Fadda et al. Sec. 4 describe it; Li et al.; Feng et al.).
- **Parameters per SKU.**
  - S_i, or seven weekday values;
  - s_i, only if the order fee matters;
  - p_i;
  - psi_{i,k} and d_{i,k} for k = 1..K.

  Fadda et al. use 1 + 2(SL - 1) parameters per item and find discounts used only in the last two or
  three days of life (Sec. 5), so K = 2 or 3 should suffice. Non-perishables (shelf life 0) keep
  base-stock or (s,S) with a static price and, at most, the stock-level trigger.
- **How it is tuned in the source.** Simulation-based optimisation per item: enumeration for small
  classes, and Bayesian optimisation with 50 + 100 evaluations for BStr (Fadda Sec. 5).
  felizardo2025hyperheuristic finds item-level tuning beats one global setting.

**Three things this does not settle, for protocol-author and prof-or:**

1. **Our store is harder for markdowns than Fadda's.** There, customers choose by price and age, and
   a discount targets old units. Here, picking is FIFO and there is one price per SKU per day, so a
   markdown discounts fresh units too and works only by raising total demand (env_spec L7, which
   already notes the bias against price-and-order policies). The class carries over; the size of
   Fadda's gain may not.
2. **Protocol 4.1 does not name the class.** `heuristic` is "per-SKU base-stock or (s,S) with
   newsvendor critical ratios that include spoilage, plus a price rule" that "can hold any allowed
   grid level as a static per-SKU price, as well as markdowns". It does not say what triggers a
   markdown. As written it neither includes nor excludes an age- or inventory-threshold trigger.
   Naming H* in 4.1, or a class that contains it, before the freeze would close the question of
   whether H2 tests PPO against a heuristic weak by construction. That wording is protocol-author's;
   the check that it matches this literature is prof-or's.
3. **Tuning budget.** Per-SKU tuning of 2K + 2 or more parameters for 50 SKUs is far beyond 30
   global attempts. Two options:
   - set the parameters from formulas: S_i from a critical-ratio quantile of demand over lead time
     plus review period, as 4.1's critical ratios already do; psi_{i,k} from expected sales over
     the remaining life; then tune a few shared multipliers;
   - or run a per-SKU inner search inside each attempt's store-day budget E.

   Which one is protocol-author's call. I note it because Fadda's gains come from per-item
   optimisation.

What I did not find: a trained policy, prompted frontier LLMs and tuned OR heuristics in the same
store simulator, with joint pricing and ordering, perishables and lead times, on held-out worlds,
normalised between naive and oracle.

The two nearest misses:

- **Q-Store Gym** (hf2026qstoregym), a hackathon space. It contains saved PPO models and a GPT-4o
  inference script, but reports no comparison between them, and its PPO is evaluated on the task it
  was trained on.
- **StoreBench.** It trains an LLM with GRPO, but compares it only with its own base model and with
  scripted anchors under a separate harness, not with the frontier models.

What this means for us:

- The paper cannot claim novelty for "LLMs lose to rules".
- It cannot claim novelty for "trained RL can beat incumbent OR in inventory": DeepStock and ORPR
  report that from the field, albeit against incumbents rather than tuned textbook heuristics.
- RQ1 is new only through the three-way comparison, with matched and logged tuning budgets, in a
  joint pricing-and-ordering store with LLM arms.
- It cannot claim novelty for joint pricing and ordering of perishables. That is a classical OR
  problem (next subsection).
- **The honest prior for H2.**
  - In gym-invmgmt, matched on information, RL and well-structured heuristics overlap; the best
    informed RL is 3-5 points above the best informed heuristic. An informed planner beats both by
    about 20 points.
  - In the field, DRL beats incumbents (DeepStock, ORPR, Madeka et al.).
  - In the classical single-item perishables literature, well-structured heuristics are reported as
    near-optimal or effective: Li et al. 2009, Chen, Pang and Pan 2014 and Bernstein et al. 2016
    (abstracts); Fadda et al. 2024 (full text).
  - So a tuned heuristic of the right class may tie or beat PPO in our store. Neither direction is
    implied by the literature.

### RQ2: done as worded (one vending business; no RL or tuned-heuristic arm)

- **shen2026vendingprograms** (7 December 2026) answers RQ2 as `PLAN.md` sec. 2 words it, in a
  vending business with purchasing, pricing and restocking, over 30 and 365 days.
  - Method: an author model practises on development seeds, writes `operator.py`, freezes it, and
    runs it on held-out seeds 1 to 5. Live agents get the same practice notes and program text.
  - Table IV (30 days, seeds 1-3). **Same model live against its own program:**
    - gpt-6-astra: live 7,352.24 euro against program 7,397.34;
    - Gemini: live 7,211.95 against program 7,168.45;
    - DeepSeek V4 Pro: live 3,947.65 against its C-best program 2,630.99, so the program loses.
  - Table IV. **Cross-model rows** (a cheaper live model, Flash, holding another author's playbook):
    - Program A (7,397.34) against live Flash with A's playbook (5,299.75) is the 40% gap I quoted
      in round 1. That Flash row includes a second attempt on seed 1 (Table IV footnote a).
    - Program C-best (2,630.99) against live Flash with C-best's playbook (4,225.29).
  - **Practice against cold:** live Flash rises from 2,374.25 cold to 4,225.29 or 5,299.75 with a
    playbook (Sec. IV-B).
  - Table V (365 days): the program is ahead in all three comparisons. The Gemini row is a single
    run on seed 1; the Flash rows use seeds 1-3.
  - The paper's own limits (Sec. VII):
    - the published live baselines are one run on one seed each;
    - several year-long rows are single runs;
    - the results concern "a known business with day-to-day variation". Seeds vary weather,
      discounts, demand noise and supplier incidents within one catalogue, supplier set and
      customer model.
  - There is no RL arm, no heuristic tuned under an equal budget, and no change of business. Its
    scripted reference reads true costs and price sensitivity from the simulator (Sec. II).
- **Inventory control, design time against run time:**
  - SabreAgent (liu2026sabreagent) uses an LLM only at design time and scores 0.6311 against 0.5380
    for the strongest published InventoryBench baseline. Nine of InventoryBench's ten published
    baselines consult an LLM every period (abstract, Sec. 1). Its ablations credit most of the gain
    to the OR core.
  - InvEvolve (huang2026invevolve), yang2026invpolicydesign and chen2026symbolicinv evolve policy
    code with LLMs and beat classical policies.
  - gym-invmgmt runs its LLM as "strategist, code as controller". It keeps direct per-period
    prompting only as a diagnostic, because of latency and action-format failures (Sec. 3, 5.1).
- **Reflection and carried-over notes:**
  - RetailBench includes a Reflection framework, but reports each model's best run across
    frameworks (Sec. 3.2), so the frameworks are not compared under control.
  - InventoryBench (baek2026inventorybench (T1.1)) carries memos across periods (Sec. 3.1).
  - AhaBench (cheng2026ahabench) tests whether experience becomes reusable insight, including over a
    simulated year of vending.

Verdict: **done as worded.** Here is what has been shown:

- Practice changes the picture: it lifts a cold live agent.
- Writing the policy as code changes the picture against prompting the same model day by day, and
  the sign depends on the author. Strong authors' programs match or beat their own live play; a
  weaker author's program loses to it.

This was shown for one vending business with pricing (shen2026vendingprograms) and, at design time
against per-period LLM agents, for ordering-only inventory (SabreAgent). Those results answer RQ2 as
worded. The round-1 list of residuals (grocery setting, matched budgets, an RL arm, the shift test)
was mostly RQ1 and RQ3 content counted twice, and I withdraw it as a reason for "partly done".

The narrower question Shen does not answer, stated so that it could come out either way:

> On held-out stores and windows, and in shifted worlds, rather than on new seeds of the business
> it practised in, does a practised or policy-as-code language-model arm close more or less of the
> naive-to-oracle gap than a PPO policy and a tuned heuristic given equal, logged tuning budgets?

Evidence that it could come out either way:

- Shen's own Table IV has a program losing to live play when the rules are weak.
- In gym-invmgmt (Tables 4-5), matched on information, learned policies and well-structured
  heuristics overlap.
- Programs written for one business may not survive a change of business. Shen tests only seeds
  of the same business (Sec. VII).

Rewording RQ2 in `PLAN.md` to this narrower question is a decision for the lead and Hari. This
document does not make it. The paper should cite shen2026vendingprograms as having answered the
question as originally worded.

### RQ3: partly done

Round 1 searched only ML and agent venues for this question, and the review was right that this was
the wrong place to stop. Round 2 searched operations-research journals (Management Science,
Operations Research, M&SOM, EJOR, IJPE, POMS) through Crossref, plus Semantic Scholar, OpenAlex and
SSRN; the log is in section 6. It also followed the papers citing Besbes and Zeevi (2015).

**Conceptual precedents.** These include pre-2024 work; it is the first thing an OR reviewer will
cite.

- **besbes2015sufficiency** (Management Science 61(4):723-739). I read the authors' 2013 working
  paper; the publisher and SSRN pages are behind bot checks.
  - The question is how much revenue a seller loses by pricing with a misspecified parametric
    demand model, measured against an oracle.
  - A linear-model semi-myopic policy still converges to the true optimal price and nearly
    maximises revenue (Sec. 1.2, Theorems 1-2).
  - Sec. 2.4, Table 1: the linear-based policy keeps a similar fraction of oracle revenue under
    well-specified linear demand and misspecified exponential and logit demand.
  - Sec. 5.1: a model with only one degree of freedom can converge to a suboptimal price or
    oscillate.
  - The policy keeps learning online and the misspecification is a change of demand family, not a
    graded level.
- **Successors found by citation chasing** (Semantic Scholar lists 246 citing papers; I filtered
  them by title):
  - nambiar2019misspecification (Management Science 2019, abstract only): misspecification
    correlates price with prediction error, biases elasticity estimates and leads to suboptimal
    prices; a random-price-shock algorithm is proposed as a remedy.
  - cohen2021simplerule (Management Science, abstract only): pricing as if demand were linear earns
    close to the full-information profit across many true demand curves.
  - Most of the 246 citing papers are online-learning pricing papers, not tests of frozen policies.
- **Misspecified models in inventory:**
  - bijvank2014orderupto (Operations Research 2014, abstract only): base-stock levels computed from
    a backorder model remain asymptotically optimal in the true lost-sales system, with a numerical
    test across a wide range of the lost-sales penalty.
  - inderfurth2015yield (IJPE 2015, abstract only): a counterexample. The penalty for misspecifying
    the yield model can be substantial.
- **razumovskiy2026ticket** (arXiv, 2026; full text): a frozen dynamic-programming pricing policy
  computed on a misspecified demand profile is scored against the oracle in the true world. The
  aggregate relative revenue loss is 0.42% over 1,215 cases (Table 1), and the worst error type
  costs 2.26% (Table 2).
- **The common message.** In pricing and inventory, a policy built on a moderately wrong model often
  loses little against the oracle. There are exceptions:
  - models with one degree of freedom (Besbes and Zeevi, Sec. 5.1);
  - some structural errors (Inderfurth et al.; Razumovskiy et al., Table 2).

  This is a strong prior for RQ3, discussed in section 5.

**Precedents for the operation RQ3 performs** (re-score frozen arms in perturbed worlds, compare
their advantage):

- **verma2026retailmerch (T1.1), Sec. 6.6.** This is the same operation our RQ3 plans: chosen plans
  are re-scored, without re-optimising, in deliberately wrong world models, and the arms' standing
  is compared.
  - The perturbations: elasticity halved or raised by half, and demand 20% below or above forecast.
    That is two levels per family besides the nominal world, so three levels per family counting
    nominal.
  - The joint planner's balanced reward (0.604 to 0.670) stays above the markdown engine's (0.577 to
    0.619) and the calendar cadence's (0.522 to 0.572) in every perturbed world.
  - The paper reports these as ranges across the four worlds, not per level.
  - Limits:
    - two levels per family, not a sweep;
    - one retailer and 11 weekly periods;
    - the "RL agent" is Monte Carlo rollout scoring over enumerated plans, with no learned policy
      (Sec. 3.3-3.4);
    - no LLM arm;
    - all outcomes are simulated (Sec. 6.1, 7).
  - I understated this precedent in round 1. It is the nearest published version of RQ3, and it
    found no break-even inside elasticity x0.5 to x1.5 and demand -20% to +20%.
- **gym-invmgmt (Sec. 4.1-4.3, Table 4).**
  - The RL checkpoints are trained with demand profile, goodwill, fulfilment mode and noise
    randomised at every episode reset (domain randomisation). The 22-scenario grid draws on the same
    regime types, so it is not a train-in-one, test-shifted protocol.
  - The imitation baseline DAgger-B scores about 95% of oracle under stationary demand and 33% under
    non-stationary demand (Sec. 4.3). The paper calls this sensitivity to distribution shift but
    does not state DAgger-B's training regime.
  - Regimes are categorical, not graded.
  - The +- figures in Table 4 are cross-scenario standard deviations, not seed intervals (table
    caption).
- **Shift precedents outside store operations:**
  - Learning to Sell (liu2026learningtosell) tests a trained LLM seller in unseen market
    structures (Table 2). This is bargaining.
  - StoreBench evaluates its GRPO policy on held-out tasks of at least twice the training length
    (Sec. 7).
  - InventoryBench builds instances to stress demand shifts (Sec. 4.1), comparing OR and LLM arms.
  - haines2026regime (abstract only) varies lead time under regime-switching demand.
  - gh2026bizshocks applies unannounced shocks within an episode.

  None of these trains in one simulator and tests along a controlled, graded misspecification of
  that simulator.

**Every work found that evaluates a frozen learned or heuristic policy at three or more graded
levels of a misspecified parameter** (the review's question 2):

| Work | Frozen policy | Misspecified parameter and levels | Per-level results? | Location | Read |
|---|---|---|---|---|---|
| verma2026retailmerch | Rollout planner's chosen plans; engine and cadence baselines | Elasticity x0.5, x1 (nominal), x1.5; demand -20%, 0, +20% | No: ranges across the four perturbed worlds | Sec. 6.6 | Full text |
| bijvank2014orderupto | Base-stock level computed from a backorder model | The model is misspecified (backorder for lost sales). The graded quantity is the true lost-sales penalty, "a wide spectrum" | Not checked | Numerical section (abstract) | Abstract only |
| razumovskiy2026ticket | DP pricing policy on a wrong demand profile | Five categorical feature errors per scenario; price sensitivity graded at three levels but correctly specified | By error type and regime | Tables 1-2, Sec. 3 | Full text |

Nothing else in what I read meets the criterion:

- besbes2015sufficiency has three demand families with a learning policy.
- cohen2021simplerule uses random demand curves (abstract only).
- gym-invmgmt has categorical regimes.
- Learning to Sell has six out-of-distribution configurations.
- brandimarte2022perishablerobust (SSRN 2022) has a title promising "robustness to consumer behavior
  misspecification" of base-stock rules for perishables. It is behind a bot check and **unread**. It
  is the most likely remaining precedent, and someone should read it before G1.

The queries that returned nothing closer are listed in section 6.

#### Simulator-trained policies in the field

`PLAN.md` sec. 1 says simulator-to-reality transfer is the risk "we cannot test". That is true of
this project, which has no store. It is not true of the field.

- **Simulator-trained inventory policies have been deployed and compared with incumbents in real
  operations:**
  - madeka2022deepinventory: randomised, 10K products, 26 weeks, inventory -12 +- 6% with revenue
    unchanged (Sec. 9.4, Table 2);
  - xie2026deepstock: Tmall, full deployment;
  - zhao2025orpr: JD.com, 30-day field experiment;
  - qi2023e2e: JD.com (abstract only).
- **None of them reports a gap between simulated and field performance for the same policy and
  period** (the review's question 4):
  - DeepStock reports offline results among DRL variants (Table 1) and field results against the
    incumbent. The April 2025 field comparison is itself against a simulated counterfactual of the
    incumbent (deployment section, Table 2).
  - ORPR reports offline simulator results and a field A/B with DiD (Sec. 4-5). Neither puts the
    same metric side by side for simulation and field.
- **All of them decide order quantities only.** Their simulators replay historical demand: ORPR
  says it uses trace-driven replay "to avoid the model misspecification risks inherent in parametric
  stochastic modeling" (App. A.3), and Madeka et al. convert historical data into a simulator
  (Sec. 4). DeepStock notes that real deployment differs from offline evaluation in stochastic
  review periods and lead times, and in true rather than inferred demand under stockouts.

How RQ3 should position itself against that evidence:

- Field results show that simulator-trained **ordering** policies can beat incumbents. Trace replay
  sidesteps most of the simulator-misspecification question for ordering.
- Trace replay cannot supply demand at prices a retailer never charged. A pricing policy needs a
  price-response model, and that is the part of a simulator that is misspecified and that none of
  these deployments tested.
- RQ3 is therefore not a substitute for field evidence. It is a controlled measurement of how much
  error in the parameters trace replay cannot provide (price sensitivity above all, also demand
  level, lead time, spoilage and costs) a trained pricing-and-ordering policy tolerates before a
  tuned heuristic catches up.
- The paper must cite the deployments and must not say that simulator-to-reality transfer of
  trained inventory policies is untested.

Verdict: **partly done.** The classical OR question of how much model misspecification costs has a
long literature that mostly finds moderate misspecification cheap. One retail paper (Verma Sec. 6.6)
performs our operation at two perturbation levels per family and finds no break-even. Field
deployments show simulator-trained ordering policies working. In all the venues I searched, I found
nothing that sweeps graded simulator misspecification per parameter family with results per level
and locates where a trained policy's advantage over a tuned heuristic disappears. Nothing found
includes prompted or programmatic LLM arms in such a sweep.

That is where RQ3's contribution would lie. Given the prior above, the most likely single outcome
is that no break-even appears inside a modest range. Section 5 deals with that.

### RQ4: partly done

- **StoreBench, Sec. 7 and Table 3.** GRPO with LoRA on Qwen3.5-27B, trained on five disjoint tasks,
  raises the held-out composite from 0.136 to 0.373 (paired gain +0.237, 95% CI +0.19 to +0.29). The
  trained model stays below the rule-based checklist on all eleven tasks. It is compared with
  anchors, not with the frontier models, because the harness differs.
- **Learning to Sell, Table 1.** RLVR on Qwen3-30B-A3B lifts reward from -0.329 to +0.407, above
  GPT-5.4-high-reasoning at +0.309. The horizon is seven bargaining turns, with no ordering.
- **tabacof2026smallnegotiate.** GRPO on Gemma 4 models from 2.3B to 31B. The gain over the base
  grows with size. The 12B seller scores above two frontier sellers, but its untrained base already
  does (abstract).
- **InvEvolve.** GRPO-trained GLM-4.7-Flash writes inventory policies; the success rate rises from
  43% to 83% (numerical section, Fig. 4).
- **ertel2026supplychainbench (README only).** Qwen3.5-4B with GRPO and LoRA in the beer game: 11.78
  to 38.42 on 16 held-out seeds.
- **SalesBench (mos2026salesbench).** An anonymous COLM-format manuscript in the GitHub repository
  Hamza-Mos/salesbench-prime, last updated 30 May 2026; I read the `.tex` source and
  `summary.json`. Qwen3.5-2B is trained with GRPO in an insurance-sales simulator and evaluated on
  a held-out 128-seed split. Per-lead conversion at 50 leads rises from 0.013 to 0.268, and reward
  from -0.039 to 0.316 (Table tab:matrix). In a single-episode external sweep, two frontier models
  score above it (GLM-5.1 0.508, Opus 4.7 0.504) and three below. The authors call that sweep not a
  controlled comparison (Table tab:apisweep). This is probably the "sales environment with a small
  trained model far ahead of its untrained base" in the seed notes. It is sales calls, not store
  operations.
- **li2026thinkingbox (T1.1 record; I read only its abstract).** RL fine-tuning in customer-service
  workflows, not store operations.
- **Unverified, not citable:** restock2026 (abstract only; see section 4) claims a lightweight LLM
  beats deep RL and closed-source LLMs on replenishment cost.
- **QStorePrice (hf2026qstoreprice).** It reports no measured result; its README says the
  before-and-after table is projected.

Verdict: partly done. "A small model RL-fine-tuned in a business simulator beats its untrained
self" is reported (StoreBench; also SalesBench for sales calls). "And beats much larger prompted
models" is reported for bargaining, not for store operations; SalesBench's uncontrolled sweep puts
two frontier models above its trained 2B model. The one store-operations case found (StoreBench)
leaves the trained model below a rule-based checklist.

## 2. Closest work

Columns as required by the task: what is simulated, whether agents are trained, baselines, horizon,
data. "Read" says what I opened on 22 Dec 2026. Full text means the arXiv HTML of the version
named, read in the sections cited.

| Work (key) | What is simulated | Agents trained? | Arms and baselines | Horizon | Data | What its tables show | Read |
|---|---|---|---|---|---|---|---|
| RetailBench, arXiv 2603.16453v3 (zhang2026retailbench, T1.1) | One supermarket: pricing, replenishment, supplier choice, shelf assortment, expiry, reviews, news, cash flow; 96 products in 20 categories (Sec. 3.1) | No | 7 prompted LLMs under ReAct, Reflection, Plan-and-Act, **best completed run per model** reported (Sec. 3.2, 4.1); privileged oracle-style rule policy, not optimal (App. A.4) | 180 days | Dominick's (Kilts Center) for products, prices, costs, traffic; reviews, news and parts of demand synthetic (Sec. 2.2, 8) | Table 1: oracle 131,510.42 net worth vs best LLM 24,350.98; 2 of 7 survive 180 days. Sec. 8: only prompting-based agents; learning-based adaptation named as future work | Full text v3. The seed's 2606.15862 is a withdrawn duplicate (abs page) |
| KiranaBench, 2610.22980v1 (arora2026kiranabench) | Indian general store; four staff roles played by LLM agents; stock, credit, spoilage, GST; multilingual suppliers | No | 4 open-weight LLMs; scripted shopkeeper, unmanaged shop, two further scripted shops (Sec. 5.1, App. H) | 30 days, 3 seeds | Demand calibrated to India's Household Consumption Expenditure Survey (abstract, App. I) | Sec. 5.1: scripted shopkeeper Rs 1,03,434; best average model about an eighth of it; two models below the unmanaged shop | Full text |
| AutoVend, 2610.36980v2 (shi2026autovend, T1.1) | 20 vending machines, 5 site types, shared warehouse, procurement lead times, paid restock visits, expiry | No | 5 prompted LLMs, 3 runs each; rule-based inventory-control baseline | 180 days | Records of a commercial vending operator; demand model validated on held-out weeks (Sec. 3, Fig. 3) | Abstract and Table 2: four of five LLMs below the rule baseline | Full text |
| StoreBench, 2610.10942v2 (raghuvanshi2026storebench) | Online apparel store on a commerce backend; 29 merchant tools; suppliers reprice and fail; market shocks | **Yes**: GRPO+LoRA on Qwen3.5-27B (Sec. 7) | 7 frontier LLMs; scripted anchor policies incl. smart triage and a rule-based checklist; human experts | 11 tasks of 30-45 days, plus a 365-day task | Not checked; full environment withheld (abstract) | Abstract: best model passes 49% of cells vs heuristic 97%. Table 2: under a different harness six of seven models exceed the 0.764 anchor over a year. Table 3: trained 0.373 vs base 0.136 on held-out tasks, below the checklist on all 11 | Full text, Sec. 5-8 |
| gym-invmgmt, 2605.11355v1 (barati2026gyminvmgmt, T1.1) | Multi-echelon inventory (OR-Gym lineage); prices are fixed parameters, not decisions | **Yes**: PPO (MLP, GNN, Transformer), SAC, residual RL, imitation | Non-causal LP oracle; stochastic programming; newsvendor and base-stock heuristics; Qwen2.5-1.5B as a once-per-episode policy-parameter setter | 30-period episodes (per T1.1); 22-scenario core grid | Synthetic demand plus one 30-day M5 item-store trace | Table 4: % of oracle. Informed arms (given the scenario's demand parameters): MSSP-I 95, PPO-Transformer 75, Residual 73, Echelon-I 72. Blind arms: MSSP 66, (s,S) 61, Echelon 58, newsvendor 56, DLP 49; blind RL in Table 5: SAC-B 60, Residual-B 58. LLM-Policy-C 60. MSSP-I is an informed planner, the analogue of our `oracle`, not of our heuristic. +- is cross-scenario SD, not a seed interval. RL checkpoints are trained with demand regimes randomised at reset, so the grid is not a train-in-one, test-shifted protocol (Sec. 4.1). DAgger-B 95 stationary vs 33 non-stationary, which the paper calls distribution shift without stating DAgger-B's training regime (Sec. 4.3) | Full text |
| InventoryBench, 2602.12631v2 (baek2026inventorybench, T1.1) | Single-product multi-period ordering, demand shifts, uncertain lead times; 1,320 instances | No | OR capped base-stock; prompted LLM (Gemini 3 Flash, Grok 4.1 Fast, GPT-5 Mini); OR and LLM hybrids; classroom humans | Per instance; H&M instances 47 weeks | 720 synthetic, 600 from H&M sales | Table 1(a): OR 0.445, LLM 0.494, OR-to-LLM 0.538, LLM-to-OR 0.501 (Gemini 3 Flash) | Full text, Sec. 1-4 |
| Retail Merchandise Planning, 2612.00913v1 (verma2026retailmerch, T1.1) | One apparel e-commerce retailer: forecast commitment, markdown, replenishment as one joint plan | **No trained policy**: Monte Carlo rollouts with CVaR values and a softmax over enumerated plans (Sec. 3.3-3.4) | Retailer's calendar cadence; siloed engine plan; hand-off | 11 weekly periods | Live retailer inputs; outcomes simulated, 100 scenarios to choose, 100 to score (Sec. 6.1) | Table 3: margin index 148 vs engine 100. Sec. 6.6: advantage holds in four misspecified worlds | Full text |
| Turning Agent Experience into Programs, 2612.10154v1 (shen2026vendingprograms) | Prosus Vending Bench: six machines, purchasing, pricing, restocking, supplier events | No (LLM-written programs, not trained) | Live LLM agents cold or with playbooks; programs written after practice; one-run programs and hybrids; scripted reference with privileged parameters | 30 and 365 days | Synthetic open benchmark (prosus2026vendingbench) | Tables IV-V as in RQ2 above | Full text |
| Learning to Sell, 2609.33289v2 (liu2026learningtosell) | One seller bargaining with many buyers over substitutable items; turn budget | **Yes**: RLVR on Qwen3-30B-A3B | Untrained base; GPT-5.4 (two efforts), DeepSeek-V4, Kimi-K2.6 | T=7 turns in-distribution (Table 1) | 6,500 products from marketplace listings (Sec. 1) | Table 1: reward -0.329 base to +0.407 trained; GPT-5.4-high +0.309 | Full text, Sec. 1, 5, 7 |
| Dual-agent DRL for pricing and replenishment, 2410.21109v1 (zheng2024dualagent) | Joint dynamic pricing and replenishment at different decision frequencies | **Yes**: fast-slow dual-agent DRL | Heuristics incl. base-stock list price (Sec. 3.8); no LLM | Not extracted | Demand learner trained on market data | Abstract: effective in single- and multi-product cases; numbers not extracted | Abstract and Sec. 1, 3.8 |
| CoffeeBench, 2606.16613v2 (sugiura2026coffeebench, T1.1) | Six-firm coffee supply chain; trade, trade credit, perishable stock | No | 8 LLMs, one roaster each vs a fixed background model; rule-based baseline | 90 days | Synthetic | Sec. 1: three of eight models below the rule-based baseline | Abstract and Sec. 1-2 |
| EcoGym, 2602.09514v3 (hu2026ecogym) | Vending (procurement with lead time, pricing), freelance, operations | No | 11 prompted LLMs; human-baseline diagnostics | 365-day loops | Synthetic (elastic logit demand, App. B.1) | Abstract: no model dominates across the three settings | Abstract, Sec. 3-4 |
| MerchantBench, 2607.28956v2 (shi2026merchantbench) | Seller-side e-commerce: sourcing, listing, pricing, cash, delayed order outcomes | No | 8 LLMs under 2 frameworks, 48 runs; human participants | 365 days | 98,843 real product records | Abstract: best LLM 27.3% of human mean final net assets | Abstract, Sec. 1 |
| E-Commerce Bench, 2608.30730v1 (fan2026ecommercebench) | Several online stores: negotiation, fulfilment, returns, cash | No | 18 frontier LLMs; no operating baseline found | 365 days | Product and supplier data from a real platform | Abstract: best model grows 100,000 to 1,431,425 yuan | Abstract, Sec. 1-2 |
| Vending-Bench, 2502.15840v1 (backlund2025vendingbench, T1.1) | One vending machine: ordering, pricing, daily fee | No | Prompted LLMs; one human baseline (Sec. 2.5) | Runs capped at 2,000 messages, so days vary (Sec. 3.2) | Synthetic | Abstract: high variance, all models have runs that derail | Abstract, Sec. 2-3. Vending-Bench 2 retired after a December 2026 exploit; Vending-Bench 3 is LLM-only (andonlabs2025vendingbench2, andonlabs2026vendingbench3, T1.1; I saw both pages only through the fetch tool's summary) |
| llm-business-shocks-sim, GitHub (gh2026bizshocks) | Retail inventory and pricing; unannounced demand and delivery shocks | No | 6 prompted LLM arms (4 models); transparent heuristics; exact MIP oracle | Not stated in the README section read | UCI Online Retail II demand | README, Report 4: informed base-stock with pricing about 78% of the oracle's contribution; pure LLM arms about 25-72% | README only; manuscript withheld |
| Q-Store Gym, Hugging Face Space (hf2026qstoregym) | Quick-commerce dark store: pricing multipliers, sourcing with lead time, perishable write-offs, rider capacity | **Yes**: SB3 PPO, one model per task, saved files | Deterministic fallback policy; a GPT-4o inference script | 24-60 steps; 2-3 products per task (tasks.py) | Synthetic | README reports only fallback scores; no PPO or LLM result reported | README, file list, four source files read as text (not run) |
| SupplyChainBench, GitHub (ertel2026supplychainbench) | Beer-game wholesaler, demand law hidden | **Yes**: GRPO+LoRA on Qwen3.5-4B | Untrained base; adaptive base-stock reference | 36 weeks | Synthetic | README: 11.78 to 38.42 on 16 held-out seeds | README only |
| SabreAgent, 2609.19760v2 (liu2026sabreagent) | InventoryBench lost-sales ordering | No (LLM at design time) | Published InventoryBench baselines, 9 of 10 per-period LLM | InventoryBench instances | As InventoryBench | Abstract: 0.6311 vs 0.5380 strongest published baseline | Abstract, Sec. 1-3 |
| DeepStock, 2603.19621v2 (xie2026deepstock) | E-commerce replenishment at Tmall; review periods and lead times per SKU | **Yes**: DDPG, PPO and differentiable-simulator DRL with base-stock regularisation | Unregularised DRL variants; incumbent DRL or predict-then-optimise in the field | 90-day training trajectories; field periods of months | Alibaba historical trajectories (offline); live operations (field) | Table 1: offline variants. Deployment section, Table 2: field turnover cut without a stockout change, against a simulated incumbent counterfactual; full deployment by Oct 2025. No pricing, no LLM | Full text |
| ORPR, 2512.19001v2 (zhao2025orpr) | JD.com multi-DC replenishment | **Yes**: OR-labelled pretraining, then RL fine-tuning (RLOO) | JD.com current algorithm; other learning baselines offline | 30-day field experiment | Trace-driven replay of JD.com history (App. A.3); live operations | Tables 3-4: -5.27 turnover days, +2.29% in-stock, -29.95% holding cost vs a PSM-matched control; DiD vs Sept 2024. No pricing, no LLM | Full text, Sec. 1, 5, App. A.3 |
| Structure-Informed DRL, 2507.22040v1 (maggiar2025structure) | Classical inventory problems incl. lost sales with lead time, perishables, dual sourcing | **Yes**: DirectBackprop DRL, structure-informed network | Known optimal policies and heuristics; predict-then-optimise | Not extracted | Synthetic; Favorita grocery demand traces for one example (Sec. 5.5) | Competitive with or better than benchmarks (abstract); no deployment in this paper | Abstract, Sec. 2, 5.5 |
| InvEvolve, 2605.00369v4 (huang2026invevolve) | Inventory policy generation under non-stationary demand | **Yes**: GRPO on GLM-4.7-Flash as a policy-code generator | Classical and deep-learning inventory methods; base model | Not extracted | Synthetic (47 seed datasets) and real retail data | Success rate 43% base vs 83% trained (numerical section, Fig. 4) | Abstract, Sec. 2, numerical section |

## 3. Adjacent work (read, judged not as close)

- **LLM-designed inventory policies:**
  - yang2026invpolicydesign: LLM-proposed policy classes tuned by a solver. Cost reduction against
    optimised base-stock rises from 17.5% to 30.0% over ten generations (abstract).
  - chen2026symbolicinv: symbolic templates over 15,600 instances.
  - Both are ordering only, with no RL arm.
- **LLM agents in inventory without training.** zhao2025aimbench measures behavioural biases from
  the newsvendor to the beer game. An expanded anonymous version is an ICLR 2027 submission
  (OpenReview VN1usGAN5H, abstract seen through the search API).
- **Pricing games, LLM against RL:** bichler2026pricecompetition and bichler2026adoptllmpricing
  (repeated Bertrand duopolies; pricing only).
- **RL fine-tuning of small LLMs in bargaining:** tabacof2026smallnegotiate.
- **Experience reuse:** cheng2026ahabench (AhaBench).
- **RL for retail promotions:** xia2024retailpromo, using the RetailSynth customer simulator; see
  also xia2023retailsynth (T1.1). Coupons only, no inventory, no LLM.
- **RL inventory control under regime-switching demand:** haines2026regime. Abstract only;
  recorded as unverified.
- **Agent Behavior as Code**, arXiv 2610.04824 (Qi et al.). I read the abstract. It compares a
  program-specified agent with a model-matched neural agent on general benchmarks, not operations.
  It is cited by shen2026vendingprograms as the closest same-practice comparison. Not recorded as a
  citation.

## 4. Leads screened and excluded, or only partly checked

- **ReStock** (OpenReview tqhxBIc3hK, ACL ARR 2026 October submission). The search API gave the
  title and abstract. The forum page and the notes endpoint returned a browser-verification
  challenge, which I did not try to get past. The abstract claims a lightweight LLM beats classical
  policies, deep RL baselines and strong closed-source LLMs on real e-commerce replenishment cost.
  This could bear on RQ1 and RQ4, but I could not check a single table. It is recorded as
  `restock2026`, verified no, and is not citable. Someone with OpenReview access should read it
  before G1.
- **Round 2, behind bot checks and unread:**
  - SSRN abstract pages (Cloudflare "Just a moment" page, HTTP 403);
  - the INFORMS publisher page for Besbes and Zeevi (same);
  - therefore brandimarte2022perishablerobust, which has no other open copy.

  I did not try to get past any of them. The OR-journal items marked "abstract only" were read
  through the Crossref and OpenAlex records.
- **Leads from the coordinator (T1.3 naming search):**
  - **Q-Store Gym** is included in section 2.
  - **QStorePrice** and its trainer space: no measured results (section 1, RQ4).
  - **BazaarBATNA** (Hugging Face space PayMyBills/BazaarBATNA): a buyer haggling with a rule-based
    seller; its README says "LLM-as-agent (frozen model, no training)". It is negotiation, not store
    operations. Excluded.
  - **wdwd720/ROBOT-AUTOPILOT**, which calls itself "StoreGym": robot task training for shelf
    restocking (README). Out of scope here; it is a name collision for T1.3.
  - **Other retail environments from the same April 2026 OpenEnv hackathon.** The Hugging Face API
    returned 20 OpenEnv-tagged spaces for the retail keywords. I profiled the READMEs of 12 of them:
    - Maverick006/darkstore-inbound
    - prasanthdj8/retail-inventory-openenv
    - bhaveshachhada/retail_replenish
    - VishalTheHuman/Dark-Stores-Environment
    - Varad36/retail_supply_env
    - RaoAditya/StoreManager
    - Code-Father/store
    - hard007ik/ShopManagerEng
    - royal-mohammed-zaid/retail-env
    - Dhyyeeyy/perishable-inventory-env
    - saketh1201/inventory_env
    - MASTER1910/inventory-expiry-env

    None of these READMEs reports a trained agent or a comparison of trained and prompted agents.
    They report LLM baseline scores. This was a README-level screen, not a full read.
- **Leads from the coordinator (T1.1 notes):**
  - 2612.10154, SabreAgent, StoreBench, 2612.00913 and the RetailBench ID are all covered above.
    One correction to the lead: 2612.00913's misspecification test (Sec. 6.6) bears on RQ3, not RQ2.
  - arXiv 2610.06204 is tabacof2026smallnegotiate (section 3).
  - ProsusAI/vending-bench is prosus2026vendingbench, the environment behind
    shen2026vendingprograms.
  - The Vending-Bench 2 retirement and Vending-Bench 3 are noted in the Vending-Bench row.
- **Out of scope:**
  - ysapenov/retailbench-agents: text-to-SQL agents on TPC-DS.
  - Vars791/RetailBench: SQL questions.
  - Hamza-Mos/salesbench-prime: its README reports no results, but the repository holds the
    SalesBench manuscript (mos2026salesbench, section 1 RQ4), opened on the integrity-auditor's lead.
  - zhaoruizhi/salesbench: a multimodal VQA benchmark on marketing videos (README).
  - blobfishai/sales-agent-simulation (SalesBench-100): deterministic B2B sales and RevOps tool tasks
    across CRM systems; no store operations, no trained agents in the README.
  - DrobyshevDev/decisionrl: an RL library for operations with OR baselines and no LLM arm (README
    skimmed).
  - emb-ai/RoboBenchMart: robots.
- **Seen only as arXiv abstracts in search results; no RL-trained arm indicated:**
  - Business Arena 2608.08621
  - ERPBench 2609.04667
  - Market-Bench 2604.05523
  - YC-Bench 2604.01212
  - OutfitterBench 2611.17933
  - EnterpriseBench 2609.37658
  - CFO benchmark 2603.23638
  - LemonadeBench 2602.13209
  - AI Playing Business Games 2509.26331
  - typhoon-warning ordering agents 2611.39259

  These are not recorded as citations. If a reviewer wants certainty that none trains agents, these
  are the ones to open.
- **Abstract seen, not opened, possibly relevant to RQ4:**
  - Decision-Focused RL for LLM Post-Training 2611.25597: post-trains LLMs to predict optimisation
    parameters with regret as the reward.
  - AIGP 2606.26787: LLM e-commerce pricing with an offline-RL value estimator.

  Neither is a store simulator with trained-versus-prompted arms on the evidence of the abstract.

## 5. What this means for positioning (for the advisor and the lead)

1. **Claims the paper must not make:**
   - first to show prompted LLMs fall short of rules in store simulations (RetailBench, KiranaBench,
     AutoVend, StoreBench, CoffeeBench);
   - first to compare an LLM acting live with the same LLM writing the policy as code, or first to
     show practice helps (shen2026vendingprograms answers RQ2 as worded; also SabreAgent and
     gym-invmgmt);
   - first to show trained RL can beat incumbent inventory methods, or that simulator-trained
     inventory policies transfer to real operations (DeepStock, ORPR, Madeka et al.);
   - that simulator-to-reality transfer of trained inventory policies is untested;
   - first to RL-fine-tune a small model in a business simulator (StoreBench, SalesBench,
     SupplyChainBench, InvEvolve);
   - first to ask how much model misspecification costs a pricing or inventory policy (Besbes and
     Zeevi and the OR literature around it);
   - that joint pricing and ordering of a perishable item is new, or that our heuristic class is
     new (RQ1, "Classical OR on the per-SKU problem").
   - that a classical arm "beats every learned policy" in gym-invmgmt. Its 95% arm is an informed
     planner (RQ1).
2. **What the paper rests on if RQ2 is done.**
   - `PLAN.md` sec. 2 says questions 2 and 3 are "what make it worth reading", and sec. 10 says to
     reposition around them if scooped. With RQ2 done as worded, the paper rests on two things:
     - **RQ3**, the graded shift study;
     - **the RL arm of RQ1**: a trained pricing-and-ordering policy against prompted frontier LLMs
       and tuned heuristics under matched, logged budgets, on held-out stores and windows.
   - The practice and policy-as-code arms stay valuable as strong, fair LLM baselines and as a
     replication of shen2026vendingprograms in a new business. They are no longer a headline
     contribution unless the narrower question in the RQ2 section is adopted.
   - Rewording RQ2 is for the lead and Hari.
3. **What the paper is if the RL arm loses.**
   - The literature makes this a live possibility, though it does not predict it:
     - in gym-invmgmt, matched on information, learned policies and well-structured heuristics
       overlap (Tables 4-5; blind RL about 58-64 against blind heuristics 56-61). The 95% arm is an
       informed planner, the analogue of our `oracle`, so it is not evidence about our heuristic;
     - in the classical single-item perishables literature, base-stock with list price or with a
       threshold discount is reported as effective or best among the simple policies tested (RQ1,
       "Classical OR on the per-SKU problem").
   - StoreBench's trained model, which stays below a rule-based checklist on all eleven tasks
     (Sec. 7), is a GRPO-fine-tuned 27B language model, not a policy network. It bears on RQ4 and
     H5, not on whether PPO beats a tuned heuristic. Rounds 1 and 2 cited it here; that was wrong.
   - If the tuned heuristic or the planner beats PPO in the base world, RQ1 becomes the negative
     finding `PLAN.md` already promises to publish: in a joint pricing-and-ordering store, under
     equal budgets, training does not pay over tuning, and prompted LLMs trail both or not. The
     title must change.
   - RQ3 then changes meaning. The break-even against the heuristic is undefined at zero shift,
     because there is no advantage to lose. The shift curves become a robustness comparison of the
     arms, which is still worth reporting but weaker.
4. **Prior that no break-even appears in a modest range, as an outcome T1.5 must fix in advance.**
   - The evidence:
     - Verma's planner keeps its edge at elasticity x0.5 to x1.5 and demand -20% to +20% (Sec. 6.6);
     - besbes2015sufficiency and cohen2021simplerule find that simple misspecified models often lose
       little near the optimum;
     - bijvank2014orderupto finds base-stock levels from the wrong model robust.

     Together these are a real prior that a trained policy's advantage over a tuned heuristic does
     not vanish inside a modest shift range. The heuristic is also misspecified and may degrade just
     as gently.
   - I recommend that the protocol (T1.5) fix, before any test run:
     - **(a) The sweep range per parameter family**, wide enough that the oracle's optimal policy
       changes qualitatively inside it. An example is price sensitivity crossing the point where
       markdowns stop paying. Verma's Table 2 marks inelastic styles, where cuts lose revenue, as a
       distinct case. The extremes should be set from the calibration's uncertainty for each family,
       not chosen after seeing any outcome. This document does not propose numeric values: they
       depend on T2.4's fitted intervals.
     - **(b) The outcome categories and the wording for each:**
       - break-even found at shift s;
       - no break-even within the pre-registered range;
       - no advantage at zero shift, so the break-even is undefined;
       - non-monotone.
     - **(c) The sentence the paper uses if no break-even appears.** It would read: within the
       pre-registered range of misspecification for each family, the trained policy's advantage over
       the tuned heuristic did not disappear. The paper would add that this bounds the simulator
       error the finding tolerates only within that range, and says nothing about larger errors or
       real stores.
   - The review's question 3 asks what range would make a break-even observable. My answer is (a).
     A range that only spans "plausible calibration error" is likely to show none, and the protocol
     should say in advance that this is an acceptable finding.
5. **Who changes what they do because of RQ3.**
   - The decision RQ3 informs is the one a retailer's analytics team, or a vendor building retail
     simulators, faces before training: is our simulator accurate enough, in price sensitivity
     above all, for a trained pricing-and-ordering policy to beat a tuned heuristic, or should we
     tune the heuristic and stop?
   - It also tells a simulator builder where calibration effort matters, by showing which parameter
     families move the break-even most.
   - It does not tell a retailer whether a trained policy will work in its real store. The field
     deployments in the RQ3 section are the evidence for that, and only for ordering.
6. **What a sim-to-sim study adds over the field deployments** (the review's major point).
   - The deployments show that simulator-trained ordering policies can beat incumbents. Their
     simulators replay demand history, which avoids demand-model misspecification for ordering.
   - What they cannot show is how much price-response error a trained pricing policy tolerates,
     because history contains no demand at prices never charged. RQ3 measures exactly that,
     cheaply, with graded and controlled errors, and alongside LLM arms. The paper should say so and
     cite the deployments.
7. **RetailBench is the closest simulator to ours** (single supermarket, 180 days, grounded in
   public grocery data). Its code is on GitHub under MIT (repository API, 22 Dec 2026). Its
   reporting rule (best completed run per model) differs from our pre-registered all-seeds
   reporting. That difference is worth stating in the paper.

## 6. Search log

All searches were run on 22 December 2026, US Eastern evening (23 December UTC). Result counts
are as returned at that time.

**arXiv** (export API, `https://export.arxiv.org/api/query`). Every query had
`AND submittedDate:[202401010000 TO 202612312359]` appended and was sorted by relevance; up to 40
or 60 results listed per query. The format is query | total hits.

1. all:"reinforcement learning" AND all:retail AND all:pricing AND all:inventory | 2
2. all:"reinforcement learning" AND all:retail AND all:inventory | 6
3. all:"reinforcement learning" AND all:"dynamic pricing" AND all:inventory | 4
4. all:"reinforcement learning" AND all:perishable AND all:pricing | 2
5. all:"language model" AND all:inventory AND all:"reinforcement learning" | 12
6. all:"language model" AND all:inventory AND all:benchmark | 63
7. all:"language model" AND all:retail AND all:simulator | 27
8. all:"LLM" AND all:supermarket | 9
9. all:"LLM" AND all:"inventory management" | 11
10. all:"LLM agents" AND all:"long-horizon" AND all:business | 15
11. all:vending AND all:benchmark | 8
12. all:"large language model" AND all:"dynamic pricing" | 6
13. all:"store" AND all:simulator AND all:"reinforcement learning" AND all:demand | 2
14. all:"supply chain" AND all:"language model" AND all:"reinforcement learning" | 8
15. all:gymnasium AND all:inventory | 2
16. all:"inventory" AND all:"PPO" AND all:"heuristic" | 2
17. all:"reinforcement learning" AND all:"language model" AND all:pricing AND all:benchmark | 11
18. abs:"trained" AND abs:"prompted" AND abs:inventory | 19
19. all:"reinforcement learning" AND all:"LLM" AND all:"replenishment" | 0
20. all:"PPO" AND all:"GPT" AND all:inventory | 0
21. all:"deep reinforcement learning" AND all:"large language models" AND all:"operations" | 25
22. all:"code as policy" AND all:inventory | 0
23. all:"LLM" AND all:"policy" AND all:"code" AND all:"inventory control" | 1
24. all:"LLM" AND all:"heuristic" AND all:"evolution" AND all:"inventory" | 0
25. all:reflection AND all:"LLM agents" AND all:"inventory" | 2
26. all:"sim-to-real" AND all:inventory | 2
27. all:misspecification AND all:"reinforcement learning" AND all:inventory | 1
28. all:"robust" AND all:"reinforcement learning" AND all:"demand shift" AND all:inventory | 1
29. all:"domain randomization" AND all:inventory | 0
30. all:"distribution shift" AND all:"inventory" AND all:"reinforcement learning" | 1
31. all:GRPO AND all:inventory | 2
32. all:GRPO AND all:"business" | 29
33. all:"fine-tuned" AND all:"small language model" AND all:inventory | 1
34. all:"reinforcement learning" AND all:"LLM" AND all:"vending" | 0
35. all:"M5" AND all:"reinforcement learning" AND all:inventory | 0
36. all:"retail" AND all:"reinforcement learning" AND all:"markdown" | 0
37. all:"joint pricing and inventory" AND all:"reinforcement learning" | 0
38. all:"perishable" AND all:"reinforcement learning" AND all:"inventory" | 5
39. all:"sales" AND all:"environment" AND all:"reinforcement learning" AND all:"language model" AND all:"long-horizon" | 0
40. all:"operations research" AND all:"LLM agents" AND all:"reinforcement learning" AND all:"baseline" | 0
41. abs:"reinforcement learning" AND abs:"language model" AND abs:inventory AND abs:pricing | 1
42. all:SalesBench | 0
43. all:"YC-Bench" | 3
44. all:"Vending-Bench" AND all:"reinforcement learning" | 0
45. all:"Vending-Bench" AND all:"fine-tuning" | 0
46. all:"world model" AND all:retail AND all:agent AND all:pricing | 1
47. all:"digital twin" AND all:retail AND all:"reinforcement learning" | 1
48. all:"programmatic policy" AND all:"language model" AND all:"reinforcement learning" | 6
49. all:FunSearch AND all:inventory | 0
50. all:"reality gap" AND all:"supply chain" | 0
51. all:"model misspecification" AND all:"inventory control" | 0
52. all:"robust" AND all:"deep reinforcement learning" AND all:"inventory" AND all:"demand distribution" | 1
53. all:"M5" AND all:simulator AND all:demand | 0
54. all:"Dominick" AND all:simulator | 10
55. all:"agentic reinforcement learning" AND all:"business" | 9
56. all:"long-horizon" AND all:"reinforcement learning" AND all:"language model" AND all:"economic" | 1
57. all:"LLM" AND all:"newsvendor" AND all:"reinforcement learning" | 0
58. all:"operations" AND all:"LLM" AND all:"versus" AND all:"reinforcement learning" AND all:"heuristic" | 0
59. all:"grocery" AND all:"reinforcement learning" | 9
60. all:"Structure-Informed" AND all:"inventory" | 5

There was also one unfiltered probe, all:vending AND all:agent (8 hits), and an `id_list` metadata
fetch for every cited arXiv ID.

**OpenReview** (search API, `https://api2.openreview.net/notes/search`, term search over all
content, forums, limit 60). Results were filtered to 2024 or later and to non-DBLP imports. The
format is query | 2024+ hits kept.

1. inventory language model agents | 39 (limit 50)
2. retail simulator reinforcement learning pricing inventory | 21
3. LLM agents inventory management benchmark | 38
4. language model agent store operations simulation | 14
5. dynamic pricing large language model agent | 17
6. reinforcement learning versus large language model operations research | 40
7. vending benchmark long-horizon agent | 52
8. policy as code language model inventory | 15
9. sim-to-real misspecification inventory reinforcement learning | 32
10. perishable inventory pricing deep reinforcement learning | 20
11. fine-tune language model reinforcement learning inventory control | 29
12. robust reinforcement learning misspecified simulator pricing elasticity | 20
13. trained policy versus prompted language model held-out retail simulator | 28
14. language model writes policy code versus acting directly operations | 19
15. reinforcement learning fine-tuning small language model business simulation | 45
16. store simulator calibrated M5 reinforcement learning | 28
17. benchmark LLM agents reinforcement learning baselines inventory pricing | 36

Fetching single notes (`/notes?id=`) and forum pages returned a browser-verification challenge
partway through the session. I did not try to get past it. OpenReview-only items are therefore
known from their search-API abstracts only.

**GitHub** (`gh search repos`, created on or after 2024-01-01). The format is query | repositories
returned.

- Default matching:
  - retail simulator reinforcement learning pricing inventory | 0
  - llm agent inventory benchmark | 0
  - retail gym environment | 0
  - store simulator llm agent | 0
  - vending bench | 20
  - inventory management gymnasium | 0
  - dynamic pricing inventory reinforcement learning environment | 0
  - supermarket simulation reinforcement learning | 0
- Matching name, description and README:
  - retail reinforcement learning pricing inventory | 0
  - llm inventory benchmark | 1
  - retail simulator llm | 0
  - store simulator agent | 1
  - inventory gymnasium | 3
  - pricing inventory reinforcement learning | 0
  - supermarket simulator | 20
  - retailbench | 18
  - grocery simulator reinforcement | 0
  - perishable inventory reinforcement learning | 0
- Default matching:
  - retail rl environment | 0
  - inventory pricing environment | 0
  - storegym | 0
  - SupplyChainBench | 1
  - SalesBench | 6
  - retailbench agents | 1
  - vending bench rl | 0
  - inventory llm rl comparison | 0
  - grocery store simulator | 15
  - dynamic pricing gym | 0
- Sorted by stars, up to 15 each:
  - retail reinforcement | 1
  - inventory reinforcement | 1
  - pricing reinforcement | 15
  - retail environment | 15
  - inventory llm | 11
  - retail llm agent | 2
  - "topic:inventory-management topic:reinforcement-learning" | 15
  - "topic:dynamic-pricing topic:reinforcement-learning" | 15

  The topic qualifiers were not applied as topics; the hits are generic.

Several leads came from the README of the curated list yaoyugua/Awesome-Business-Benchmark, read
through the GitHub API. Every lead taken from it was opened at its source. Further repository files
read directly through the GitHub API:

- Hamza-Mos/salesbench-prime: the tree listing, `paper/salesbench_wab.tex` and
  `tools/results/prime-eval/summary.json`, opened on the integrity-auditor's lead;
- the READMEs of zhaoruizhi/salesbench and blobfishai/sales-agent-simulation.

**Hugging Face Spaces** (`https://huggingface.co/api/spaces?search=...`; added for the coordinator's
hackathon leads).

- Plain search:
  - q-store | 6
  - store gym | 2
  - storegym | 0
  - bazaar | many unrelated
  - BazaarBATNA | 1
  - retail gym | 0
  - grocery | 30
  - inventory env | 13
- Filtered to the `openenv` tag, one search per keyword (20 distinct spaces in all): retail, store,
  shop, kirana, pricing, grocery, supermarket, dark store, quick commerce, vending, perishable,
  merchant.

**General web search** (one query, extended mode): "PPO trained policy versus prompted LLM agents
retail store simulator pricing and inventory comparison 2026". It surfaced 2610.21711 and
2612.15329, which were then opened on arXiv.

### Round 2 (same evening, after the prof-advisor review)

**Crossref** (`https://api.crossref.org/works`, `query.bibliographic`). Filtered to the ISSNs of
Management Science, Operations Research, M&SOM, EJOR, IJPE and POMS, published 2010 or later, 40
results listed per query. The format is query | total hits.

1. misspecification inventory | 1,290
2. misspecified demand model pricing | 3,522
3. deep reinforcement learning inventory | 2,063
4. robustness reinforcement learning inventory simulation | 2,351
5. model misspecification newsvendor robust | 2,311
6. sim-to-real reinforcement learning | 1,063
7. parameter uncertainty sensitivity inventory policy demand distribution | 3,530
8. reinforcement learning dynamic pricing perishable | 2,892
9. robust dynamic pricing misspecification price elasticity | 3,422
10. simulation model validity reinforcement learning operations | 9,401

Also: one bibliographic lookup for Besbes and Zeevi (confirmed Management Science 61(4):723-739,
DOI 10.1287/mnsc.2014.2031), and one for Brandimarte and Gioia.

**OpenAlex** (`https://api.openalex.org/works?search=...`, published 2010 or later, 40 listed). The
last four queries are restricted to the SSRN source (S4210172589). This covers SSRN, whose own pages
are behind a bot check. The format is query | total hits.

1. misspecified simulator reinforcement learning inventory policy | 101
2. model misspecification robustness inventory control policy demand distribution | 3,638
3. misspecified demand model dynamic pricing revenue loss | 1,610
4. deep reinforcement learning inventory sim-to-real transfer field deployment | 1,685
5. robustness learned policy price elasticity misspecification | 1,077
6. sensitivity analysis base-stock policy misspecified demand parameters | 2,115
7. deep reinforcement learning joint pricing inventory perishable retail | 703
8. reinforcement learning versus large language model inventory pricing | 17,955
9. SSRN: misspecification inventory pricing | 229
10. SSRN: deep reinforcement learning inventory | 548
11. SSRN: robust pricing model misspecification | 1,240
12. SSRN: sim-to-real reinforcement learning operations | 238

Also: DOI lookups for 17 candidate papers (abstracts and open-access locations), and one title
search for Brandimarte and Gioia.

**Semantic Scholar** (`https://api.semanticscholar.org/graph/v1`).

- Successful calls:
  - the paper record for DOI 10.1287/mnsc.2014.2031;
  - the papers citing it, 246 in three pages, filtered by title for misspecification, robustness,
    simulation, RL and inventory terms;
  - one keyword search, "model misspecification inventory policy robustness" (year 2010 or later),
    1,157 hits with 50 listed.
- Of the 12 planned keyword searches, 1 succeeded (above). 2 were refused with HTTP 429 ("Too
  Many Requests") after six spaced retries each. The other 9 were never run: the limit persisted and
  I stopped the batch. All 11 are listed in section 6a. Crossref and OpenAlex cover the same journal
  and SSRN space, but Semantic Scholar's ranking was not used for them (D-0030, which supersedes
  D-0029's miscount).

**SSRN directly** (`papers.ssrn.com`): returned a Cloudflare challenge (HTTP 403), which I did not
try to get past. **INFORMS publisher pages** (pubsonline.informs.org): same. **Google Scholar** was
not tried; it routinely shows bot checks.

**Full texts read in round 2:**

- arXiv HTML: 2603.19621v2, 2512.19001v2, 2507.22040v1, 2210.03137v3, 2604.13998v1.
- Open-access PDFs from university repositories, read through the fetch tool and converted to text
  locally with macOS PDFKit, nothing executed:
  - the Besbes-Zeevi working paper (Columbia CPRM 2012-3, revised 04/2013);
  - Gioia et al. 2023 (iris.polito.it);
  - Dehaybe et al. 2024 (UCLouvain CORE reprint);
  - van der Haar et al. 2026 (lirias.kuleuven.be).

### Round 3 (G1 review, finding B1: classical joint pricing and inventory for perishables)

Run on the evening of 22 December 2026 US Eastern (23 December UTC).

**Crossref**, filtered to the ISSNs of Management Science, Operations Research, M&SOM, EJOR, IJPE,
POMS, Omega, Computers & OR, Naval Research Logistics, Mathematics of OR, IIE/IISE Transactions and
IFAC-PapersOnLine, published 1990 or later, 40 listed per query. The format is query | total hits.

1. joint pricing and inventory control perishable products | 15,119
2. coordinating inventory control and pricing strategies for perishable products | 15,642
3. dynamic pricing perishable inventory fixed lifetime lost sales | 8,838
4. markdown pricing perishable inventory age | 5,070
5. age-based discount perishable base-stock policy | 10,919
6. price discount perishable products approaching expiration inventory policy | 6,137
7. perishable inventory shelf life lead time pricing replenishment heuristic | 11,731
8. coordinating inventory and pricing stochastic demand base-stock list-price policy | 1,847
9. issuing policy FIFO LIFO perishable inventory pricing | 5,883
10. base-stock policy perishable inventory lead time asymptotic optimality | 10,254
11. stock-age dependent ordering policy perishables | 3,287
12. clearance pricing near-expiry inventory | 4,966

Also: four Crossref record lookups to confirm volume, issue and pages (Chen-Pang-Pan, Chen and
Simchi-Levi, Li-Lim-Rodrigues, Federgruen-Heching).

**OpenAlex**, 40 listed per query. My helper added a 2010 floor to every query, so these are
effectively 2010 or later; queries 3 and 6 are 2015 or later. Earlier work came through Crossref.
The format is query | total hits.

1. joint pricing and inventory perishable products fixed lifetime | 1,329
2. perishable inventory dynamic pricing age-dependent discount heuristic | 717
3. base-stock policy threshold discount perishable item shelf life lead time | 586
4. inventory-dependent pricing perishable grocery markdown policy | 232
5. list price base-stock policy optimal joint pricing inventory stochastic demand | 8,652
6. dynamic pricing ordering perishable lost sales lead time | 5,383

Also: DOI lookups for 25 candidates (abstracts and open-access locations), and one title search.

**Semantic Scholar** keyword search (year 1990 or later, 50 listed):

- answered:
  - "joint pricing inventory control perishable product fixed lifetime" | 106
  - "base-stock list-price policy perishable product heuristic" | 166
- refused with HTTP 429 after spaced retries:
  - "threshold discount policy perishable inventory age replenishment"
  - "dynamic pricing ordering perishable lead time lost sales heuristic policy"

**arXiv:** the API record for 2511.00762, and the HTML of 2608.23046.

**Full texts read in round 3:**

- fadda2024jointdiscount: iris.polito.it accepted version, read in full;
- hasiloglu2025perishable: doras.dcu.ie, read in part;
- bhatia2026markdown: arXiv HTML, read in part.

All PDFs were read through the fetch tool and converted to text with macOS PDFKit; nothing was
executed.

**Could not be read:**

- the publisher pages for the INFORMS, Elsevier and Wiley items (paywalled or bot-checked);
- the Chua et al. 2017 open copy (HTTP 405);
- the SMU repository page for Li et al. (empty);
- the ScienceDirect PDF of Moshtagh et al. (HTTP 403);
- SSRN copies (Cloudflare).

**What these queries found:** the 18 works in the RQ1 table "Classical OR on the per-SKU problem".
Many more titles in these results are deterministic EOQ-type deteriorating-item models, single-period
markdown models or supply-chain variants. I judged them further from our problem and did not record
them.

### 6a. Semantic Scholar queries not completed

If someone reruns this search with an API key, run these. The first two were refused with HTTP 429.
The other nine were never run.

- misspecified demand model pricing policy revenue loss (refused)
- deep reinforcement learning inventory robustness demand distribution shift (refused)
- sim-to-real gap reinforcement learning inventory management
- simulator misspecification reinforcement learning operations management
- sensitivity base-stock policy misspecified demand distribution
- price elasticity misspecification dynamic pricing robustness
- reinforcement learning inventory field deployment simulator
- robust reinforcement learning supply chain model uncertainty
- learned inventory policy transfer distribution shift evaluation
- deep reinforcement learning retail pricing inventory perishable
- large language model agents inventory pricing reinforcement learning comparison (2024 or later)

**Limits of this search.**

- GitHub repository search matches poorly on multi-word queries; many returned nothing.
- OpenReview could be read only through search-API abstracts after the challenge started.
- SSRN and INFORMS pages could not be opened. SSRN was covered only through OpenAlex records, which
  often have no abstract. Brandimarte and Gioia (2022) is the clearest gap this leaves.
- Semantic Scholar keyword search mostly did not complete: 2 queries refused, 9 not run (section
  6a). Crossref ranks by bibliographic
  match, not relevance to our question, so its top 40 results per query are a coarse screen.
- OR-journal items are mostly abstract-only. The paywalled publisher full texts were not read.
- Work posted after 22 December 2026 is not covered.
