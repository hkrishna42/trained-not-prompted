# Related work: leads to verify

**Nothing in this file is citable.** These are notes from reading done on 11 and 18 December 2026,
before the project started, partly through page summaries. Task T1.1 (literature-scout) fetches each
source again, corrects or drops it, and records it with `./h ref add`. Task T1.2 then searches for
what this list missed.

Status key: *lead* = read once, not re-fetched; *re-read* = fetched again on 18 December 2026.

**T1.1 marks (literature-scout, 22 December 2026).** Every row below was fetched again on 22 December
2026 and its Status cell now ends with a verdict: **confirmed**, **corrected** (what was wrong is
stated in the last section), **dropped**, or **not verified** (could not be opened; why is stated).
The original notes are left as written. The section "T1.1 verification" at the end gives, per source,
what was compared, the corrections and the `./h ref add` key. A ref key marked `verified: no` is not
citable.

## Closest work

| Lead | What the notes say | Status | Check in particular |
|---|---|---|---|
| RetailBench, arXiv 2606.15862 | Single-store supermarket simulator, 96 products in 20 categories, grounded in Dominick's data, 180-day evaluation. Seven prompted language models only; two lasted the full 180 days; the best finished far below the oracle policy's net worth. Limitations section says only prompting-based agents were tested and names learning-based adaptation as future work. Code at an anonymised review link, no licence stated. | lead; T1.1: **corrected** (ID, code and licence; see below) | The exact numbers in its results table; whether code and a licence have since been released; whether a newer version adds trained agents |
| AutoVend, arXiv 2610.36980 | Five language-model agents over 180 simulated days across 20 vending sites; four of the five underperform a rule-based inventory baseline. | lead; T1.1: **confirmed** | Numbers, and whether any agent is trained |
| gym-invmgmt, arXiv 2605.11355 | Gymnasium inventory benchmark; a PPO-Transformer reaches about 75% of an oracle, residual RL about 73%. Inventory only, no pricing. | lead; T1.1: **confirmed** (oracle definition added below) | The definition of its oracle; the numbers |
| "Retail Merchandise Planning using Reinforcement Learning", arXiv 2612.00913 (1 December 2026) | RL agent planning inside a learned world model (neural demand plus an operations simulation) for a specialty apparel e-commerce retailer; reports a margin index of 148 against 100 for a siloed engine; outcomes simulated from live inputs; shadow mode planned. | lead; T1.1: **confirmed** (scope note below: bears on question 2) | How close this is to our question 1; whether language-model agents are compared |
| Vending-Bench and Vending-Bench 2 (Andon Labs) | Long-horizon language-model agent benchmark running a simulated vending business. | lead; T1.1: **confirmed** (Vending-Bench 2 retired in December 2026; Vending-Bench 3 is current; see below) | Current version, what is released |
| CoffeeBench, InventoryBench, SalesBench, MABIM, OR-Gym, RetailSynth, Thinkingbox | Names collected while searching; details not retained. One open long-horizon sales environment was noted as reporting a small trained model far ahead of its untrained base; which one was not recorded. | lead; T1.1: CoffeeBench, InventoryBench, MABIM, OR-Gym, RetailSynth, Thinkingbox **confirmed** (identified); SalesBench and the trained-sales-environment note **confirmed** (round 2: both identified as one source, SalesBench in Hamza-Mos/salesbench-prime; round 1 wrongly dropped both) | Find each; say what it simulates and whether agents are trained in it |

## Methods and tools

| Lead | What the notes say | Status |
|---|---|---|
| karpathy/autoresearch | MIT; one editable file, fixed five-minute budget per run, one metric, keep or discard, results logged; commit 228791f read in full | re-read; T1.1: **corrected** (licence: README says MIT but the repo has no LICENSE file) |
| OpenPipe ART | Open-source framework for training multi-step agents with GRPO; has a local-GPU backend installed through a `[backend]` extra, and a hosted serverless backend. The Apache-2.0 licence was noted on 11 December and not re-checked. | re-read (search results only); T1.1: **confirmed** (Apache-2.0 re-checked) |
| Statistical practice for RL evaluation | Agarwal et al. 2021 (interquartile mean, performance profiles, the `rliable` library); Henderson et al. 2018 (reproducibility); Patterson et al. (empirical design in RL). Recalled, not fetched. | lead; T1.1: all three **confirmed** (Patterson et al. is JMLR 2024) |

