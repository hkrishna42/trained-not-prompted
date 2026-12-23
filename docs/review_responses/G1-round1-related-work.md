# Response to the G1 review, round 1: findings B1 and B2 (related work)

Review: `docs/reviews/gate-G1__prof-advisor__r1.md` (verdict revise). Author: literature-scout.
This file answers B1 and B2 and the review's questions 1 and 2, which are about them. The other
findings and questions belong to other owners.

What changed:

- `docs/related_work.md`:
  - the RQ1 summary row;
  - RQ1's gym-invmgmt bullet and its "what this means" bullets;
  - a new RQ1 subsection, "Classical OR on the per-SKU problem", with an 18-row table and the
    heuristic class;
  - one RQ2 bullet;
  - the gym-invmgmt row of the closest-work table;
  - section 5 items 1 and 3;
  - section 6, round 3.

  The edits are uncommitted until the lead commits.
- 17 new citation records: 3 verified yes, 14 verified no. They are recorded under ledger
  event `ref`, keys listed in the evidence note.

Work was done on the evening of 22 December 2026 US Eastern (23 December UTC). I went past no bot
check and signed in nowhere. Open-access PDFs were read through the fetch tool and converted to text
locally with macOS PDFKit; nothing was executed.

## [blocking] B1. The classical OR literature on the per-SKU problem was missing

Done.

- **The search** (`related_work.md` sec. 6, round 3, all logged with hit counts):
  - 12 Crossref queries filtered to twelve OR journals, including IFAC-PapersOnLine, from 1990;
  - 6 OpenAlex queries, effectively from 2010 or 2015 as the log says; earlier work came through
    Crossref;
  - 4 Semantic Scholar queries, 2 answered and 2 refused with HTTP 429;
  - DOI lookups for 25 candidates.
