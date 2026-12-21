# Related work: leads to verify

**Nothing in this file is citable.** These are notes from reading done on 11 and 18 December 2026,
before the project started, partly through page summaries. Task T1.1 (literature-scout) fetches each
source again, corrects or drops it, and records it with `./h ref add`. Task T1.2 then searches for
what this list missed.

Status key: *lead* = read once, not re-fetched; *re-read* = fetched again on 18 December 2026.

## Closest work

| Lead | What the notes say | Status | Check in particular |
|---|---|---|---|
| RetailBench, arXiv 2606.15862 | Single-store supermarket simulator, 96 products in 20 categories, grounded in Dominick's data, 180-day evaluation. Seven prompted language models only; two lasted the full 180 days; the best finished far below the oracle policy's net worth. Limitations section says only prompting-based agents were tested and names learning-based adaptation as future work. Code at an anonymised review link, no licence stated. | lead | The exact numbers in its results table; whether code and a licence have since been released; whether a newer version adds trained agents |
| AutoVend, arXiv 2610.36980 | Five language-model agents over 180 simulated days across 20 vending sites; four of the five underperform a rule-based inventory baseline. | lead | Numbers, and whether any agent is trained |
| gym-invmgmt, arXiv 2605.11355 | Gymnasium inventory benchmark; a PPO-Transformer reaches about 75% of an oracle, residual RL about 73%. Inventory only, no pricing. | lead | The definition of its oracle; the numbers |
| "Retail Merchandise Planning using Reinforcement Learning", arXiv 2612.00913 (1 December 2026) | RL agent planning inside a learned world model (neural demand plus an operations simulation) for a specialty apparel e-commerce retailer; reports a margin index of 148 against 100 for a siloed engine; outcomes simulated from live inputs; shadow mode planned. | lead | How close this is to our question 1; whether language-model agents are compared |
| Vending-Bench and Vending-Bench 2 (Andon Labs) | Long-horizon language-model agent benchmark running a simulated vending business. | lead | Current version, what is released |
| CoffeeBench, InventoryBench, SalesBench, MABIM, OR-Gym, RetailSynth, Thinkingbox | Names collected while searching; details not retained. One open long-horizon sales environment was noted as reporting a small trained model far ahead of its untrained base; which one was not recorded. | lead | Find each; say what it simulates and whether agents are trained in it |

## Methods and tools

| Lead | What the notes say | Status |
|---|---|---|
| karpathy/autoresearch | MIT; one editable file, fixed five-minute budget per run, one metric, keep or discard, results logged; commit 228791f read in full | re-read |
| OpenPipe ART | Open-source framework for training multi-step agents with GRPO; has a local-GPU backend installed through a `[backend]` extra, and a hosted serverless backend. The Apache-2.0 licence was noted on 11 December and not re-checked. | re-read (search results only) |
| Statistical practice for RL evaluation | Agarwal et al. 2021 (interquartile mean, performance profiles, the `rliable` library); Henderson et al. 2018 (reproducibility); Patterson et al. (empirical design in RL). Recalled, not fetched. | lead |

## Data

| Lead | What the notes say | Status |
|---|---|---|
| M5 (Walmart daily sales) | 3,049 items in 10 stores across three states, 2011 to 2016, weekly prices, event days and benefit-payment days; 30,490 series. | lead |
| M5 on Zenodo, record 12636070 | A copy uploaded in July 2024 with the description "Taken over from Kaggle", listed under CC BY 4.0, 48.0 MB, md5 `86f57416a314197f40a17cc6fc60cbb4`. The uploader is not the data owner, so this listing does not settle the licence. | re-read (search result) |
| M5 competition rules on Kaggle | Not read. These are the governing terms. | to do in T1.4 |
| Dominick's Finer Foods (Kilts Center), Instacart baskets, dunnhumby Complete Journey, Favorita | Possible fallbacks; terms not read. | to do in T1.4 |

## Venue

| Lead | What the notes say | Status |
|---|---|---|
| RL Journal and RLC 2027 | Announcement on the RL mailing list dated 15 December 2026: RLJ moves to rolling submissions through OpenReview with four volumes a year; RLC 2027 has no call for papers of its own and presents RLJ papers accepted by 1 May 2027; target of a decision within about eight weeks, not guaranteed; RLC 2027 in Providence (late July or early August, dates to be set) and in Nyborg with EWRL (22 to 25 August 2027). Format and length not stated in the post. Sites named: rlj.org and rl-conference.cc. | re-read |

## Questions the novelty search must answer

1. Has anyone trained RL policies in a store simulator with both pricing and ordering and compared
   them with prompted frontier models on held-out worlds?
2. Has anyone measured how such trained policies degrade when the simulator is deliberately misspecified?
3. Has anyone compared a language model acting day by day with the same model writing the policy as code?