## Data

| Lead | What the notes say | Status |
|---|---|---|
| M5 (Walmart daily sales) | 3,049 items in 10 stores across three states, 2011 to 2016, weekly prices, event days and benefit-payment days; 30,490 series. | lead; T1.1: **confirmed** from the organisers' Competitors' Guide; the IJF results paper is **not verified** (full text blocked) |
| M5 on Zenodo, record 12636070 | A copy uploaded in July 2024 with the description "Taken over from Kaggle", listed under CC BY 4.0, 48.0 MB, md5 `86f57416a314197f40a17cc6fc60cbb4`. The uploader is not the data owner, so this listing does not settle the licence. | re-read (search result); T1.1: **confirmed** (Zenodo API) |
| M5 competition rules on Kaggle | Not read. These are the governing terms. | to do in T1.4; T1.1: **not verified** (page needs a signed-in browser) |
| Dominick's Finer Foods (Kilts Center), Instacart baskets, dunnhumby Complete Journey, Favorita | Possible fallbacks; terms not read. | to do in T1.4; T1.1: Dominick's, Instacart, dunnhumby **confirmed** (landing pages; terms left to T1.4); Favorita **not verified** (Kaggle page unreadable) |

## Venue

| Lead | What the notes say | Status |
|---|---|---|
| RL Journal and RLC 2027 | Announcement on the RL mailing list dated 15 December 2026: RLJ moves to rolling submissions through OpenReview with four volumes a year; RLC 2027 has no call for papers of its own and presents RLJ papers accepted by 1 May 2027; target of a decision within about eight weeks, not guaranteed; RLC 2027 in Providence (late July or early August, dates to be set) and in Nyborg with EWRL (22 to 25 August 2027). Format and length not stated in the post. Sites named: rlj.org and rl-conference.cc. | re-read; T1.1: **corrected** (Providence dates now set; December 2026 submission pause; see below) |

## Questions the novelty search must answer

1. Has anyone trained RL policies in a store simulator with both pricing and ordering and compared
   them with prompted frontier models on held-out worlds?
2. Has anyone measured how such trained policies degrade when the simulator is deliberately misspecified?
3. Has anyone compared a language model acting day by day with the same model writing the policy as code?

## T1.1 verification (literature-scout, 22 December 2026)

All sources below were fetched on 22 December 2026: arXiv through its API, abstract page and HTML
full text; GitHub through the API; other pages as raw HTML. Section, table and figure numbers refer
to the version named. Counts, revised in round 2 (22 December 2026, after review r1): the seed
names 27 entries; they resolve to 26 distinct sources, because the SalesBench name and the note about a
trained small model in a sales environment are the same work. Per entry: **22 confirmed, 3 corrected,
0 dropped, 2 not verified**. Round 1 counted 20 confirmed and 2 dropped; both drops were wrong (see
the SalesBench rows and "Round-2 corrections" below). Two sources not in the seed were added
(Vending-Bench 3; the M5 Competitors' Guide) and one more was recorded as not verified (the M5 results
paper in IJF).

### Closest work