- **The works** are the 18 rows of the new RQ1 table, each with its setting, structural result and
  how much I read.
  - Read in full: Fadda et al. 2024 (the review's example) and Gioia et al. 2023.
  - Read in part: Hasiloglu-Ciftciler and Kaya 2025, and Bhatia et al. 2026.
  - The rest, including Chen, Pang and Pan 2014 (the review's other example), are abstract only.
    Their publisher pages are paywalled or bot-checked, and no open copy was found. They are
    recorded `--verified no`.
- **The plain statement of the strongest heuristic class** is in the RQ1 subsection and in
  question 1 below.
- **What the paper must now not claim:** that joint pricing and ordering of perishables, or our
  heuristic class, is new (sec. 5 item 1).

## [blocking] B2. gym-invmgmt Table 4 misread; StoreBench misattributed

Fixed. I re-read gym-invmgmt Sec. 3.1, 4.3-4.5 and Tables 2, 4 and 5, and StoreBench Sec. 7.

- **MSSP-I (95) is informed**: it receives the scenario's demand parameters (Sec. 3.1, 4.4). It is
  the analogue of our `oracle`, not of `heuristic` or `pto`. Every sentence that said a "tuned OR
  method beats every learned policy" is corrected:
  - the RQ1 bullet;
  - the RQ1 "what this means" bullets;
  - the RQ2 residual evidence;
  - the table row;
  - sec. 5 item 3.

  The paper gives no tuning procedure for its heuristics, so "tuned" is gone too.
- **One correction to the review's own restatement.** The review says the blind classical arms (66,
  58, 56) score "below PPO-Transformer's 75". PPO-Transformer is itself an informed arm. Table 2
  lists only an informed variant, and for RL arms the plain name means informed, while "-B" means
  blind. So that comparison also crosses information levels.
  - **Matched on information** (Tables 4-5):
    - blind RL (SAC-B 60, Residual-B 58; PPO-GNN-B and ST-PPO-B within about one point of 61 and
      63, Sec. 4.4) against blind heuristics ((s,S) 61, Echelon 58, newsvendor 56): these overlap;
    - blind MSSP 66 leads the blind set, and blind DLP 49 trails it;
    - informed: the best RL (PPO-Transformer 75, Residual 73) is 3-5 points above the best informed
      heuristics (Echelon-I 72, (s,S)-I 71, newsvendor-I 70); other informed RL arms score 40-63;
      MSSP-I 95 beats all of them.
  - Our `heuristic`, `pto` and `ppo` see only what a manager sees (env_spec sec. 11), so the blind
    rows are their analogues. `pto`, a certainty-equivalent rolling plan, is closest to blind DLP.
- **StoreBench's trained model** is a GRPO-fine-tuned Qwen3.5-27B language model (Sec. 7). It is
  evidence for H5 and RQ4, not for a PPO policy. Sec. 5 item 3 now says so, and says that rounds 1
  and 2 were wrong to cite it there.
- **Documents I did not edit**, outside my write scope:
  - Protocol H2 "Prior" carries the same misreading. That is protocol-author's to fix.
  - Package weakness 3 carries it too. That is the lead's.
  - My earlier `docs/review_responses/T1.2-round1.md` (questions 1 and 3) also repeats "tuned OR
    beats every learned policy". It is a record of round 2 and I have not rewritten it.

  The lead may want to annotate it.

## Questions

**1. (B1) Which papers in the classical joint pricing and inventory strand were found, with their
structural results? Does 4.1's `heuristic` include an age- or inventory-threshold discount? If not,
why is H2 not against a weak baseline?**

The papers and results are the 18-row table in `related_work.md`, RQ1, "Classical OR on the per-SKU
problem". In short:

- with backlogging and additive demand, (s, S, p) is optimal (Chen and Simchi-Levi 2004);
- fixed-lifetime perishables have monotone optimal policies (Chen, Pang and Pan 2014);
- base-stock/list-price is effective for perishables (Li et al. 2009) and under lost sales (Feng et
  al. 2020);
- with lead time, base-stock on a price-deflated inventory position plus myopic pricing is
  near-optimal (Bernstein et al. 2016);
- base-stock with an age-threshold discount is best among the six simple policies Fadda et al. 2024
  tested.

**The strongest heuristic class this literature supports for our store**, class H*, per SKU, from
observed fields only:

- **Ordering.** IP = on-hand of all ages plus pipeline. If IP <= s_i, order up to S_i in whole case
  packs, capped by capacity. Pure base-stock is s_i = S_i - 1, and a separate s_i applies when the
  order fee matters. S_i may vary by weekday.
- **Pricing.** For k = 1..K, with K = 2 or 3, let E_i(k) be the on-hand units with at most k days
  of life left. If E_i(k) > psi_{i,k}, charge the markdown level d_{i,k} from the allowed grid; if
  several trigger, take the deepest. Otherwise charge the base level p_i (list or a tuned static
  level). An optional extra markdown triggers when IP exceeds S_i by a margin.
- **Parameters per SKU:** S_i (or weekday values), s_i, p_i, psi_{i,k}, d_{i,k}.
- **Conditions on:** `on_hand` by age, `pipeline`, book lead time, shelf life, case pack, capacity,
  list price, grid, weekday and calendar, and recent sales. No true parameter.

Does 4.1 include it? Not as written.

- 4.1 allows "markdowns" but does not say what triggers them, so it neither includes nor excludes an
  age- or inventory-threshold trigger.
- Until 4.1 names H*, or a class that contains it, the concern that H2 tests PPO against a weak
  baseline stands.
- Two points for protocol-author and prof-or to weigh:
  - in our store a markdown also discounts fresh units (FIFO and one price per SKU, env_spec L7), so
    Fadda's gain may be smaller here;
  - per-SKU tuning of H* exceeds 30 global attempts unless its parameters are set by formula and a
    few shared multipliers are tuned, or a per-SKU inner search runs inside each attempt's budget.

The wording of 4.1 is protocol-author's; the check against this literature is prof-or's.

**2. (B2) The corrected one-paragraph prior for H2, with each number tied to its table row and to
what that arm knows.**

> In gym-invmgmt (inventory only, prices fixed, 30-period episodes, 22 scenarios; per cent of oracle
> profit, ± cross-scenario SD), comparisons must match information. Among arms that are not told the
> demand parameters, which is what our `heuristic`, `pto` and `ppo` know, blind RL (SAC-B 60,
> Residual-B 58; Table 5) overlaps blind heuristics ((s,S) 61, Echelon base-stock 58, newsvendor 56;
> Table 4). The blind stochastic planner leads at 66 and the blind certainty-equivalent planner trails
> at 49 (Table 4). Among arms told the scenario's demand parameters, the best RL (PPO-Transformer 75,
> Residual 73) is 3-5 points above the best informed heuristics (Echelon-I 72, (s,S)-I 71,
> newsvendor-I 70; Tables 4-5). The informed stochastic planner MSSP-I, the analogue of our `oracle`,
> reaches 95 (Table 4). The paper describes no tuning for its heuristics. In the field, simulator-trained
> DRL beats incumbent methods (DeepStock, ORPR, Madeka et al.). In the classical single-item
> perishables literature, base-stock with a list price or a threshold discount is reported near-optimal
> or best among simple policies (Li et al. 2009, Feng et al. 2020, Bernstein et al. 2016 from
> abstracts; Fadda et al. 2024 in full). The prior for H2 is therefore two-sided: a tuned heuristic of
> class H* could tie or beat PPO here.
