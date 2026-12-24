# H3: what each practising agent saw between episodes

For the replication paragraph of H3 (protocol, H3 "What each practising agent saw"; prof-advisor G1
r5 m4; D-0072). Written by literature-scout under T1.8, 23 Dec 2026. Sources opened and recorded:
shen2026vendingprograms (arXiv 2612.10154v1, abs, HTML and PDF; ledger seq 796) and
prosus2026vendingbench (GitHub, commit 08c5a42, version 3.0.0; seq 798). Ours is protocol 9.7 and
env_spec 14.2 (D-0149, D-0156).

In Shen the agent that practises is the **author**, a coding agent that writes and runs `operator.py`.
The live agents that "practise" in Table IV never see practice feedback. They get the author's
playbook: the practice notes and the full program text (Sec. III, Table I). Our arm is different. A
reflection call of the same model reads the summary and rewrites the playbook.

Column "Shen" is what the paper states. Where it says nothing, the cell says so, and "bench" marks
what the benchmark source at 08c5a42 shows a program could print. I could not confirm that this
commit is the one Shen ran.

| Item | Ours (9.7, env_spec 14.2) | Shen's practising author | Shen locator |
|---|---|---|---|
| Who reads the feedback | One reflection call of `llm-A`. Input: that episode's summary and the current playbook only. Output: a playbook of at most 2,000 tokens | The author (gpt-6-astra in Codex, Gemini in Antigravity, DeepSeek V4 Pro in a chat loop), which edits and reruns its program | Sec. III, p. 2 |
| What it receives | The wrapper's end-of-episode summary | The scores of its candidate runs and its program's output. The paper's words: "read scores and program output" | Sec. III, p. 2 |
| How often | 6 times, once after each practice episode | Many runs: A 48 batches in 23 min, B 58 in 27 min; C 10, 14 and 13 rounds; C-long 33 rounds in 56 min. Year-long adaptation: about 35 min more, A 84 batches, B 41 | Sec. III and IV-A, p. 2 |
| Comparable across feedback events | No. Each episode is a different dev store, so profit across summaries confounds playbook and store (D-0156) | Yes. One business with fixed seeds 101 to 110, deterministic given the seed. Seeds vary weather, discounts, demand noise and supplier incidents | Sec. II, p. 1; Sec. IV-A, Fig. 1, p. 2; Sec. VII, p. 6 |
| Profit or reward | Yes. Book-value profit as a mean per day, equal to J / T on every practice world, with revenue, cogs, write-off, holding and order-fee terms | Yes. The score is the final bank balance, which is the benchmark's objective itself. It is zero after bankruptcy, and unsold stock adds nothing. No cost breakdown is named | Sec. II, pp. 1-2 |
| Normalised score | None | None (balance in euro) | Sec. II |
| Per-SKU accounting | Yes: units sold, units written off, sold-out share, price multiplier and profit per SKU | Not stated. Bench: `get_sales_report` gives units and revenue per product | bench `engine.py` |
| Per-day trace | None: means per day, with no day count and no date | Not stated. Bench: `get_sales_report` gives daily units and revenue with date and weather | bench `engine.py` |
| Demand | None | Not stated. Bench: no demand field, but the report prints the previous day's demand multipliers: day of week, month, holiday, reputation and weather, and per machine the choice, location volume and marketing traffic | bench `engine.py`, `demand.py` |
| Lost sales | None. A sold-out share per SKU is given | Not stated. Bench: sales are min(stock, willingness), and the report has no lost-sales field | bench `demand.py` |
| True parameters | None. The summary uses book values only (env_spec 11) | Barred from the simulator source, configuration, scripted reference, published trajectories and web lookup. The briefing describes the locations in words only. Bench: the sales report's multipliers include the location volume multiplier, a configuration value. I found no price sensitivity, elasticity or base sales in that reply | App. B, p. 7; bench `instruction.md` |
| Selection among candidates | None. The sixth playbook is frozen whatever it scores | The candidate with the best mean on seeds 101 to 110 is frozen | Sec. III, p. 2; App. B, p. 7 |
| Can it experiment | No. The reflection call runs nothing | Yes. It runs candidates on practice seeds at will within the time budget | Sec. III, p. 2 |

**How the difference could bias H3.** Every difference in the table makes our practice signal
weaker than Shen's. Shen's author got dozens of scored runs on the same ten seeds of one business.
It could compare candidates directly, print any trace its program could read (daily sales, some
demand multipliers), and keep the best candidate by score. Our reflection gets six one-shot
summaries from six different stores, with no way to compare playbooks across them. It cannot run an
experiment, it has no keep rule, and it is the same model that plays, where Shen's playbooks came
from stronger authors working with coding tools. So a smaller or null C3.1 here cannot be credited to
the change of business alone. That is D-0156's second candidate reason, and the table shows it is
not minor. A positive C3.1 would come from a thinner signal than Shen's. But it would still not
separate strategy from remembered item facts. Shen tests on seeds of the same business, so in Shen
every remembered item fact carries over; ours tests on different stores, where it may not. The
replication paragraph should therefore show this table, or name its rows, and describe H3 as a
replication of Shen's question under a weaker practice signal and a harder transfer, not of Shen's
conditions.
