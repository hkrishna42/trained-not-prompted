# Related work and novelty check (T1.2)

Author: literature-scout. Searches run on 22 December 2026 between about 20:00 and 01:30 UTC
(the evening of 22 December US Eastern, early 23 December UTC). Every source in the tables was
opened that day; the "Read" column says how much of it. Citation keys refer to `./h ref add`
records in the ledger. Keys marked (T1.1) were recorded by the seed-verification task. I re-read
those sources myself for the facts used here, except where the row says otherwise.

The aim of this search was to find the paper that has already done this work. I did not find a
single source that runs the whole experiment in `PLAN.md`: trained policies, prompted frontier
language models, practice and policy-as-code arms, and tuned heuristics, all in one store simulator
with joint pricing and ordering, scored on held-out worlds, with a controlled shift study. Each part
of it has been published somewhere, though, and some parts several times. The verdicts below say
which.

## 1. Verdicts on the research questions

| RQ | Verdict | In one line |
|---|---|---|
| 1. Gap closed by trained policies vs prompted frontier models vs tuned OR heuristics | **Partly done** | The finding that prompted LLMs fall short of simple rules in store simulators has been reported many times. Trained RL against tuned OR with an oracle-normalised score has been done for inventory only, with a small LLM. No source compares all three in a joint pricing-and-ordering store. |
| 2. Practice or policy-as-code vs prompting day by day | **Partly done** | Much of this has been done. The same comparison, with a written program and practice notes against the same live model, is published for a vending business, and design-time LLM policies beat per-period LLM agents on an inventory benchmark. What remains is the grocery setting, matched budgets, an RL arm and the shift test. |
| 3. Change in each arm's advantage under simulator shift; break-even vs tuned heuristic | **Partly done** | Narrow robustness checks exist: four misspecified worlds for a retail planner, and demand-shift scenarios for inventory RL. I found no graded shift sweep with a break-even point, and none that includes LLM arms. |
| 4. Small open model RL-fine-tuned in the simulator vs its untrained self and larger prompted models | **Partly done** | "Beats its untrained self" is reported in a store-operations simulator and in inventory settings. "Beats larger prompted models" is reported only for bargaining and service workflows. In the store simulator, the trained model stays below a rule-based checklist. |

None of the four is "done" in the form `PLAN.md` states it. None is cleanly "open" either. Details
and sources follow.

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
- **Trained RL against tuned OR against an oracle, on an oracle-normalised score.** gym-invmgmt
  (barati2026gyminvmgmt (T1.1)) reports per cent of oracle profit (Table 4, Sec. 4.3):
  PPO-Transformer 75, Residual RL 73, and informed multi-stage stochastic programming 95, the
  strongest causal method. Here a tuned OR method beats every learned policy. The setting is
  inventory only, with prices fixed. Its only LLM arm uses Qwen2.5-1.5B once per episode to set the
  parameters of a fixed controller.
- **RL against prompted LLMs in pricing only.** In repeated Bertrand duopolies
  (bichler2026pricecompetition, bichler2026adoptllmpricing), LLM pricing agents are compared with
  tuned PPO and online learners. There is no inventory.
- **Joint pricing and replenishment with deep RL against heuristics, without LLMs.** See
  zheng2024dualagent.

What I did not find: a trained policy, prompted frontier LLMs and tuned OR heuristics in the same
store simulator, with joint pricing and ordering, perishables and lead times, on held-out worlds,
normalised between naive and oracle.

The two nearest misses:

- **Q-Store Gym** (hf2026qstoregym), a hackathon space. It contains saved PPO models and a GPT-4o
  inference script, but reports no comparison between them, and its PPO is evaluated on the task it
  was trained on.
- **StoreBench.** It trains an LLM with GRPO, but compares it only with its own base model and with
  scripted anchors under a separate harness, not with the frontier models.

What this means for us: the paper cannot claim novelty for "LLMs lose to rules". RQ1 is new only
through the trained RL arm, tuned under the same budget as the heuristics, in a joint
pricing-and-ordering store. The gym-invmgmt result (OR 95 against PPO 75) is a warning that the
tuned heuristic or planner may win.

### RQ2: partly done (most of the direction is already published)

- **shen2026vendingprograms** (7 December 2026) is the closest. On Prosus Vending Bench
  (purchasing, pricing, restocking; 30 and 365 days):
  - Method: an author model practises on development seeds, writes `operator.py`, freezes it, and
    runs it on held-out seeds 1 to 5. Live agents get the same practice notes and program text.
  - Table IV (30 days):
    - Program A, 7,397.34 euro, matches its author run live, 7,352.24.
    - Program A beats a cheaper live model holding A's playbook, 5,299.75, by 40%.
    - With weaker rules the result reverses: Program C-best earns 2,630.99 against 4,225.29 for
      live Flash.
  - Table V (365 days): the program is ahead in all three comparisons.
  - Practice alone lifts the cheap live model from 2,374.25 cold to 4,225.29 or 5,299.75, depending
    on whose playbook it gets (Sec. IV-B).
  - The paper's own limits (Sec. VII):
    - the published live baselines are one run on one seed each;
    - several year-long rows are single runs;
    - seeds vary weather and noise within one fixed business.
  - There is no RL arm and no heuristic tuned under an equal budget. Its scripted reference reads
    true costs and price sensitivity from the simulator (Sec. II).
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