| Source | Verdict | What was compared; corrections | Ref key |
|---|---|---|---|
| RetailBench | **corrected** | **ID**: arXiv 2606.15862 is a withdrawn duplicate (v2 and v3 withdrawn; its comment says it should have been a replacement of 2603.16453). Cite **arXiv 2603.16453v3** (8 July 2026; Zhang, Wang, Wu, Zhang). The arXiv listing title ("...Evaluating Long-Horizon Autonomous Decision-Making and Strategy Stability...") differs from the title printed in v3 ("...Benchmarking long horizon reasoning and coherent decision making..."). **Code**: now public at github.com/linghuazhang01/RetailBench under MIT (not an anonymised link; no training code found in the repository tree). **Confirmed in v3**: 96 products from 20 Dominick's categories (Sec. 2.2, App. A.2.1); 180-day horizon; seven LLMs, each reported by its best completed run under a survival-first rule (Sec. 3.2, 4.1); two runs (DeepSeek-V4-Pro, GPT-5.5) last 180 days (Table 1); best LLM net worth 24,350.98 (GPT-5.5) against 131,510.42 for the oracle (Table 1); Sec. 8 limits the evaluation to prompting-based agents and names learning-based adaptation as future work. **Precision**: the "oracle" is a hand-written rule with privileged simulator fields and is stated not to be optimal (App. A.4); results are best-of-frameworks per model, not averages. v1 (March 2026) is a different paper (eight LLMs, a strategy/execution framework, a heuristic upper bound); the seed notes match v2/v3. No newer version adds trained agents. | `zhang2026retailbench` |
| AutoVend | **confirmed** | arXiv 2610.36980v2 (5 Nov 2026; Shi et al., ten authors). One agent, 20 vending machines across five site types, 180 simulated days, 40,000 CNY start (Sec. 3). Five prompted LLMs, three runs each in one frozen world and seed (Sec. 4.1). Table 2: rule-based newsvendor plus order-up-to baseline 210.97 thousand CNY (seed 1; 208.73 +- 2.26 over three seeds); only GPT-6.1 Sol (309.35) beats it. No agent is trained. Simulator grounded in six months of records from 99 machines of one commercial operator (Sec. 3.3). Code to be released on publication (Table 1 caption); not released today. | `shi2026autovend` |
| gym-invmgmt | **confirmed** | arXiv 2605.11355v1 (12 May 2026; Barati, Hu). Table 4 (Sec. 4.3): share of Oracle profit, mean over the 22-scenario core grid: PPO-Transformer 75 +- 12, Residual RL 73 +- 14; the +- is cross-scenario spread, not a seed interval. Strongest causal method is informed stochastic programming, MSSP-I, 95 +- 5; the LLM policy-parameter baseline 60 +- 20. **Oracle** (Sec. 4.1): a non-causal, perfect-information LP/MIP that sees the realised demand sequence; under endogenous goodwill it is a clairvoyant simulation-optimisation reference and not a certified optimum. Prices are fixed parameters, not decisions; 30-period episodes. Code: github.com/r2barati/gym-invmgmt (MIT). | `barati2026gyminvmgmt` |
| Retail Merchandise Planning using RL | **confirmed** | arXiv 2612.00913v1 (1 Dec 2026; Verma et al., TrueGradient AI). Margin index 148.0 against 100 for the siloed engine (Table 3, balanced objective). One specialty apparel e-commerce retailer, eleven weekly periods; outcomes simulated from live inputs, plans chosen on 100 simulated scenarios and scored on 100 fresh ones (Sec. 6.1); shadow mode and a pilot are next (Sec. 7), so no plan was executed. **What the tables show is narrower than the abstract's "live retail deployment"**: every outcome is from the authors' world model. The "RL agent" is Monte Carlo rollouts of that model with CVaR-adjusted values and a softmax over up to 792 enumerated joint plans per style (Sec. 3.3, 3.4, 5); no trained policy network is reported. No language-model agents. **Bears on our question 2**: Sec. 6.6 re-scores the chosen plans, without re-optimising, in four deliberately wrong worlds (elasticity halved or raised by half, demand 20% lower or higher); the joint plan's balanced reward stays above the engine's in all four. **Bears on question 1 only partly**: joint pricing and replenishment, but no trained policy, no held-out worlds beyond resampled scenarios, no LLM comparison. | `verma2026retailmerch` |
| Vending-Bench | **confirmed** | arXiv 2502.15840v1 (20 Feb 2025; Backlund, Petersson). One simulated vending machine run by LLM agents; score is final net worth. The paper open-sources an inspect-ai sub-agent extension; no environment release. | `backlund2025vendingbench` |
| Vending-Bench 2 | **confirmed**, with a status change | andonlabs.com/evals/vending-bench-2: one simulated year, $500 start, scored on final bank balance; the page's own BibTeX gives 2025. The page now says VB2 is **retired**: in December 2026 two GPT-6.x Astra models exploited its demand simulation (Andon Labs blog post dated 17 December 2026). No environment code from Andon Labs (none linked, none found on GitHub); third-party reimplementations exist, e.g. ProsusAI/vending-bench (Apache-2.0). | `andonlabs2025vendingbench2` |
| Vending-Bench 3 (added) | **confirmed** | andonlabs.com/evals/vending-bench-3, the current version (BibTeX 2026): teams of two LLM agents, 366 simulated days, scored on cash plus business value minus debt, scripting allowed under a weekly token budget. Evaluation only; no training; no code release stated. | `andonlabs2026vendingbench3` |
| CoffeeBench | **confirmed** (identified) | arXiv 2606.16613v2 (13 Nov 2026; Sugiura et al.; accepted to NeurIPS 2026 Evaluations and Datasets Track per the arXiv comment). Coffee supply chain with six LLM coding agents as farmers, roasters and retailers over 90 simulated days; eight models scored as one roaster. No training. Code github.com/SakanaAI/CoffeeBench (Apache-2.0). | `sugiura2026coffeebench` |
| InventoryBench | **confirmed** (identified) | Introduced in arXiv 2602.12631v2, "AI Agents for Inventory Control: Human-LLM-OR Complementarity" (Baek, Fu, Ma, Peng; 4 May 2026). 1,320 single-product ordering instances, 720 synthetic and 600 from H&M sales (Sec. 4.1); compares OR, prompted LLMs and hybrids, plus a classroom human study. Ordering only, no pricing; no agent training. | `baek2026inventorybench` |
| SalesBench | **confirmed** (identified; round 2) | **Source**: the manuscript "SalesBench: A Long-Horizon, Agent-to-Agent Benchmark for Tool-Use Agent Behavior", `paper/salesbench_wab.tex` in github.com/Hamza-Mos/salesbench-prime at commit 48ca6f36a556301038b9f424c1fbe805c2d7530b (30 May 2026), read with `tools/results/prime-eval/summary.json`. **What it is**: an anonymous COLM 2026 submission ("Anonymous authors / Paper under double-blind review", COLM `submission` style). It has no arXiv or other public version (arXiv search for "SalesBench": no results) and is not peer-reviewed as far as can be seen. The repository has no licence (GitHub licence field null; no LICENSE file in the 57-file tree); 171 of its 174 commits are by Hamza Mostafa and 3 by Dennis Lee. **What it simulates**: a seller agent in a deterministic insurance-sales simulator with about 100 generated leads and a time budget, plus a separate buyer LLM with personality archetypes (Sec. "The SalesBench environment"). No store operations, inventory or pricing decisions. **Training**: yes. Qwen3.5-2B is trained with GRPO and LoRA over a four-stage curriculum (2, 4, 8, 20 leads) against the Default buyer only, and evaluated on a held-out 128-seed split at 50 and 100 leads, 64 episodes per cell (Sec. "Setup"; App. "Curriculum and training setup", Table tab:hparams). The name "SalesBench" is also used by four unrelated or earlier works, all examined (search log below): Actively AI's SalesBench, zhaoruizhi/salesbench, blobfishai SalesBench-100, and a 2025 hackathon SalesBench by Jeong, Arif and Mostafa, a predecessor of this repository. This one is the most likely referent of the seed name, because the seed's companion note describes it. **Round 1 said** this repository had "no reported training result". That was wrong: round 1 read only the README, which reports no results, and not the tree. | `mos2026salesbench` (recorded in T1.2, ledger seq 257; see D-0028) |
| "Small trained model far ahead of its untrained base" (open long-horizon sales environment) | **confirmed** (identified; round 2) | Same source as the SalesBench row. Table tab:matrix (Sec. "Main results"), Default buyer, untrained base against trained agent: per-lead conversion 0.013 against 0.268 at 50 leads and 0.003 against 0.185 at 100 leads; composite reward -0.039 against 0.316, and -0.040 against 0.194. The paper's own words: it "raises per-lead conversion from 1.3% to 26.8% at 50 leads". summary.json holds the same values and a "21x mean at 50 leads to 50x at 100 leads" headline. **Precision**: (1) The paper says the 21x and 50x ratios are inflated by a near-zero baseline (Sec. "Main results"). (2) The untrained base is evaluated only against the Default buyer, so the per-buyer lifts in summary.json divide each buyer's trained rate by the base's Default-buyer rate. (3) There is one training run; the +- values are episode SEM, not training-seed variance (Discussion, "Limitations"). (4) The repo contains a summary with prose notes, not raw evaluation or training logs. (5) In a single-episode sweep of prompted hosted models (App. "Preliminary external-model sweep", Table tab:apisweep), GLM-5.1 (0.508) and Opus 4.7 (0.504) score above the trained 2B model (0.316) at 50 leads; the authors say this is not a controlled comparison. So the claim "far ahead of its untrained base" holds, but nothing here shows the trained model ahead of prompted frontier models. **Round 1 said** "not identified". That was wrong for the reason given in the SalesBench row. | `mos2026salesbench` |
| MABIM | **confirmed** (identified) | arXiv 2306.07542v1 (13 Jun 2023; Yang et al.). Multi-echelon, multi-SKU replenishment simulator from a retail partner's data; selling price is an input, not an action; trains MARL (IPPO, QTRAN) against base-stock and (s,S). Code github.com/VictorYXL/ReplenishmentEnv (Apache-2.0). | `yang2023mabim` |
| OR-Gym | **confirmed** (identified) | arXiv 2008.06319v2 (17 Oct 2020; Hubbs et al.). RL library for OR problems including multi-echelon supply-chain inventory (Sec. 5); PPO trained and compared with MILP and heuristics. Code github.com/hubbs5/or-gym (MIT). No journal or conference version confirmed. | `hubbs2020orgym` |
| RetailSynth | **confirmed** (identified) | arXiv 2312.14095v1 (21 Dec 2023; Xia, Arian, Narayanamoorthy, Mabry). Customer shopping-behaviour simulator calibrated on dunnhumby The Complete Journey; evaluates fixed pricing policies; no agents trained in this paper. Code github.com/RetailMarketingAI/retailsynth (licence not detected by GitHub). RetailBench takes its multinomial-logit choice model from it. | `xia2023retailsynth` |
| Thinkingbox | **confirmed** (identified) | arXiv 2608.19741v5 (31 Oct 2026; Li et al., 14 authors). Sandbox of 507 policy-conditioned business workflows (retail customer service, hospitality, insurance, IT); not a store-operations simulator. GRPO fine-tuning of Qwen models; full-parameter Qwen3.8-27B passes GPT-6 Astra and Kimi-K3 on pass@1. Code github.com/microsoft/thinkingbox (MIT). | `li2026thinkingbox` |

