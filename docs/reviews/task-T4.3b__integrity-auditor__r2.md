<!-- task:T4.3b | reviewer: integrity-auditor | verdict: pass | 2026-12-28T16:29:17Z | S-0445 -->
## Evidence checked

**Round 2.** Read: the package's section "Round 2", `docs/review_responses/T4.3b-round1.md`, the page, the diff of program, tests, input and expected answers since 55f9ded1, D-0487 to D-0489, D-0491, and task T4.4a. The reviewed files are unchanged since merge 38d60bf6.

**Order of work.** Hand cases and failing tests bed73139 (11:09:08 -05:00) come before the code b36cf62f (11:09:26). They are 18 seconds apart, so git shows the order of the commits and little about the order of the thinking.

**Runs.** R-20261228-162143-4ca807 shows 111 passed. result.json and stdout.log of R-20261228-161317-26edc5 (the page's) and R-20261228-162153-245951 (from main) have the same sha256, and each run's files match its record. In a scratch copy of HEAD I ran the 111 tests: all pass. I planted 7 faults in the new lines (fee, money needed, free tenth, rounding, step for 12 pairs, "none", same model twice): all 7 caught.

**Arithmetic.** I extended my own calculation by the fee and the output limits. All 68 projections agree in totals, step and output limits, and so do all 11 rows of the page's table. 7,740 of 12,240 days is right.

**Sources, read by me on 28 December 2026 from 16:26 UTC, without a key, without an account, writing to nobody.**
- **Modal**, terms effective May 2026: input and output are the customer's data and the customer owns them; output must be reviewed "before any publication"; the word "benchmark" does not occur. Security page: payloads of Model APIs "are never written to disk", and an independent audit report is on its Trust Center. I did not read that report.
- **Baseten**, terms: model outputs are customer content; no training on it (6.3); no competing product (4.3 e); "benchmarking" occurs once, for Baseten's own use of usage data. Its retention policy, last updated 9 December 2026: Model APIs run without retention by default.
- **Wafer**, terms of 28 November 2026: the customer owns prompts and completions; no training of a competing service; the upstream licence applies. Retention page: content never saved, caches in memory only, request metadata kept.
- **GLM-5.4's licence** on Hugging Face: permissive. Its one special condition is for companies that serve the model and have more than 1 billion USD of revenue.
- **DeepInfra**, terms: a zero-retention commitment in 7(b); the word "benchmark" does not occur. I did not read them whole.
- **OpenRouter's terms** of 31 August 2026: 5.1, 5.8 and 6.6 say what the page says.
- **OpenRouter's lists**: M4 has two hosts without retention, Modal and Fireworks. Prices and points of the proposed models and of Kimi are as on the page. MiniMaxAI has no M4 on Hugging Face.

**Not checked.** Fireworks' clause on benchmarking (its terms are a PDF that I could not open here), the terms of Inference.net, Together, Doubleword, Parasail, KT, MiniMax and Z.ai, Wafer's privacy policy (it did not load for me either), Morph's terms (bot check), and the saved lists behind the page's hashes.

**Harness.** `./h check`: no FAIL. My first filing of this report was refused, because a line that called round 1's top finding by its severity and reported it as resolved was read as an open one. I reworded that line. No finding of this round has that severity.

## Findings

**Round 1, finding by finding**
- Ornn's own terms, the finding that stopped round 1: resolved. Ornn is out of the proposal, its clauses are on the page, and the hosts now proposed have terms that I read myself and that bear out the page's table.
- The low output case: resolved. The page says plainly that 3,000 tokens is an answer with full notes and no thinking, and leads with how much room is left.
- Reading R4: resolved for this task. The page says what can happen, that the rule is unsigned, and what stands until then. The remedy is T4.4a. By the lead's note, no prompt attempt from 1 on starts before it.
- M4's weights: resolved. The maker's word and the missing weights are both there, and the choice of model B now has a reason.
- The minors are answered. The lists are hashed and kept outside git, so nobody but the author can check the hashes.

**New**
- [major] **The page cites a run whose own record does not lead to its input or its code.** R-20261228-161317-26edc5 records config sha256 15af6062..., which is round 1's input file, without the fee and with other hosts. It also records commit f0683767, whose `configs/llm/cost_planning.json` is that old file. The input that was used has a4a0900a.... The harness recorded the main checkout for a run started in a worktree, a known fault that waits on Hari. R-20261228-162153-245951 has the right hash and commit and the same result byte for byte. By my rules a broken link stops a review. I do not let it stop this one, because that second run closes the chain, the package names both, the run is a mock that can never be cited in the paper, and no amount changes. But the page has to cite the run from main (line 7) before Hari gets it. In round 1 the cited run's commit did not hold the program either, and I did not raise it then.
- [minor] The room for thinking in the first table, 2,200 and 1,500 tokens, holds at 25,000 tokens of input. At the page's own upper end of 27,780 the limits are 4,457 and 3,703, which leave about 1,400 and 700. The figures are further down the page. They belong beside the table that Hari decides from.
- [minor] Cheaper hosts that pass OpenRouter's side of the rule are missing from the list "Not used": Pearl Research for GLM-5.4 (fp8, 1.08 / 3.40, cheaper than Wafer), and Relace and Sail Research for Kimi, both cheaper than Prima Labs. From the clauses I read, leaving them out is right. Pearl forbids competitive benchmarking, publishing performance data and automated access. Relace forbids publication of material from its services. Sail may store responses. So "the cheapest suitable host" stands, but the page and D-0488 do not show that they were looked at.
- [minor] "Moonshot trains on what customers send unless they object" is too mild. Its platform terms allow use for training "unless otherwise expressly agreed in writing". We do not call Moonshot, so nothing follows from it here.
- [minor] Wafer may end any account "with or without cause" and "with or without notice" (section 4). That is worth a word in the column "Unresolved", since a lost host costs H1.
- [minor] "2,907 tokens, less than an answer with full notes" is true by Qwen's count (3,024) and not by ours (2,903).

**On leaning.** I found none in this version. The page puts "The money may not reach" first among its points against, and names what would make another choice better.

**On the brief.** It hinted at no verdict, and the package names weaknesses that I would otherwise have had to raise.

## Questions

1. Will the page cite R-20261228-162153-245951, and will later pages cite only runs from main as long as the harness records the wrong checkout?
2. T4.3 has to set the client's cap at about 568 USD in all, because the harness does not book the fee. Which task's acceptance holds this, so that it is not only a reminder in a package?
3. T4.4 freezes the hosts. Will the terms of Modal, and of Wafer or Baseten, be read again that day, with Wafer's privacy policy, which neither of us could read?

## Verdict

pass. Both parts of the acceptance are met. The program applies protocol 9.6 with every count at its place, now with the fee, and a second calculation agrees everywhere. The page's proposal rests on hosts whose own terms I read and found as described, it says that the cost figures are an estimate, and it tells Hari first that 600 USD carry the pair only if the models think little. This pass covers the page as something to decide from. It is no legal opinion on any host's terms, and it does not cover what T4.3 will measure. The major finding needs its one-line correction and a written answer before the page goes to Hari.