Verdict, stated plainly: the RQ2 comparison has been made. A model that practises and then writes
the policy as code can match or beat the same model prompted day by day, and the reverse happens
when the written rules are weak. This was shown for a vending business with pricing, and for
ordering-only inventory. Our RQ2 is a replication and extension:

- perishable grocery with joint pricing and ordering;
- tuning budgets matched to RL and OR arms;
- more seeds and held-out worlds;
- the shift test.

The paper should present it that way and cite shen2026vendingprograms prominently.

### RQ3: partly done (narrow precedents); the graded break-even form is open as far as I found

- **verma2026retailmerch (T1.1), Sec. 6.6.** The chosen plans are re-scored, without
  re-optimising, in four deliberately wrong world models: elasticity halved or raised by half, and
  demand 20% below or above forecast. The joint planner's balanced reward (0.604 to 0.670) stays
  above the markdown engine's (0.577 to 0.619) and the calendar cadence's (0.522 to 0.572).
  Limits:
  - four points, not a sweep;
  - one retailer and 11 weekly periods;
  - the "RL agent" is Monte Carlo rollout scoring over enumerated plans, with no trained policy;
  - no LLM arm;
  - all outcomes are simulated (Sec. 6.1, 7).
- **gym-invmgmt.** It evaluates generalist checkpoints without retraining across 22 scenarios,
  including non-stationary demand (Table 4). Imitation learning falls from about 95% of oracle under
  stationary demand to 33% under non-stationary demand (Sec. 4.3). There is also a zero-shot
  topology-transfer stress test. The shift is not graded in size and the LLM arm is minimal.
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

Verdict: partly done. Showing that a planner keeps its edge at a few misspecified points has been
done. Measuring how the advantage of trained, prompted and heuristic arms each changes along a graded
shift, per parameter family, and where the trained policy's edge over a tuned heuristic disappears,
is not in anything I found. This is the most novel of the four questions.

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
| gym-invmgmt, 2605.11355v1 (barati2026gyminvmgmt, T1.1) | Multi-echelon inventory (OR-Gym lineage); prices are fixed parameters, not decisions | **Yes**: PPO (MLP, GNN, Transformer), SAC, residual RL, imitation | Non-causal LP oracle; stochastic programming; newsvendor and base-stock heuristics; Qwen2.5-1.5B as a once-per-episode policy-parameter setter | 30-period episodes (per T1.1); 22-scenario core grid | Synthetic demand plus one 30-day M5 item-store trace | Table 4: % of oracle, PPO-Transformer 75, Residual 73, MSSP-I 95, LLM-Policy-C 60 (per T1.1); DAgger 95 to 33 under shift (Sec. 4.3) | Full text |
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

1. Claims the paper must not make:
   - first to show prompted LLMs fall short of rules in store simulations (RetailBench, KiranaBench,
     AutoVend, StoreBench, CoffeeBench);
   - first to compare an LLM acting live with the same LLM writing the policy as code
     (shen2026vendingprograms, SabreAgent, gym-invmgmt);
   - first to RL-fine-tune a small model in a business simulator (StoreBench, SalesBench,
     SupplyChainBench, InvEvolve).
2. What still looks new, as far as this search reached:
   - the trained-RL arm against prompted frontier LLMs and tuned OR heuristics, under matched and
     logged tuning budgets, in one store with joint pricing, ordering, perishables and lead times,
     scored naive-to-oracle on held-out stores and windows;
   - above all, the graded shift study with a break-even point (RQ3).
3. Two published results that bear on the outcome:
   - In gym-invmgmt, a tuned stochastic-programming method beats every learned policy (Table 4).
   - In StoreBench, the RL-trained model stays below a rule-based checklist (Sec. 7).

   Separately, StoreBench shows LLM scores move a lot with the harness (Sec. 6.3). The working
   title assumes the trained policy wins; the literature gives no assurance of that.
4. RetailBench is the closest simulator to ours (single supermarket, 180 days, grounded in public
   grocery data). Its code is on GitHub under MIT (repository API, 22 Dec 2026). Its reporting
   rule (best completed run per model) differs from our pre-registered all-seeds reporting. That
   difference is worth stating in the paper.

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

**Limits of this search.**

- GitHub repository search matches poorly on multi-word queries; many returned nothing.
- OpenReview could be read only through search-API abstracts after the challenge started.
- SSRN, journal databases and Semantic Scholar were not searched.
- Operations journals (Management Science, M&SOM, Operations Research) may hold relevant RL-in-retail
  work that is not on arXiv.
- Work posted after 22 December 2026 is not covered.