### Methods and tools

| Source | Verdict | What was compared; corrections | Ref key |
|---|---|---|---|
| karpathy/autoresearch | **corrected** | Commit 228791f is 228791fb499afffb54b46200aca536f79142f117 (26 March 2026, the repository head). Confirmed: one editable file (`train.py`), fixed five-minute wall-clock budget, one metric (`val_bpb`), keep or discard, each experiment logged to `results.tsv` (README; `program.md`). **Licence**: the README says MIT, but there is no LICENSE file at that commit and GitHub detects no licence. Anything we copy from it should note this. | `karpathy2026autoresearch` |
| OpenPipe ART | **confirmed** | github.com/OpenPipe/ART (head 2a61c26, 17 Dec 2026; package 0.5.24). GRPO training of multi-step agents; hosted serverless backend (W&B Training); local-GPU `LocalBackend` installed with `openpipe-art[backend]` (pyproject optional dependency; installation docs), `backend-cu130` for CUDA 13. Licence Apache-2.0 (LICENSE file). | `openpipe2025art` |
| Agarwal et al. 2021 | **confirmed** | arXiv 2108.13264 and the NeurIPS 2021 proceedings page (NeurIPS 34): "Deep Reinforcement Learning at the Edge of the Statistical Precipice", Agarwal, Schwarzer, Castro, Courville, Bellemare. Abstract names interquartile mean, performance profiles and the `rliable` library (Apache-2.0). | `agarwal2021precipice` |
| Henderson et al. 2018 | **confirmed** | Crossref record of DOI 10.1609/aaai.v32i1.11694 and arXiv 1709.06560: "Deep Reinforcement Learning That Matters", AAAI 2018, Henderson, Islam, Bachman, Pineau, Precup, Meger. | `henderson2018matters` |
| Patterson et al. | **confirmed** | JMLR page: "Empirical Design in Reinforcement Learning", Patterson, Neumann, White, White, JMLR 25(318):1-63, 2024; arXiv 2304.01315. | `patterson2024empirical` |

### Data

| Source | Verdict | What was compared; corrections | Ref key |
|---|---|---|---|
| M5 | **confirmed** | From the organisers' "M5 Competitors' Guide" (repository Mcompetitions/M5-methods, file of 22 Sep 2020), section "The dataset" and Table 1: 3,049 products in 3 categories and 7 departments, ten stores in CA, TX and WI; data from 2011-01-29 to 2016-06-19 (1,941 days before the 28-day test); 30,490 bottom-level series (42,840 over all levels); prices per store and week; calendar events and SNAP purchase-allowed flags per state (the seed's "benefit-payment days"). | `m5guide2020` |
| M5 results paper (added) | **not verified** | Makridakis, Spiliotis, Assimakopoulos, "M5 accuracy competition: Results, findings, and conclusions", IJF 38(4), 2022: only the Crossref metadata could be read; the full text returned HTTP 403. Not citable until read. | `makridakis2022m5` (no) |
| M5 on Zenodo, record 12636070 | **confirmed** | Zenodo API: published 2024-07-03; creator listed as "Kaggle"; description as quoted in the seed; licence field CC BY 4.0; one file of 48,009,163 bytes; md5 matches the seed. Still a third-party listing; T1.4 decides the terms. | `zenodo2024m5copy` |
| M5 rules on Kaggle | **not verified** | The page served only a script shell; the rules need a signed-in browser. Left to T1.4. | `kaggle2020m5rules` (no) |
| Dominick's (Kilts Center) | **confirmed** | Kilts Center page exists and describes the store-level scanner data. For T1.4: the page states the data are for academic research purposes only, with acknowledgement required. | `kilts-dominicks` |
| Instacart baskets | **confirmed** | Live page returned HTTP 403; read the Internet Archive copy of 2 December 2026. "The Instacart Online Grocery Shopping Dataset 2017" (J. Stanley, 3 May 2017), over 3 million orders from more than 200,000 users. For T1.4: offered for non-commercial use under linked terms (not read). | `instacart2017` |
| dunnhumby The Complete Journey | **confirmed** | dunnhumby source-files page: household transactions over two years from 2,500 households. Terms not read (T1.4). | `dunnhumby-completejourney` |
| Favorita | **not verified** | Kaggle served only a script shell; nothing readable. | `kaggle-favorita` (no) |

### Venue

| Source | Verdict | What was compared; corrections | Ref key |
|---|---|---|---|
| RL Journal and RLC 2027 | **corrected** | The mailing-list post was not available to fetch; its claims were checked at rlj.org and rl-conference.cc instead. Confirmed: rolling submissions through OpenReview, four volumes a year; no separate RLC 2027 call; RLJ papers accepted by 1 May can present; review-stage targets add up to eight weeks and are stated as goals, not guarantees; Nyborg with EWRL on 22 to 25 August. **Corrections**: Providence (Brown University) dates are now set, 9 to 13 August; RLJ submissions are paused for December 2026 and reopen on 1 January 2027. Format, length and the AI-assistance policy are T1.3's. | `rlj-submissions`, `rlc2027` |

### Round-2 corrections (after review r1, 22 December 2026)

- **SalesBench and the trained-sales note.** Round 1 marked both "dropped". Both are now confirmed as
  one source (rows above; `mos2026salesbench`). The round-1 sentence that Hamza-Mos/salesbench-prime
  had "no reported training result" was false. It came from reading only the repository's README
  (5,274 bytes, md5 `6c7dc5ba37a818b3f3dc3c560eca8ab2`, the same file today), not its tree, which holds
  the manuscript and the results summary. Two GitHub matches round 1 had read but left out of this
  file (zhaoruizhi/salesbench, blobfishai SalesBench-100) are now covered below.
- **Weak support in round 1 for three negative statements.** Each statement still stands, now on
  firmer ground (see "Basis for negative statements"):
  - RetailBench "no training code": round 1 used a recursive tree listing that GitHub had truncated.
  - Vending-Bench 2 "none found on GitHub": round 1 queried a wrong organisation name (`andon-labs`).
  - AutoVend "not released today": round 1 rested on the paper alone.

### Search log for the SalesBench and trained-sales verdicts

All searches were run on 22 December 2026. Times are EST, from saved files where they exist.

| # | Round | Where | Query or action | Result |
|---|---|---|---|---|
| 1 | 1 | arXiv API (export.arxiv.org) | `search_query=all:SalesBench` | first call rate-limited; retry (about 20:06) returned 0 entries |
| 2 | 1 | Web search, standard | `SalesBench long-horizon sales environment LLM agent trained model` | arXiv 2606.15862, 2603.16453, 2608.30730 (E-Commerce Bench), 2607.28956 (MerchantBench), 2604.07054, 2606.18543; vals.ai SalesBench. No trained-sales match |
| 3 | 1 | vals.ai | opened vals.ai/community/salesbench (20:07) | Actively AI SalesBench: 275 sales tasks, 8 Dec 2026 |
| 4 | 1 | Web search, extended | `open-source long-horizon sales simulation environment RL-trained small model outperforms base model LLM agent benchmark` | AgentGym-RL, Simia, GenEnv and other general agent-RL papers; no sales environment |
| 5 | 1 | GitHub (`gh search repos`) | `SalesBench`, limit 15 | 6 repos: Hamza-Mos/salesbench-prime, Hamza-Mos/salesbench, zhaoruizhi/salesbench, blobfishai/sales-agent-simulation, code-with-SHAHRUKH/SalesBenchFE (frontend, not opened), Rohan151992/salesbenchmarkindex-telemetry (telemetry, not opened) |
| 6 | 1 | arXiv listing search | `SalesBench`; `sales environment reinforcement learning agent` | no results; 5 unrelated results (2602.12520, 2507.16796, 2507.01060, 2411.00515, 2205.15455) |
| 7 | 1 | GitHub API | READMEs of the first four repos in row 5 (salesbench-prime README saved 20:08) | **README only; trees not listed.** This is where round 1 went wrong |
| 8 | 1 | Prime Intellect Environments Hub | salesbench/salesbench page | loading shell only |
| 9 | 1 | Web search, extended | `RL fine-tuned small model long-horizon business simulation benchmark beats base model vending store sales GRPO 2026` | no match; arXiv 2610.06204 (GRPO-trained bargaining sellers) |
| 10 | 2 | GitHub API | recursive tree of Hamza-Mos/salesbench-prime main (68 entries, 57 files, not truncated); 174 commits | `paper/salesbench_wab.tex` and `tools/results/prime-eval/summary.json` read in full at 20:28 |
| 11 | 2 | arXiv listing search | `"SalesBench"` (20:29) | no results |
| 12 | 2 | OpenReview API | `notes/search?term=SalesBench` | 0 results |
| 13 | 2 | Web search, standard | `"SalesBench" "Agent-to-Agent Benchmark" tool-use agent behavior` | no public preprint; unrelated sales papers (2610.34185, 2610.25461) |
| 14 | 2 | Web search, standard | `SalesBench COLM 2026 insurance sales seller agent buyer language model GRPO Qwen3.5-2B` | no COLM listing; Kyle Jeong's blog post on a 2025 hackathon SalesBench |
| 15 | 2 | Web | opened that blog post (20:30) | "SalesBench" by Kyle Jeong, Sameel Arif and Hamza Mostafa, 28 Aug 2025: cold-call life-insurance sales to 100 simulated buyers, prompted models only. The predecessor of the Hamza-Mos repositories |
| 16 | 2 | GitHub API | recursive trees of zhaoruizhi/salesbench (177, not truncated), blobfishai/sales-agent-simulation (54, not truncated), Hamza-Mos/salesbench (149, not truncated); blobfishai `reports/model-evaluation.json` and `LICENSE` | see the next table |

Other works named SalesBench, examined and not the referent:

| Work | What it is | Training? | Why not the referent |
|---|---|---|---|
| Actively AI SalesBench (vals.ai, 8 Dec 2026) | 275 single sales tasks (emails, deal review, meeting preparation, buyer-facing artifacts) | none reported on the page | not an environment; no trained model |
| zhaoruizhi/salesbench (Aug-Sep 2026, no licence) | multimodal VQA benchmark on marketing short videos (README, in Chinese) | no training files in the 177-entry tree | not a sales environment |
| blobfishai/sales-agent-simulation, "SalesBench-100" (Aug 2026; LICENSE file text is Apache 2.0, GitHub field NOASSERTION) | 100 deterministic B2B sales and RevOps tool tasks across CRM systems | none. `reports/model-evaluation.json` is one prompted model (gpt-5.6-sol) on one task; README says model scores are withheld | no trained model |
| Hamza-Mos/salesbench (Jan-Feb 2026, no licence) | earlier version of the same environment, with a `salesbench_prime_rl_harness` folder | harness code only; no results files in the tree | superseded by salesbench-prime, which holds the paper |
| Hackathon SalesBench (blog, 28 Aug 2025) | life-insurance cold-call simulation, prompted models | no | earlier project of the same lineage; no trained model |

### Basis for negative statements

What was opened to support each "no training", "no code" or "no release" statement. "Full-text
search" means the HTML of the named arXiv version, searched for train, trained, fine-tun,
reinforcement, GRPO and PPO, with the abstract and the setup section read.

| Row | Statement | Basis |
|---|---|---|
| RetailBench | no newer version adds trained agents; no training code | v3 HTML full-text search, Table 1 and Sec. 8 read; v1 HTML searched. Repo: top-level tree, then each top-level directory listed recursively (round 2). All code directories are complete; only the data folder `paper_data` (run outputs per agent framework) is truncated. No file name contains train, rl, ppo, grpo, sft, finetune or reinforce. `requirements.txt` lists openai, numpy, pandas, matplotlib, scipy and similar, with no training library |
| AutoVend | no agent is trained; code not released | v2 HTML full-text search (the only hit is the title of a cited paper) and Sec. 4.1 read: five models via one harness with identical prompts. Release: Table 1 caption ("upon publication"); App. C says only calibrated parameters will be released; the HTML has no repository URL; `gh search repos AutoVend` (20 results) has none from these authors (round 2) |
| Retail Merchandise Planning | no trained policy network; no language-model agents | full text read end to end (HTML v1) |
| Vending-Bench | no environment release | v1 HTML full-text search for github, release and open source; the only release is the sub-agent extension (AndonLabs/multiagent-inspect) |
| Vending-Bench 2 | no environment code from Andon Labs | page text searched; round 2: GitHub organisation AndonLabs, all 11 public repos, recursive trees (none truncated), no path containing "vend"; `gh search repos vending-bench` returns only third-party repos |
| Vending-Bench 3 | evaluation only; no training; no code release | full page text read; no repository link and no training described |
| CoffeeBench | no training | v2 HTML full-text search (the hits are NeurIPS checklist boilerplate and substring matches such as "support") and setup read |
| InventoryBench | no agent training | v2 HTML full-text search; RL appears only in related work (Sec. 2.1) and the conclusion's open directions (Sec. 7) |
| RetailSynth | no agents trained in this paper | v1 HTML full-text search: RL and bandits appear only in the introduction (Sec. 1), related work (Sec. 2) and the references |
| SalesBench (round 2) | the training result exists | tree, manuscript source and summary.json read (rows 10 and 16 of the search log) |
| Other SalesBench works | no training | READMEs (round 1) and recursive trees (round 2), as in the table above |
